"""Image input/output and the fixed dataset split."""
from pathlib import Path
import hashlib, json, re
import numpy as np
import torch
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[2]


def load_image(path, size=None):
    """Load as RGB float tensor (1,3,H,W) in [0,1]; EXIF orientation applied, metadata dropped."""
    im = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    if size:
        im = ImageOps.fit(im, (size, size), Image.LANCZOS)
    return to_tensor(im)


def to_tensor(im):
    return torch.from_numpy(np.asarray(im, np.uint8).copy()).permute(2, 0, 1)[None].float() / 255


def to_uint8(x):
    return (x[0].clamp(0, 1) * 255).round().byte().permute(1, 2, 0).numpy()


def to_pil(x):
    return Image.fromarray(to_uint8(x))


def quantize(x):
    """8-bit rounding, so every reported number refers to a file that can actually be saved."""
    return (x.clamp(0, 1) * 255).round() / 255


def split(min_age=25, n_dev=24, exclude=("male_34",)):
    """Deterministic dev/eval split: portraits ordered by SHA-1 of their id.

    Portraits are synthetic (CC0). Ids whose generation prompt states an age under `min_age` are
    dropped so that no image can depict an apparent minor; `male_34` is dropped (bare chest).
    """
    rows = []
    for f in sorted((ROOT / "datasets/portraits").glob("*.json")):
        m = re.search(r"a (\d+)-year-old (\w+) from (.*)", json.loads(f.read_text())["prompt"])
        if int(m[1]) >= min_age and f.stem not in exclude:
            rows.append(dict(id=f.stem, age=int(m[1]), sex=m[2], country=m[3]))
    rows.sort(key=lambda r: hashlib.sha1(r["id"].encode()).hexdigest())
    return rows[:n_dev], rows[n_dev:]
