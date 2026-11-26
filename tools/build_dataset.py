"""Build the Hugging Face dataset from data/{train,test}/{cars,notcars}/*.jpg.

Writes data/splits.csv (tracked in git) and hf-dataset/data/{split}-00000-of-00001.parquet
(generated, git-ignored). A "pass" is a run of consecutive frame numbers inside one folder:
one vehicle driving through the crop, or one stretch of time with an empty road.

Run from the repo root:  uv run --no-project --with pyarrow python -I tools/build_dataset.py .
"""
import csv, json, re, sys
from pathlib import Path
import pyarrow as pa, pyarrow.parquet as pq

root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
CLASSES = {"notcars": 0, "cars": 1}            # dataset convention: car = 1
NAMES = ["not_car", "car"]

rows = []
for split in ("train", "test"):
    for folder, label in CLASSES.items():
        files = sorted((root / "data" / split / folder).glob("*.jpg"),
                       key=lambda p: int(re.search(r"\d+", p.stem).group()))
        prev, pass_id = None, None
        for p in files:
            n = int(re.search(r"\d+", p.stem).group())
            if prev is None or n != prev + 1:
                pass_id = f"{split}-{folder}-{p.stem}"
            prev = n
            rows.append(dict(split=split, label=label, pass_id=pass_id, frame=n,
                             filename=f"{split}/{folder}/{p.name}", path=p))

with open(root / "data" / "splits.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["filename", "split", "label", "label_name", "pass_id"])
    for r in rows:
        w.writerow([r["filename"], r["split"], r["label"], NAMES[r["label"]], r["pass_id"]])

features = {"image": {"_type": "Image"},
            "label": {"names": NAMES, "_type": "ClassLabel"},
            "pass_id": {"dtype": "string", "_type": "Value"},
            "frame": {"dtype": "int64", "_type": "Value"},
            "filename": {"dtype": "string", "_type": "Value"}}
schema = pa.schema([("image", pa.struct([("bytes", pa.binary()), ("path", pa.string())])),
                    ("label", pa.int64()), ("pass_id", pa.string()), ("frame", pa.int64()),
                    ("filename", pa.string())],
                   metadata={"huggingface": json.dumps({"info": {"features": features}})})

out = root / "hf-dataset" / "data"
out.mkdir(parents=True, exist_ok=True)
for split in ("train", "test"):
    part = [r for r in rows if r["split"] == split]
    table = pa.table({"image": [{"bytes": r["path"].read_bytes(), "path": r["path"].name} for r in part],
                      "label": [r["label"] for r in part], "pass_id": [r["pass_id"] for r in part],
                      "frame": [r["frame"] for r in part], "filename": [r["filename"] for r in part]},
                     schema=schema)
    pq.write_table(table, out / f"{split}-00000-of-00001.parquet")
    passes = {(r["label"], r["pass_id"]) for r in part}
    print(f"{split}: {len(part)} frames, " + ", ".join(
        f"{NAMES[l]} {sum(r['label'] == l for r in part)} frames / {sum(p[0] == l for p in passes)} passes"
        for l in (1, 0)))
