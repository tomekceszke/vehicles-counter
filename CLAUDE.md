# vehicles-counter

Car detector and counter for a fixed street camera, written in 2017 in pure Octave/MATLAB
(one-hidden-layer neural network, backprop by hand), refreshed in 2026 and mirrored on Hugging Face.

## Ground rule: the algorithm code is the owner's handwork
Do **not** write or change algorithm code: `src/lib/*.m`, `src/learn.m`, `src/check.m`,
`src/detect.m`, the data split, preprocessing, optimizer, gradient check, metrics. Work
Socratically: point at a symptom (a number, a plot, a file), ask a leading question, review and
run the owner's code. Paths, config plumbing, docs, cards, export/sync tooling are fine.

## Layout
- `src/` — Octave code; run everything from inside `src/` (paths are relative to it)
- `src/config/settings.m` — hyperparameters and paths
- `data/{train,test}/{cars,notcars}/` — 40x120 colour JPG crops, read as 20x60 grey (`resize_scale=0.5`)
- `data/processed/` — trained weights (`Theta1.mat`, `Theta2.mat`, Octave text format)
- `data/processed/model_v7.mat` — same weights in MATLAB 7 format (`src/utils/export_v7.m`)
- `tools/` — `build_dataset.py`, `build_hf.py`, `sync.sh`, `check_sync.py` (see notes/hugging-face.md)
- `tools/legacy/` — 2017 Windows/VLC capture scripts (historical, stream may no longer exist)
- `meta.yml` — single source of metadata for GitHub and Hugging Face
- `notes/` — refresh log and the Hugging Face ritual
- `doc/` — images and the proof-of-concept video used by the README

## Run
```bash
octave-cli --eval 'pkg install -forge image'   # once; imresize/rgb2gray
cd src
octave-cli --eval 'pkg load image; check'      # test-set accuracy of the committed weights
octave --eval 'pkg load image; learn'          # training (opens figures, needs GUI Octave)
```

## Publishing
GitHub is the single source of truth; the Hugging Face model and dataset are generated from this
repo and kept in sync in files and metadata (licence, README, description, tags). Never edit on
the HF side by hand; publish with `tools/sync.sh` (see `notes/hugging-face.md`). `git push`, `gh repo edit` and `hf upload` all count as remote actions: not on
weekdays 09:00-17:00 unless the owner asks for it at that moment. Commit messages: clean, no
attribution lines.
