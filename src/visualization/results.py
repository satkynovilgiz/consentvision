"""Figures from measured data. python -m src.visualization.results"""
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import torch
from PIL import Image
from . import BLUE, COND, GREY, INK, LINE, NAVY, TEAL, export, style
from ..evaluation.stats import boot_ci
from ..models import LABELS, SPACES, load_decoder, load_encoder, load_stylizer
from ..preprocessing import ROOT, load_image, to_pil
from ..preprocessing.channels import CHANNEL_LABELS, apply_channel

ORDER = ["noise", "photoguard", "editshield", "consentvision"]
RES = ROOT / "results"
load = lambda n: pd.read_csv(RES / n / "metrics.csv")


def per_image(d, stage, metric, by, **flt):
    q = d[(d.stage == stage) & (d.metric == metric)]
    for k, v in flt.items():
        q = q[q[k].isin(v if isinstance(v, (list, tuple)) else [v])]
    return q.groupby(["image", "condition"] + by).value.mean().reset_index()


def mean_ci(v):
    lo, hi = boot_ci(v)
    return np.mean(v), lo, hi


def fig7(d):
    fig, axs = plt.subplots(1, 4, figsize=(7.1, 2.3), layout="constrained")
    n = d.image.nunique()
    for ax, (m, lab) in zip(axs, [("psnr", "PSNR (dB)\nhigher = closer"), ("ssim", "SSIM\nhigher = closer"), ("lpips", "LPIPS\nlower = closer"),
                                  ("id_cos", "Face similarity\nhigher = same person")]):
        q = d[(d.stage == "input") & (d.metric == m)]
        for i, c in enumerate(ORDER):
            v = q[q.condition == c].value.values
            _, col, mk = COND[c]
            ax.scatter(np.full(len(v), i) + np.linspace(-.24, .24, len(v)), np.sort(v), s=5, color=col, alpha=.35, lw=0)
            mu, lo, hi = mean_ci(v)
            ax.errorbar(i, mu, [[mu - lo], [hi - mu]], fmt=mk, color=col, ms=6, mec="white", mew=.8, capsize=2.5, lw=1.4, zorder=5)
        ax.set_title(lab, fontsize=8); ax.set_xticks([]); ax.set_xlim(-.5, 3.5); ax.grid(axis="y")
        if m == "lpips": ax.set_ylim(0)
    h = [plt.Line2D([], [], marker=COND[c][2], color=COND[c][1], ls="", ms=6, label=COND[c][0]) for c in ORDER]
    fig.legend(handles=h, loc="outside lower center", ncols=4)
    export(fig, "fig07_quality")


def fig8(d):
    fig, axs = plt.subplots(1, 2, figsize=(7.1, 2.9), layout="constrained", gridspec_kw=dict(width_ratios=[1.45, 1]))
    chs = ["none", "jpeg75", "webp75", "upload", "screenshot", "chain2"]
    tick = ["No\nprocessing", "JPEG\nq75", "WebP\nq75", "Upload", "Screen-\nshot", "Upload,\nscreenshot,\nre-upload"]
    q = per_image(d, "latent", "disp", ["channel"])
    r = per_image(d, "roundtrip", "lpips", ["channel"])
    for ax, t, cc, tk, yl in ((axs[0], q, chs, tick, "Latent displacement\n(relative, mean of 4 spaces)"),
                              (axs[1], r, ["none", "upload", "chain2"], [tick[0], tick[3], tick[5]], "Round-trip difference (LPIPS)")):
        for j, c in enumerate(ORDER):
            lab, col, mk = COND[c]
            s = [mean_ci(t[(t.condition == c) & (t.channel == ch)].value.values) for ch in cc]
            m, lo, hi = map(np.array, zip(*s))
            x = np.arange(len(cc)) + (j - 1.5) * .11
            ax.plot(x, m, color=col, lw=1 if c != "consentvision" else 1.6, alpha=.55, zorder=2)
            ax.errorbar(x, m, [m - lo, hi - m], fmt=mk, color=col, ms=5.5, mec="white", mew=.7, capsize=2, lw=1.2, zorder=4, label=lab)
        ax.set_xticks(range(len(cc)), tk); ax.set_ylabel(yl); ax.set_ylim(0); ax.grid(axis="y")
    axs[0].legend(*axs[0].get_legend_handles_labels()) if False else None
    fig.legend(*axs[0].get_legend_handles_labels(), loc="outside lower center", ncols=4)
    export(fig, "fig08_persistence")


