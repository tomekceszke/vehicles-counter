# Hugging Face — publishing and sync

| Where | What |
|---|---|
| [github.com/tomekceszke/vehicles-counter](https://github.com/tomekceszke/vehicles-counter) | source of truth: code, frames, weights, cards, metadata |
| [huggingface.co/tomekceszke/vehicles-counter](https://huggingface.co/tomekceszke/vehicles-counter) | model: weights (Octave + MATLAB 7), inference code, card |
| [huggingface.co/datasets/tomekceszke/vehicles-counter-frames](https://huggingface.co/datasets/tomekceszke/vehicles-counter-frames) | dataset: frames as Parquet, `splits.csv`, card |

Nothing is edited on the HF side by hand. Everything there is generated from this repo:

| Source here | Becomes |
|---|---|
| `meta.yml` | GitHub description, homepage, topics; HF front-matter (license, tags, model-index, configs) |
| `README.md` | HF model card body (links to files not shipped to HF are rewritten to GitHub) |
| `data/README.md` | HF dataset card body |
| files listed in `meta.yml` | copied byte for byte, same paths |
| `data/{train,test}/**.jpg` | `hf-dataset/data/*.parquet` via `tools/build_dataset.py` (also writes `data/splits.csv`) |
| `data/processed/Theta*.mat` | `data/processed/model_v7.mat` via `src/utils/export_v7.m` (run by hand, committed) |

Rules enforced by `tools/build_hf.py`: the first paragraph of `README.md` must equal
`meta.yml: description` (it is the GitHub description too); results in `meta.yml` must match the
Results table in `README.md` (checked by eye).

## Ritual after a closed stage

```bash
cd src && octave-cli --eval 'pkg load image; check'   # 1. metric of the committed weights
octave-cli utils/export_v7.m && cd ..                  # 2. refresh model_v7.mat
# 3. README.md: Results table + new Progress log row; meta.yml: model.results
git commit -am "Stage N: <what changed>, test acc <value>"   # the message becomes the HF commit
git push                                               # not on weekdays 09:00-17:00
tools/sync.sh                                          # build → GitHub metadata → HF upload → check
```

`tools/sync.sh` refuses to run with a dirty tree or when `HEAD` is not `origin/master`, so HF
always mirrors a commit that exists on GitHub. To verify without publishing:

```bash
uv run --no-project --with pyarrow python -I tools/build_dataset.py .
uv run --no-project --with pyyaml python -I tools/build_hf.py .
uv run --no-project --with pyyaml,huggingface_hub python -I tools/check_sync.py .
```

## One-time setup
`brew install hf uv gh`, `hf auth login` (write token), `gh auth login`. The HF repos are created
by `sync.sh` on first run (public).
