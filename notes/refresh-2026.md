# Refresh 2026 — log

## Stage 0 — the 2017 model, reproduced (2026-11-25)

Original code and weights, unchanged, on GNU Octave 11.3.0 + image 2.20.1. `check.m` prints
**92%**. Fuller metrics (verification script, positive class = *car*):

| Split | n | cars / not cars | Accuracy | Car precision | Car recall | Car F1 | TP | FP | FN | TN |
|---|---|---|---|---|---|---|---|---|---|---|
| train | 234 | 117 / 117 | 0.9615 | 0.9576 | 0.9658 | 0.9617 | 113 | 5 | 4 | 112 |
| test | 182 | 55 / 127 | 0.9176 | 0.8030 | 0.9636 | 0.8760 | 53 | 13 | 2 | 114 |

Model: input 20x60 grey = 1200 features → 25 sigmoid → 1 sigmoid. 30,051 parameters.
Output 1 means *not car* (labels in `learn.m`: notcars = 1, cars = 0).

### Observations (questions for Stage 1, not decisions)
- `learn.m` reports accuracy on the training set.
- 47% of training outputs (27% on test) are saturated (h < 1e-3 or h > 1 − 1e-3).
- Frames come in bursts of consecutive numbers (one burst ≈ one car passing or one stretch of empty
  road). Bursts per folder: train/cars 20, test/cars 6, train/notcars **4**, test/notcars 12.
  No file appears in both splits.
- Errors on test are mostly false positives (13 FP vs 2 FN).
- `fmincg.m` (Rasmussen) does the optimisation; it is not part of the hand-written code.
