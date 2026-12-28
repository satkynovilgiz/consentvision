"""Paired evaluation: every image is protected under every condition and sent through every channel.

All protection scores compare the *protected* and the *unprotected* copy after the same channel, so
damage done by the channel itself is not counted as protection.
"""
import csv, json, time, resource
from dataclasses import asdict
from pathlib import Path
import torch
import yaml
from ..models import SPACES, load_encoder, load_decoder, load_stylizer
from ..preprocessing import ROOT, load_image, split, to_pil
from ..preprocessing.channels import apply_channel
from ..protection import Config, Protector
from ..metrics import psnr, ssim, lpips_distance, latent_displacement, FaceID

FIELDS = ["image", "condition", "stage", "channel", "space", "metric", "value"]


def make_config(d, seed):
    d = dict(d)
    d["eps"] = d.pop("eps255", 8) / 255
    if "spaces" in d:
        d["spaces"] = tuple(d["spaces"])
    return Config(seed=seed, **d)


@torch.no_grad()
def evaluate_image(x, protected, enc, dec, spec, stylize, face):
    """Yield (condition, stage, channel, space, metric, value) for one image."""
    box = face.box(x)
    e0 = face.embed(x, box) if box is not None else None
    for c, y in protected.items():
        for m, v in (("psnr", psnr(x, y)), ("ssim", ssim(x, y)), ("lpips", lpips_distance(x, y)),
                     ("linf", float((x - y).abs().max() * 255))):
            yield c, "input", "none", "", m, v
        if e0 is not None:
            yield c, "input", "none", "", "id_cos", face.cos(e0, face.embed(y, box))
    names = list(protected)
    for ch in spec["channels"]:
        batch = [apply_channel(x, ch)] + [apply_channel(protected[c], ch) for c in names]
        for k in SPACES:
            z = [enc[k](b) for b in batch]
            for c, zi in zip(names, z[1:]):
                yield c, "latent", ch, k, "disp", latent_displacement(zi, z[0])
            if ch in spec["decode_channels"]:
                r = [dec[k](zi).clamp(0, 1) for zi in z]
                for c, ri in zip(names, r[1:]):
                    yield c, "roundtrip", ch, k, "lpips", lpips_distance(ri, r[0])
                    yield c, "roundtrip", ch, k, "ssim", ssim(ri, r[0])
                if e0 is not None:
                    yield "unprotected", "roundtrip", ch, k, "id_cos", face.cos(e0, face.embed(r[0], box))
                    for c, ri in zip(names, r[1:]):
                        yield c, "roundtrip", ch, k, "id_cos", face.cos(e0, face.embed(ri, box))
        if ch in spec.get("gan_channels", []):
            g = [stylize(b) for b in batch]
            for c, gi in zip(names, g[1:]):
                yield c, "gan", ch, "animegan", "lpips", lpips_distance(gi, g[0])


def run(spec_path):
    spec = yaml.safe_load(Path(spec_path).read_text())
    torch.set_num_threads(spec.get("threads", 2))
    out = ROOT / "results" / spec["name"]
    out.mkdir(parents=True, exist_ok=True)
    dev, ev = split()
    ids = [r["id"] for r in (dev if spec["split"] == "dev" else ev)][spec.get("start", 0):][:spec["n"]]
    csv_path, info_path = out / "metrics.csv", out / "protection_log.jsonl"
    done = set()
    if info_path.exists():
        done = {json.loads(l)["image"] for l in info_path.read_text().splitlines()}
    if not csv_path.exists():
        csv_path.write_text(",".join(FIELDS) + "\n")
    protector = Protector()
    enc = {k: protector.encoder(k) for k in SPACES}
    dec = {k: load_decoder(k) for k in SPACES}
    stylize, face = load_stylizer(), FaceID()
    for n, i in enumerate(ids):
        if i in done:
            continue
        t0 = time.time()
        x = load_image(ROOT / f"datasets/portraits/{i}.jpg", spec.get("size", 256))
        prot, log = {}, {}
        for name, d in spec["conditions"].items():
            cfg = make_config(d, seed=spec.get("seed", 0) * 100003 + n)
            prot[name], info = protector(x, cfg)
            log[name] = dict(seconds=info["seconds"], loss=[round(v, 4) for v in info["loss"]], config=asdict(cfg))
            if n < spec.get("save_images", 0):
                (out / "images").mkdir(exist_ok=True)
                to_pil(prot[name]).save(out / "images" / f"{i}__{name}.png")
        rows = [[i, c, s, ch, k, m, f"{v:.6g}"] for c, s, ch, k, m, v in
                evaluate_image(x, prot, enc, dec, spec, stylize, face)]
        with csv_path.open("a", newline="") as f:
            csv.writer(f).writerows(rows)
        with info_path.open("a") as f:
            f.write(json.dumps(dict(image=i, conditions=log)) + "\n")
        print(f"{n + 1}/{len(ids)} {i} {time.time() - t0:.0f}s", flush=True)
    print("peak RSS MB", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024)
