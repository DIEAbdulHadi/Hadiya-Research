"""Idea 9, networks that grow like roots, against the field's sparse-training methods,
on Fashion-MNIST (Xiao et al. 2017) with sparse MLPs, on CPU.

Network: 784-1000-1000-10, every hidden layer sparse at Erdos-Renyi density
eps (n_in + n_out) / (n_in n_out) with eps = 20 (SET's setting), output layer dense.
Training as in SET (Mocanu et al. 2018): SGD, learning rate 0.01, momentum 0.9,
weight decay 0.0002, dropout 0.3; after every epoch, rewire a fraction zeta = 0.3 of
each sparse layer's connections (none in the last epoch).
- dense: the full network (about 1.8 M weights), for reference
- static: a random sparse network that never changes
- SET: drop the smallest weights, regrow at random
- RigL (Evci et al. 2020): drop the smallest weights, regrow where the gradient of
  the dense weight matrix is largest
- roots (mine, after Physarum: tubes that carry flow thicken, idle ones shrink, and
  growth goes where food is): drop the connections that carried the least flow
  (running mean of |w x input|), regrow between the busiest inputs and the neurons
  with the most error to fix (mean |input| x mean |error|, a rank-one guess at the
  gradient that needs no dense gradient)
55,000 training images, 5,000 held out to choose the epoch, 10,000 test images.
Usage: python3 roots.py FASHIONDIR METHOD SEED EPOCHS OUT.json
"""
import sys, gzip, json, time
import numpy as np
import torch, torch.nn as nn, torch.nn.functional as F

torch.set_num_threads(int(__import__("os").environ.get("THREADS", "2")))
EPS, ZETA = 20, 0.3
SIZES = [784, 1000, 1000, 10]


def load(d, pre="fashion-"):
    def im(f):
        with gzip.open(f) as g:
            return np.frombuffer(g.read(), np.uint8, offset=16).reshape(-1, 784).astype(np.float32) / 255.0
    def lb(f):
        with gzip.open(f) as g:
            return np.frombuffer(g.read(), np.uint8, offset=8).astype(np.int64)
    return (im(f"{d}/{pre}train-images-idx3-ubyte.gz"), lb(f"{d}/{pre}train-labels-idx1-ubyte.gz"),
            im(f"{d}/{pre}t10k-images-idx3-ubyte.gz"), lb(f"{d}/{pre}t10k-labels-idx1-ubyte.gz"))


class Net(nn.Module):
    def __init__(self, sparse, gen):
        super().__init__()
        self.layers = nn.ModuleList([nn.Linear(a, b) for a, b in zip(SIZES[:-1], SIZES[1:])])
        self.masks = []
        for i, l in enumerate(self.layers):
            n_out, n_in = l.weight.shape
            if sparse and i < len(self.layers) - 1:
                dens = min(1.0, EPS * (n_in + n_out) / (n_in * n_out))
                m = (torch.rand(n_out, n_in, generator=gen) < dens).float()
            else:
                m = torch.ones(n_out, n_in)
            self.masks.append(m)
            with torch.no_grad():   # scale so each neuron's input keeps the dense network's variance
                l.weight.mul_(m).mul_(1.0 / max(m.mean().item(), 1e-6) ** 0.5)
        self.flow = [torch.zeros_like(m) for m in self.masks]
        self.act_in = [torch.zeros(l.weight.shape[1]) for l in self.layers]
        self.err_out = [torch.zeros(l.weight.shape[0]) for l in self.layers]
        self.track = False

    def forward(self, x):
        self.inputs, self.pre = [], []
        for i, l in enumerate(self.layers):
            self.inputs.append(x)
            z = F.linear(x, l.weight * self.masks[i], l.bias)
            if self.track and z.requires_grad:
                z.retain_grad()
            self.pre.append(z)
            if i < len(self.layers) - 1:
                x = F.dropout(F.relu(z), 0.3, self.training)
            else:
                x = z
        return x

    def record(self, beta=0.99):
        """after backward: running means of input activity, error at each neuron, and flow"""
        with torch.no_grad():
            for i, l in enumerate(self.layers):
                a = self.inputs[i].abs().mean(0)
                e = self.pre[i].grad.abs().mean(0)
                self.act_in[i].mul_(beta).add_((1 - beta) * a)
                self.err_out[i].mul_(beta).add_((1 - beta) * e)
                self.flow[i].mul_(beta).add_((1 - beta) * (l.weight.abs() * self.masks[i]) * a.unsqueeze(0))


