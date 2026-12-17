"""Idea 4, attention like eye saccades, on Mnih et al. (2014)'s 60x60 translated and
cluttered MNIST, on CPU.

- Saccades: the recurrent attention model (RAM) of Mnih, Heess, Graves and Kavukcuoglu
  (2014): 6 glimpses, each 12x12 at 3 scales (12, 24, 48 pixels wide), glimpse network
  128/128 -> 256, recurrent core 256, location policy trained by REINFORCE with a
  learned baseline, classifier on the last state.
- Full view: a 2-layer convolutional network on the whole 60x60 image.
- Same pixel budget: the same convolutional network on the image shrunk to 30x30
  (900 values, fewer than the 2,592 that 6 glimpses read).
Data: digits from MNIST train (55,000 for training, 5,000 held out for choosing the
epoch) placed at random in a 60x60 image, regenerated every epoch; cluttered = plus 4
random 8x8 pieces of other digits. Test: 10,000 images built once from MNIST test
digits (fixed seed), the same for every model and seed.
Usage: python3 saccade.py MNISTDIR TASK MODEL SEED EPOCHS OUT.json
  TASK in {translated, cluttered}; MODEL in {ram, cnn, cnn30}
"""
import sys, gzip, json, time, math
import numpy as np
import torch, torch.nn as nn, torch.nn.functional as F

torch.set_num_threads(int(__import__("os").environ.get("THREADS", "2")))
SIZE = 60


def load_mnist(d):
    def imgs(f):
        with gzip.open(f) as g:
            return np.frombuffer(g.read(), np.uint8, offset=16).reshape(-1, 28, 28).astype(np.float32) / 255.0
    def labs(f):
        with gzip.open(f) as g:
            return np.frombuffer(g.read(), np.uint8, offset=8).astype(np.int64)
    return (imgs(f"{d}/train-images-idx3-ubyte.gz"), labs(f"{d}/train-labels-idx1-ubyte.gz"),
            imgs(f"{d}/t10k-images-idx3-ubyte.gz"), labs(f"{d}/t10k-labels-idx1-ubyte.gz"))


def make(digits, rng, clutter):
    n = len(digits)
    X = np.zeros((n, SIZE, SIZE), np.float32)
    pos = rng.integers(0, SIZE - 28 + 1, (n, 2))
    if clutter:
        src = rng.integers(0, n, (n, clutter)); off = rng.integers(0, 28 - 8 + 1, (n, clutter, 2))
        cp = rng.integers(0, SIZE - 8 + 1, (n, clutter, 2))
        for i in range(n):
            for c in range(clutter):
                a, b = off[i, c]; y, x = cp[i, c]
                X[i, y:y + 8, x:x + 8] = np.maximum(X[i, y:y + 8, x:x + 8], digits[src[i, c], a:a + 8, b:b + 8])
    for i in range(n):
        y, x = pos[i]
        X[i, y:y + 28, x:x + 28] = np.maximum(X[i, y:y + 28, x:x + 28], digits[i])
    return torch.from_numpy(X).unsqueeze(1)


