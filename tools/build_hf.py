"""Render the Hugging Face model repo (hf/) and dataset card (hf-dataset/) from this repo.

GitHub is the source of truth: meta.yml gives the metadata, README.md and data/README.md give the
card bodies, and the files listed in meta.yml are copied byte for byte. Relative links that point
at a file shipped to HF stay relative; every other relative link is rewritten to GitHub.

The dataset Parquet files are built separately by tools/build_dataset.py (into hf-dataset/data/).

Run from the repo root:  uv run --no-project --with pyyaml python -I tools/build_hf.py .
"""
import posixpath, re, shutil, sys
from pathlib import Path
import yaml

root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
meta = yaml.safe_load((root / "meta.yml").read_text())
GH = meta["github"]["repo"]
BRANCH = meta["github"]["branch"]
LINK = re.compile(r"(!?)\[([^\]]*)\]\(([^)\s]+)\)")


def norm(s):
    return " ".join(s.split())


def first_paragraph(body):
    """First paragraph after the H1 title."""
    after_title = body.split("\n", 1)[1].strip()
    return norm(after_title.split("\n\n", 1)[0])


def rewrite_links(body, src_dir, shipped):
    """src_dir: directory of the markdown file inside the repo ('' for root).
    shipped: {repo path: HF path} of files that exist in the HF repo."""
    def sub(m):
        bang, text, target = m.groups()
        if re.match(r"^[a-z]+:|^#", target):
            return m.group(0)
        path = posixpath.normpath(posixpath.join(src_dir, target)).rstrip("/")
        if path in shipped:
            return f"{bang}[{text}]({shipped[path]})"
        if bang:
            url = f"https://raw.githubusercontent.com/{GH}/{BRANCH}/{path}"
        else:
            kind = "tree" if (root / path).is_dir() else "blob"
            url = f"https://github.com/{GH}/{kind}/{BRANCH}/{path}"
        return f"{bang}[{text}]({url})"
    return LINK.sub(sub, body)


def card(front, body):
    return "---\n" + yaml.safe_dump(front, sort_keys=False, allow_unicode=True, width=1000) + "---\n\n" + body


def reset(directory, keep=()):
    directory.mkdir(exist_ok=True)
    for p in directory.iterdir():
        if p.name in keep:
            continue
        shutil.rmtree(p) if p.is_dir() else p.unlink()


# ---------------------------------------------------------------- model
m = meta["model"]
body = (root / m["readme"]).read_text()
if first_paragraph(body) != norm(meta["description"]):
    sys.exit(f"{m['readme']}: first paragraph differs from meta.yml description")
shipped = {f: f for f in m["files"]}
res = m["results"]
front = {
    "license": meta["license"],
    "pipeline_tag": m["pipeline_tag"],
    "tags": meta["tags"],
    "datasets": [meta["dataset"]["repo"]],
    "metrics": ["accuracy", "f1"],
    "model-index": [{
        "name": m["repo"].split("/")[1],
        "results": [{
            "task": {"type": "image-classification", "name": "Car / not-car frame classification"},
            "dataset": {"type": meta["dataset"]["repo"], "name": meta["dataset"]["pretty_name"],
                        "split": res["split"]},
            "metrics": [{"type": "accuracy", "name": "Test accuracy", "value": res["accuracy"]},
                        {"type": "f1", "name": "Test F1 (car)", "value": res["f1"]}],
        }],
    }],
}
out = root / "hf"
reset(out)
(out / "README.md").write_text(card(front, rewrite_links(body, "", shipped)))
for f in m["files"]:
    (out / f).parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(root / f, out / f)
print(f"hf/: README.md + {len(m['files'])} files")

# ---------------------------------------------------------------- dataset
d = meta["dataset"]
src = Path(d["readme"])
body = (root / src).read_text()
front = {
    "license": d["license"],
    "license_name": d["license_name"],
    "license_link": f"https://github.com/{GH}/blob/{BRANCH}/LICENSE",
    "pretty_name": d["pretty_name"],
    "task_categories": d["task_categories"],
    "size_categories": d["size_categories"],
    "tags": meta["tags"] + d["extra_tags"],
    "configs": [{"config_name": "default", "data_files": [
        {"split": "train", "path": "data/train-*.parquet"},
        {"split": "test", "path": "data/test-*.parquet"}]}],
}
out = root / "hf-dataset"
reset(out, keep=("data",))
(out / "README.md").write_text(card(front, rewrite_links(body, str(src.parent), d["files"])))
for repo_path, hf_path in d["files"].items():
    (out / hf_path).parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(root / repo_path, out / hf_path)
print(f"hf-dataset/: README.md + {len(d['files'])} files (+ data/*.parquet from build_dataset.py)")
