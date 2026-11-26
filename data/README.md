# Vehicles Counter Frames

Small crops of one traffic lane from a fixed street camera, labelled *car* / *not car*, used to train the hand-written neural network in tomekceszke/vehicles-counter.

| | Frames | Car frames (passes) | Not-car frames (passes) |
|---|---|---|---|
| train | 234 | 117 (20) | 117 (4) |
| test | 182 | 55 (6) | 127 (12) |

```python
from datasets import load_dataset
ds = load_dataset("tomekceszke/vehicles-counter-frames")
ds["train"][0]   # {'image': <PIL 120x40 RGB>, 'label': 0, 'pass_id': ..., 'frame': ..., 'filename': ...}
```

- **Model:** [huggingface.co/tomekceszke/vehicles-counter](https://huggingface.co/tomekceszke/vehicles-counter)
- **Code and the original JPG files:** [github.com/tomekceszke/vehicles-counter](https://github.com/tomekceszke/vehicles-counter)

## Columns

| Column | Type | Meaning |
|---|---|---|
| `image` | image | 120×40 RGB JPG, as captured |
| `label` | class | `0 = not_car`, `1 = car` |
| `pass_id` | string | Run of consecutive frames the image belongs to (see below) |
| `frame` | int | Frame number from the capture file name |
| `filename` | string | Path of the original file under `data/` in the GitHub repo |

Note the label convention: in this dataset `car = 1`. The 2017 model was trained with the opposite
convention (`1 = not car`); the model card says so.

## Passes: why 416 frames are not 416 examples

The camera wrote several frames per second, so a car crossing the crop appears in about five
consecutive frames, and a stretch of empty road in dozens. `pass_id` groups those runs: it is the
name of the first frame of each run of consecutive frame numbers within one split and class.

Frames of one pass are near duplicates. Use `pass_id` when you build validation splits or
cross-validation folds, so that one car never sits on both sides. The provided `train` / `test`
split (from 2017) already has no pass in common.

The empty-road class is the thin one: 117 training frames, but from only 4 stretches of time.

## How it was collected

In 2017, VLC recorded a publicly available live street-camera stream, cropped the frame to one
lane and saved snapshots (scripts in the GitHub repo, `tools/legacy/`). The snapshots were sorted
by hand into `cars` and `notcars`. Daylight only, one camera, one viewing angle.

The crops are low resolution and show vehicles from the side; number plates and faces are not
legible. [`splits.csv`](splits.csv) lists every frame with its split, label and pass.

## License

The frames come from a third-party camera stream. The author claims no rights over the
underlying footage and shares the crops for research and education only. If you are the owner of
the stream and want them removed, open an issue in the GitHub repo.