def fig_spaces(d, ab):
    """Protection by latent space after the full chain, with leave-one-out ConsentVision."""
    ids = ab.image.unique()
    q = per_image(d[d.image.isin(ids)], "roundtrip", "lpips", ["space"], channel="chain2")
    a = per_image(ab, "roundtrip", "lpips", ["space"], channel="chain2")
    fig, ax = plt.subplots(figsize=(7.1, 2.5), layout="constrained")
    sp = ["sd1", "sdxl", "sd3", "flux1"]
    for i, k in enumerate(sp):
        for j, c in enumerate(ORDER):
            v = q[(q.condition == c) & (q.space == k)].value.values; mu, lo, hi = mean_ci(v)
            lab, col, mk = COND[c]
            ax.errorbar(i + (j - 2) * .14, mu, [[mu - lo], [hi - mu]], fmt=mk, color=col, ms=6, mec="white", mew=.7, capsize=2, lw=1.3,
                        label=lab + (" (this space attacked)" if c == "consentvision" else "") if i == 0 else None)
        if k != "sd1":
            v = a[(a.condition == f"holdout_{k}") & (a.space == k)].value.values; mu, lo, hi = mean_ci(v)
            ax.errorbar(i + 2 * .14, mu, [[mu - lo], [hi - mu]], fmt="o", color=TEAL, mfc="white", mew=1.5, ms=6, capsize=2, lw=1.3,
                        label="ConsentVision, this space held out" if i == 1 else None)
    ax.set_xticks(range(4), ["SD 1.x\n(attacked by both baselines)", "SDXL", "SD3", "FLUX.1"])
    ax.set_ylabel("Round-trip difference (LPIPS)"); ax.set_ylim(0); ax.grid(axis="y")
    fig.legend(loc="outside lower center", ncols=3)
    export(fig, "fig08b_spaces")


def fig9(d, bu):
    ids = bu.image.unique(); m8 = d[d.image.isin(ids)]
    fig, axs = plt.subplots(1, 2, figsize=(7.1, 2.6), layout="constrained", sharey=True)
    for ax, ch, t in zip(axs, ("none", "chain2"), ("Before re-sharing", "After upload, screenshot, re-upload")):
        for c in ORDER:
            pts = []
            for e, src, nm in ((4, bu, f"{c}_e4"), (8, m8, c), (16, bu, f"{c}_e16")):
                x = src[(src.stage == "input") & (src.metric == "lpips") & (src.condition == nm)].value.mean()
                y = per_image(src, "roundtrip", "lpips", [], channel=ch); y = y[y.condition == nm].value.mean()
                pts.append((x, y, e))
            lab, col, mk = COND[c]; p = np.array(pts)
            ax.plot(p[:, 0], p[:, 1], marker=mk, color=col, ms=6, mec="white", mew=.7, lw=1.4 if c != "consentvision" else 2, label=lab)
            if c == "consentvision":
                for x, y, e in pts: ax.annotate(f"{int(e)}/255", (x, y), (-4, 6) if e > 4 else (7, -9), textcoords="offset points", fontsize=7, color=col, ha="right" if e > 4 else "left")
        ax.set_title(t); ax.set_xlabel("Visible change to the photo (LPIPS)"); ax.grid(); ax.set_xlim(0); ax.set_ylim(0)
    axs[0].set_ylabel("Round-trip difference (LPIPS)")
    fig.legend(*axs[0].get_legend_handles_labels(), loc="outside lower center", ncols=4)
    export(fig, "fig09_tradeoff")


def fig10(t):
    fig, axs = plt.subplots(1, 2, figsize=(7.1, 2.3), layout="constrained")
    ax = axs[0]
    q = t[t["size"] == 256]
    for i, c in enumerate(["photoguard", "editshield", "consentvision"]):
        lab, col, mk = COND[c]; v = q[q.condition == c].seconds.values
        ax.barh(i, v.mean(), color=col, height=.55); ax.plot(v, np.full(len(v), i), "|", color=INK, ms=7)
        ax.text(v.max() + .25, i, f"{v.mean():.1f} s", va="center", fontsize=8)
    ax.set_yticks(range(3), [COND[c][0] for c in ("photoguard", "editshield", "consentvision")]); ax.invert_yaxis()
    ax.set_xlabel("Seconds per 256 px photo, 40 steps"); ax.set_xlim(0, q.seconds.max() * 1.25)
    ax = axs[1]; q = t[t.condition == "consentvision"].groupby("size").seconds.mean()
    ax.plot(q.index, q.values, "o-", color=BLUE, ms=6, mec="white")
    for x, y in q.items(): ax.annotate(f"{y:.0f} s", (x, y), (0, 7), textcoords="offset points", ha="center", fontsize=8)
    ax.set_xlabel("Photo side (px)"); ax.set_ylabel("Seconds, 40 steps"); ax.set_xticks(q.index); ax.set_ylim(0, q.max() * 1.2); ax.grid(axis="y")
    export(fig, "fig10_cost")


def ablation(d, ab):
    ids = ab.image.unique()
    names = [("consentvision", "Full method"), ("no_eot", "Without simulated re-sharing"), ("no_ensemble", "One latent space (SD 1.x)"),
             ("no_mask", "Without budget map"), ("no_smooth", "Without gradient smoothing")]
    al = pd.concat([d[(d.condition == "consentvision") & d.image.isin(ids)], ab])
    p = per_image(al, "roundtrip", "lpips", [], channel=["upload", "chain2"]); v = al[(al.stage == "input") & (al.metric == "lpips")]
    fig, axs = plt.subplots(1, 2, figsize=(7.1, 2.2), layout="constrained", sharey=True)
    for ax, q, lab in ((axs[0], p, "Protection after re-sharing\n(round-trip LPIPS, higher = stronger)"), (axs[1], v, "Visible change to the photo\n(LPIPS, lower = better)")):
        for i, (c, _) in enumerate(names):
            mu, lo, hi = mean_ci(q[q.condition == c].value.values); col = BLUE if i == 0 else GREY
            ax.errorbar(mu, i, xerr=[[mu - lo], [hi - mu]], fmt="o", color=col, ms=6.5 if i == 0 else 5.5, capsize=2.5, lw=1.4)
            if i == 0: ax.axvline(mu, color=BLUE, lw=.8, ls=(0, (3, 3)), zorder=0)
        ax.set_xlabel(lab); ax.set_xlim(0); ax.grid(axis="x")
    axs[0].set_yticks(range(len(names)), [n for _, n in names]); axs[0].invert_yaxis()
    export(fig, "fig14_ablation")