class CNN(nn.Module):
    def __init__(self, side):
        super().__init__()
        self.side = side
        self.c1 = nn.Conv2d(1, 16, 5, padding=2); self.c2 = nn.Conv2d(16, 32, 5, padding=2)
        self.fc = nn.Linear(32 * (side // 4) * (side // 4), 256); self.out = nn.Linear(256, 10)

    def forward(self, x):
        if self.side != SIZE:
            x = F.adaptive_avg_pool2d(x, self.side)
        x = F.max_pool2d(F.relu(self.c1(x)), 2); x = F.max_pool2d(F.relu(self.c2(x)), 2)
        return self.out(F.relu(self.fc(x.flatten(1))))


class RAM(nn.Module):
    def __init__(self, glimpses=6, patch=12, scales=3, std=0.17):
        super().__init__()
        self.T, self.p, self.k, self.std = glimpses, patch, scales, std
        self.g1 = nn.Linear(scales * patch * patch, 128); self.l1 = nn.Linear(2, 128)
        self.g2 = nn.Linear(128, 256); self.l2 = nn.Linear(128, 256)
        self.core_i = nn.Linear(256, 256); self.core_h = nn.Linear(256, 256)
        self.loc = nn.Linear(256, 2); self.base = nn.Linear(256, 1); self.act = nn.Linear(256, 10)

    def glimpse(self, x, l):
        n = x.shape[0]; outs = []
        for s in range(self.k):
            w = self.p * (2 ** s) / SIZE          # patch width as a fraction of the image
            theta = torch.zeros(n, 2, 3)
            theta[:, 0, 0] = w; theta[:, 1, 1] = w
            theta[:, 0, 2] = l[:, 0]; theta[:, 1, 2] = l[:, 1]
            grid = F.affine_grid(theta, (n, 1, self.p, self.p), align_corners=False)
            outs.append(F.grid_sample(x, grid, align_corners=False, padding_mode="zeros").flatten(1))
        return torch.cat(outs, 1)

    def forward(self, x, sample=True):
        n = x.shape[0]
        h = torch.zeros(n, 256)
        l = torch.rand(n, 2) * 2 - 1
        logp, bs = [], []
        for t in range(self.T):
            g = F.relu(self.g2(F.relu(self.g1(self.glimpse(x, l)))) + self.l2(F.relu(self.l1(l))))
            h = F.relu(self.core_i(g) + self.core_h(h))
            mu = torch.tanh(self.loc(h))
            if sample:
                dist = torch.distributions.Normal(mu, self.std)
                lt = dist.sample()
                logp.append(dist.log_prob(lt).sum(1))
                l = lt.clamp(-1, 1).detach()
            else:
                l = mu.detach()
            bs.append(self.base(h.detach()).squeeze(1))
        return self.act(h), (torch.stack(logp, 1) if sample else None), torch.stack(bs, 1)


def evaluate(model, X, y, is_ram):
    model.eval(); correct = []
    with torch.no_grad():
        for i in range(0, len(X), 500):
            xb = X[i:i + 500]
            out = model(xb, sample=False)[0] if is_ram else model(xb)
            correct.append((out.argmax(1) == y[i:i + 500]).numpy())
    model.train()
    return np.concatenate(correct)


def main():
    d, task, mname, seed, epochs, out = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]), sys.argv[6]
    clutter = 4 if task == "cluttered" else 0
    Xtr_d, ytr, Xte_d, yte = load_mnist(d)
    split = np.random.default_rng(2014).permutation(len(Xtr_d))
    tr, va = split[:55000], split[55000:]
    Xte = make(Xte_d, np.random.default_rng(777), clutter); yte_t = torch.from_numpy(yte)
    Xva = make(Xtr_d[va], np.random.default_rng(778), clutter); yva_t = torch.from_numpy(ytr[va])
    torch.manual_seed(seed); rng = np.random.default_rng(1000 + seed)
    is_ram = mname == "ram"
    model = RAM() if is_ram else CNN(SIZE if mname == "cnn" else 30)
    opt = torch.optim.Adam(model.parameters(), lr=3e-4 if is_ram else 1e-3)
    best, log = (-1, None, -1), []
    t0 = time.time()
    for ep in range(epochs):
        idx = rng.permutation(tr)
        Xep = make(Xtr_d[idx], rng, clutter); yep = torch.from_numpy(ytr[idx])
        for i in range(0, len(idx), 128):
            xb, yb = Xep[i:i + 128], yep[i:i + 128]
            if is_ram:
                logits, logp, b = model(xb)
                R = (logits.argmax(1) == yb).float().unsqueeze(1).expand_as(b)
                loss = F.cross_entropy(logits, yb) + F.mse_loss(b, R) - ((R - b.detach()) * logp).sum(1).mean()
            else:
                loss = F.cross_entropy(model(xb), yb)
            opt.zero_grad(); loss.backward(); opt.step()
        va_acc = evaluate(model, Xva, yva_t, is_ram).mean()
        log.append({"epoch": ep + 1, "val_acc": float(va_acc), "minutes": (time.time() - t0) / 60})
        if va_acc > best[0]:
            best = (va_acc, {k: v.clone() for k, v in model.state_dict().items()}, ep + 1)
        print(task, mname, seed, ep + 1, round(float(va_acc), 4), round((time.time() - t0) / 60, 1), flush=True)
    model.load_state_dict(best[1])
    corr = evaluate(model, Xte, yte_t, is_ram)
    json.dump({"task": task, "model": mname, "seed": seed, "epochs": epochs, "best_epoch": best[2], "val_acc": float(best[0]),
               "test_error": float(1 - corr.mean()), "test_correct": corr.astype(int).tolist(), "log": log,
               "values_read_per_image": 6 * 3 * 144 if is_ram else (3600 if mname == "cnn" else 900)}, open(out, "w"))
    print("TEST", task, mname, seed, "error", round(1 - corr.mean(), 4), "best epoch", best[2])


if __name__ == "__main__":
    main()
