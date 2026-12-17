# Problem 13: Attention like eye saccades, on cluttered digits

Idea 4 from my list of ten ideas: look at a few small patches in turn, like the eye's saccades, instead of the whole picture. The field's model of this is the recurrent attention model (RAM) of Mnih, Heess, Graves and Kavukcuoglu (2014, "Recurrent models of visual attention", NeurIPS). Numbers from `results.txt`.

**Verdict on 16 December 2026: a loss at equal training time. The glimpse model made 7.23% errors; a plain convolutional network on the whole picture made 3.18%, and the same network on a picture shrunk to 30x30 made 4.06%, on every seed.**

## The test

- **Task:** 60x60 cluttered translated MNIST as in the RAM paper: a digit at a random place, plus 4 random 8x8 pieces of other digits. Training images are made fresh each epoch from 55,000 MNIST training digits; 5,000 held-out digits choose the best epoch; the 10,000 test images are built once from MNIST's test digits and are the same for every model and seed.
- **Saccades (RAM):** 6 glimpses, each 12x12 at 3 scales (12, 24 and 48 pixels wide), the paper's sizes (glimpse network 128 and 128 into 256, recurrent core 256, location policy trained by REINFORCE with a learned baseline). Adam, learning rate 0.0003, 120 epochs.
- **Whole picture:** a 2-layer convolutional network (16 and 32 filters of 5x5, then 256 units), Adam 0.001, 20 epochs.
- **Fewer pixels:** the same network on the picture shrunk to 30x30: 900 values, fewer than the 2,592 that six glimpses read.
- Training budgets were set so the glimpse model and the whole-picture network train for about the same time on my CPU (31.5 and 28.3 minutes on average).
- **5 seeds** (planned 10; I stopped at 5 because the gap, about 4 points, showed on every seed, and the CPU was needed for problem 14). Paired tests over seeds and a bootstrap over test images.

## Results

| Model | Test error (5 seeds) | Range | Values read per image | Training time |
|---|---|---|---|---|
| Whole picture, convolutional network | **3.18%** | 2.69% to 3.91% | 3,600 | 28.3 min |
| Picture shrunk to 30x30, same network | 4.06% | 3.78% to 4.45% | 900 | 5.8 min |
| Saccades: RAM, 6 glimpses | 7.23% | 6.79% to 7.43% | 2,592 | 31.5 min |

- RAM minus whole picture: +4.05 points of error, worse on 5 of 5 seeds (paired t-test p = 0.00005; accuracy difference over test images 95% CI -4.39 to -3.72 points).
- RAM minus 30x30 picture: +3.17 points, worse on 5 of 5 seeds (p = 0.000008).
- 30x30 minus whole picture: +0.88 points (p = 0.003).

**Against the paper:** Mnih et al. report 5.88% for RAM with 6 glimpses and 7.83% for their 2-layer convolutional network on this task. My RAM (7.23%) did not reach its paper's number; it was still improving at its last epochs (best epochs 109 to 120), and the paper chose its learning rate and policy noise by random search, which I did not. My convolutional network (3.18%) did far better than the paper's, whose exact design the paper does not give. So the paper's finding that glimpses beat a convolutional network did not hold against a stronger network at this training budget.

## What this shows

- **On this benchmark, looking everywhere at low cost beats looking carefully in a few places.** Even a network that reads fewer values than the glimpses (900 against 2,592) made about half the errors.
- **Where saccades could still win:** much larger images, where reading the whole picture is expensive (the paper's 100x100 task, or real photographs), and tasks where where-to-look is itself the answer. Neither was tested here.
- **Limits:** one benchmark, CPU budget, 5 seeds, no random search for RAM's settings.

## Every outcome

See `OUTCOMES.md`.
