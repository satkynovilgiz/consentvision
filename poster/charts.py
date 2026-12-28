"""Poster-scale charts from results/. Sizes are inches at print scale, text at least 24 pt."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import json
import numpy as np
import matplotlib.pyplot as plt
from src.visualization import BLUE, COND, GREY, INK, LINE, NAVY, TEAL, style
ROOT = Path(__file__).resolve().parents[1]
S = json.loads((ROOT / "results/summary.json").read_text())
OUT = ROOT / "poster/assets"; OUT.mkdir(exist_ok=True)
ORDER = ["consentvision", "editshield", "photoguard", "noise"]


def save(fig, n, dpi=220):
    fig.savefig(OUT / f"{n}.png", dpi=dpi, facecolor="white"); plt.close(fig)


def main_chart(w, h, base, name, dpi=220):
    """Dumbbell: round-trip difference before and after the re-sharing chain."""
    style(base); fig, ax = plt.subplots(figsize=(w, h), layout="constrained")
    k = base / 28
    for i, c in enumerate(ORDER):
        a, b = (S["roundtrip_by_channel"][ch][c] for ch in ("none", "chain2")); lab, col, _ = COND[c]
        ax.plot([a["mean"], b["mean"]], [i, i], color=col, lw=7 * k, alpha=.3, solid_capstyle="round")
        ax.plot(a["mean"], i, "o", ms=20 * k, mfc="white", mec=col, mew=4 * k)
        ax.errorbar(b["mean"], i, xerr=[[b["mean"] - b["lo"]], [b["hi"] - b["mean"]]], fmt="o", ms=22 * k, color=col, lw=4 * k, capsize=9 * k, capthick=3 * k)
        ax.text(b["mean"], i - .3, f"{b['mean']:.3f}", ha="center", va="bottom", color=col if c != "noise" else GREY, fontweight="bold", fontsize=base)
    ax.set_yticks(range(4), [COND[c][0] for c in ORDER]); ax.tick_params(axis="y", length=0, labelsize=base); ax.invert_yaxis(); ax.set_ylim(3.45, -.75)
    ax.set_xlim(0, max(S["roundtrip_by_channel"]["none"][c]["hi"] for c in ORDER) * 1.08); ax.spines["left"].set_visible(False); ax.grid(axis="x")
    ax.set_xlabel("Difference in what the AI model sees (LPIPS)")
    h1 = [plt.Line2D([], [], marker="o", ls="", ms=18 * k, mfc="white", mec=GREY, mew=4 * k, label="before re-sharing"),
          plt.Line2D([], [], marker="o", ls="", ms=18 * k, color=GREY, label="after upload, screenshot, re-upload")]
    fig.legend(handles=h1, loc="outside upper left", ncols=2, fontsize=base - 3)
    save(fig, name, dpi)


def trade_chart(w, h, base, name):
    style(base); fig, ax = plt.subplots(figsize=(w, h), layout="constrained"); k = base / 28
    for c in ORDER[::-1]:
        lab, col, mk = COND[c]; p = np.array([[S["budget"][f"{c}_{e}"][m] for m in ("input_lpips", "chain2")] for e in (4, 8, 16)])
        ax.plot(p[:, 0], p[:, 1], marker=mk, color=col, lw=(6 if c == "consentvision" else 4) * k, ms=17 * k, mec="white", mew=2 * k, label=lab)
    ax.set_xlabel("Visible change to your photo (LPIPS)"); ax.set_ylabel("Protection after\nre-sharing (LPIPS)"); ax.set_xlim(0); ax.set_ylim(0); ax.grid()
    fig.legend(*ax.get_legend_handles_labels(), loc="outside upper left", ncols=2, fontsize=base - 3)
    save(fig, name)


def holdout_chart(w, h, base, name):
    style(base); fig, ax = plt.subplots(figsize=(w, h), layout="constrained"); k = base / 28
    rows = [("holdout", "ConsentVision,\nmodel held out", TEAL), ("editshield", "EditShield-style", COND["editshield"][1]), ("photoguard", "PhotoGuard-style", COND["photoguard"][1]), ("noise", "Random noise", COND["noise"][1])]
    for i, (c, lab, col) in enumerate(rows):
        v = S["holdout"][c]
        ax.errorbar(v["mean"], i, xerr=[[v["mean"] - v["lo"]], [v["hi"] - v["mean"]]], fmt="o", ms=20 * k, color=col, lw=4 * k, capsize=9 * k, capthick=3 * k)
    ax.set_yticks(range(4), [r[1] for r in rows]); ax.tick_params(axis="y", length=0, labelsize=base); ax.set_ylim(3.5, -.5); ax.set_xlim(0); ax.grid(axis="x"); ax.spines["left"].set_visible(False)
    ax.set_xlabel("Difference after re-sharing (LPIPS), unseen models")
    save(fig, name)


CROP = {"female_1": (165, 25, 765, 625), "male_4": (85, 0, 725, 640)}        # closer view of the face, for display only


def photo_tiles(ids):
    """Example pictures: synthetic adults protected with the settings of configs/main.yaml. Illustrations, not among the scored images."""
    from PIL import Image
    import torch
    from src.metrics import lpips_distance, psnr
    from src.models import load_encoder, load_decoder
    from src.preprocessing import load_image, to_pil
    from src.preprocessing.channels import apply_channel
    from src.protection import Config, Protector
    P = Protector(); e, d = load_encoder("sd1"), load_decoder("sd1")
    for i in ids:
        x = load_image(ROOT / f"datasets/portraits/{i}.jpg", 256); y, p = (P(x, Config(method=m, seed=100003))[0] for m in ("consentvision", "photoguard"))
        print(i, "PSNR", round(psnr(x, y), 2), "LPIPS", round(lpips_distance(x, y), 3))
        t = {"orig": x, "prot": y}
        with torch.no_grad():
            for n, v in (("cv", y), ("pg", p)):
                t[f"rt_{n}"] = d(e(v)).clamp(0, 1); t[f"rtc_{n}"] = d(e(apply_channel(v, "chain2"))).clamp(0, 1)
        for n, v in t.items(): to_pil(v).resize((900, 900), Image.BICUBIC).crop(CROP[i]).resize((900, 900), Image.BICUBIC).save(OUT / f"{i}_{n}.jpg", quality=93)


if __name__ == "__main__":
    main_chart(14.2, 6.5, 30, "main"); trade_chart(14.2, 6.0, 28, "trade"); holdout_chart(14.2, 5.0, 28, "holdout")
    main_chart(9.2, 6.2, 22, "main_social", 110)
    photo_tiles(("female_1", "male_4"))