def rewire(net, method, gen, dense_grads=None):
    with torch.no_grad():
        for i, l in enumerate(net.layers[:-1]):
            m = net.masks[i]
            on = m.bool(); k = int(ZETA * on.sum().item())
            if k == 0:
                continue
            w = l.weight
            # drop
            if method == "roots":
                drop_score = net.flow[i].clone()
            else:
                drop_score = w.abs().clone()
            drop_score[~on] = float("inf")
            drop = torch.topk(drop_score.flatten(), k, largest=False).indices
            m.view(-1)[drop] = 0
            # grow among the currently empty places (not the ones just dropped)
            free = (m == 0).flatten().clone(); free[drop] = False
            if method == "set":
                cand = torch.where(free)[0]
                grow = cand[torch.randperm(len(cand), generator=gen)[:k]]
            else:
                if method == "rigl":
                    gs = dense_grads[i].abs().flatten().clone()
                else:   # roots: busiest inputs x neurons with most error to fix
                    gs = (net.err_out[i].unsqueeze(1) * net.act_in[i].unsqueeze(0)).flatten().clone()
                gs = gs + 1e-12 * torch.rand(gs.shape, generator=gen)   # break ties at random
                gs[~free] = -1
                grow = torch.topk(gs, k).indices
            m.view(-1)[grow] = 1
            w.view(-1)[grow] = 0.0          # new connections start at zero (RigL); SET uses small random values
            if method == "set":
                w.view(-1)[grow] = (torch.rand(k, generator=gen) * 2 - 1) * 0.01
            w.mul_(m)
            net.flow[i].view(-1)[grow] = net.flow[i][m.bool()].mean() if m.sum() > 0 else 0


def accuracy(net, X, y):
    net.eval()
    with torch.no_grad():
        c = (net(X).argmax(1) == y).numpy()
    net.train()
    return c


def main():
    d, method, seed, epochs, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
    Xtr, ytr, Xte, yte = load(d)
    sp = np.random.default_rng(2017).permutation(len(Xtr)); tr, va = sp[:55000], sp[55000:]
    Xt, yt = torch.from_numpy(Xtr[tr]), torch.from_numpy(ytr[tr])
    Xv, yv = torch.from_numpy(Xtr[va]), torch.from_numpy(ytr[va])
    Xs, ys = torch.from_numpy(Xte), torch.from_numpy(yte)
    torch.manual_seed(seed); gen = torch.Generator().manual_seed(10_000 + seed)   # separate stream: the same seed for mask and weights made every kept weight negative
    net = Net(method != "dense", gen)
    net.track = method in ("roots",)
    opt = torch.optim.SGD(net.parameters(), lr=0.01, momentum=0.9, weight_decay=2e-4)
    n_w = int(sum(m.sum().item() for m in net.masks))
    best, log, t0 = (-1, None, 0), [], time.time()
    for ep in range(epochs):
        perm = torch.randperm(len(Xt), generator=gen)
        for j in range(0, len(perm), 128):
            b = perm[j:j + 128]
            loss = F.cross_entropy(net(Xt[b]), yt[b])
            opt.zero_grad(); loss.backward()
            if net.track:
                net.record()
            with torch.no_grad():
                for i, l in enumerate(net.layers):
                    l.weight.grad.mul_(net.masks[i])
            opt.step()
            with torch.no_grad():
                for i, l in enumerate(net.layers):
                    l.weight.mul_(net.masks[i])
        va_acc = accuracy(net, Xv, yv).mean()
        if va_acc > best[0]:
            best = (va_acc, {k: v.clone() for k, v in net.state_dict().items()}, ep + 1, [m.clone() for m in net.masks])
        log.append({"epoch": ep + 1, "val_acc": float(va_acc), "minutes": (time.time() - t0) / 60})
        print(method, seed, ep + 1, round(float(va_acc), 4), round((time.time() - t0) / 60, 1), flush=True)
        if method in ("set", "rigl", "roots") and ep < epochs - 1:
            dg = None
            if method == "rigl":   # gradient of the full (dense) weight matrices on 1,000 training images
                b = perm[:1000]
                net.track = True
                net.zero_grad()
                F.cross_entropy(net(Xt[b]), yt[b]).backward()
                with torch.no_grad():
                    dg = [net.pre[i].grad.T @ net.inputs[i] for i in range(len(net.layers))]
                net.track = False
                net.zero_grad()
            rewire(net, method, gen, dg)
            with torch.no_grad():   # momentum of dropped connections is cleared
                for i, l in enumerate(net.layers):
                    st = opt.state.get(l.weight)
                    if st and "momentum_buffer" in st:
                        st["momentum_buffer"].mul_(net.masks[i])
    net.load_state_dict(best[1]); net.masks = best[3]
    corr = accuracy(net, Xs, ys)
    json.dump({"method": method, "seed": seed, "epochs": epochs, "best_epoch": best[2], "val_acc": float(best[0]),
               "test_acc": float(corr.mean()), "weights": n_w, "test_correct": corr.astype(int).tolist(), "log": log},
              open(out, "w"))
    print("TEST", method, seed, "acc", round(float(corr.mean()), 4), "weights", n_w, "best epoch", best[2])


if __name__ == "__main__":
    main()