@torch.no_grad()
def qualitative(ids, enc, dec, sty):
    """fig03 original/protected, fig04 magnified change, fig11 what editors see, fig12 weak cases."""
    img = lambda i, c: load_image(RES / "main/images" / f"{i}__{c}.png")
    org = lambda i: load_image(ROOT / f"datasets/portraits/{i}.jpg", 256)
    rt = lambda x, k="sd1": dec[k](enc[k](x)).clamp(0, 1)

    def grid(rows, cols, rl, name, w, foot=None):
        r, c = len(rows), len(rows[0]); s = (w - .95) / c
        fig, axs = plt.subplots(r, c, figsize=(w, s * r + .32 + (.2 if foot else 0)), squeeze=False)
        fig.subplots_adjust(left=.95 / w, right=1, top=1 - .3 / fig.get_figheight(), bottom=(.2 if foot else 0) / fig.get_figheight(), wspace=.03, hspace=.03)
        for a in range(r):
            for b in range(c):
                axs[a, b].imshow(to_pil(rows[a][b]).resize((400, 400), Image.NEAREST if name == "fig04_difference" else Image.BICUBIC)); axs[a, b].set_xticks([]); axs[a, b].set_yticks([])
                for sp in axs[a, b].spines.values(): sp.set_visible(False)
                if a == 0: axs[a, b].set_title(cols[b], fontsize=8, loc="center", pad=4)
            axs[a, 0].set_ylabel(rl[a], rotation=0, ha="right", va="center", fontsize=8, labelpad=5)
        if foot: fig.text(.95 / w, .02, foot, fontsize=7, color=GREY)
        export(fig, name)

    cols = ["Original"] + [COND[c][0] for c in ORDER]
    grid([[org(i)] + [img(i, c) for c in ORDER] for i in ids[:3]], cols, ["", "", ""], "fig03_original_vs_protected", 7.1)
    i = ids[0]; x = org(i)
    amp = lambda y: ((y - x) * 255 / 8 * .5 + .5).clamp(0, 1)
    crop = lambda t: t[..., 60:140, 80:160]
    grid([[img(i, c) for c in ORDER], [amp(img(i, c)) for c in ORDER], [crop(amp(img(i, c))) for c in ORDER]], cols[1:],
         ["Protected\nphoto", "Change\n(x16)", "Change,\nface crop"], "fig04_difference", 6.6)
    ch = lambda y: apply_channel(y, "chain2")
    grid([[rt(org(i))] + [rt(img(i, c)) for c in ORDER], [rt(ch(org(i)))] + [rt(ch(img(i, c))) for c in ORDER],
          [sty(org(i))] + [sty(img(i, c)) for c in ORDER]], ["Unprotected"] + cols[1:],
         ["SD 1.x\nround trip", "Round trip\nafter\nre-sharing", "GAN\nstylization"], "fig11_what_models_see", 7.1)
    return grid, org, img, rt, ch


def main():
    style()
    d = load("main"); fig7(d); fig8(d)
    if (RES / "ablation/metrics.csv").exists():
        ab = load("ablation")
        if ab.image.nunique() >= 2: fig_spaces(d, ab); ablation(d, ab)
    if (RES / "budget/metrics.csv").exists(): fig9(d, load("budget"))
    if (RES / "timing.csv").exists(): fig10(pd.read_csv(RES / "timing.csv"))
    enc = {k: load_encoder(k) for k in SPACES}; dec = {k: load_decoder(k) for k in SPACES}; sty = load_stylizer()
    order = [json.loads(l)["image"] for l in (RES / "main/protection_log.jsonl").read_text().splitlines()][:12]
    grid, org, img, rt, ch = qualitative(order, enc, dec, sty)
    p = per_image(d, "roundtrip", "lpips", [], channel="chain2")
    p = p[(p.condition == "consentvision") & p.image.isin(order)].sort_values("value")
    weak = list(p.image[:3])
    grid([[org(i), img(i, "consentvision"), rt(ch(org(i))), rt(ch(img(i, "consentvision")))] for i in weak],
         ["Original", "ConsentVision", "Unprotected,\nre-shared, SD 1.x", "Protected,\nre-shared, SD 1.x"], [f"LPIPS\n{v:.3f}" for v in p.value[:3]], "fig12_weak_cases", 5.4)


if __name__ == "__main__":
    main()
