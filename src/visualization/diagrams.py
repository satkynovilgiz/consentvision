"""Conceptual diagrams (no measured data). python -m src.visualization.diagrams"""
import textwrap
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
from PIL import Image
from . import BLUE, FIG, GREY, INK, LINE, NAVY, PALE, TEAL, export, style
from ..preprocessing import ROOT

AMBER = "#C2660A"


def canvas(w, h):
    fig = plt.figure(figsize=(w, h))
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, w); ax.set_ylim(0, h); ax.axis("off")
    return fig, ax


def box(ax, x, y, w, h, title, body="", fc="white", ec=LINE, tc=NAVY, fs=8.5, bfs=7.2, lw=1, wrap=None):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.06", fc=fc, ec=ec, lw=lw))
    if body:
        ax.text(x + .1, y + h - .1, title, fontsize=fs, fontweight="bold", color=tc, va="top")
        b = "\n".join(textwrap.fill(p, wrap or int(w * 17)) for p in body.split("\n"))
        ax.text(x + .1, y + h - .31 - .15 * title.count("\n"), b, fontsize=bfs, color=INK if fc != NAVY else "white", va="top", linespacing=1.3)
    else:
        ax.text(x + w / 2, y + h / 2, title, fontsize=fs, fontweight="bold", color=tc, ha="center", va="center", linespacing=1.25)


def arrow(ax, a, b, color=GREY, ls="-", rad=0.0, lw=1.3):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=9, color=color, lw=lw, ls=ls,
                                 connectionstyle=f"arc3,rad={rad}", shrinkA=0, shrinkB=0))


def photo(ax, path, x, y, s, ec=LINE):
    ax.imshow(Image.open(path).convert("RGB").resize((400, 400)), extent=(x, x + s, y, y + s), zorder=2)
    ax.add_patch(plt.Rectangle((x, y), s, s, fill=False, ec=ec, lw=1.2, zorder=3))
    ax.set_xlim(0, ax.figure.get_figwidth()); ax.set_ylim(0, ax.figure.get_figheight())


def fig1(img):
    fig, ax = canvas(7.1, 2.75)
    photo(ax, img, .1, 1.05, 1.15)
    ax.text(.675, .95, "You share a photo", ha="center", va="top", fontsize=8.5, fontweight="bold", color=NAVY)
    ax.text(.675, .75, "synthetic portrait", ha="center", va="top", fontsize=7, color=GREY)
    steps = [("Upload", "resized and\nre-compressed"), ("Screenshot", "re-sampled\nand re-saved"), ("Re-upload", "compressed\nagain")]
    for i, (t, b) in enumerate(steps):
        x = 1.75 + i * 1.12
        ax.add_patch(FancyBboxPatch((x, 1.15), .92, .95, boxstyle="round,pad=0,rounding_size=0.06", fc=PALE, ec=LINE))
        ax.text(x + .46, 1.88, t, ha="center", fontsize=8.5, fontweight="bold", color=NAVY)
        ax.text(x + .46, 1.72, b, ha="center", va="top", fontsize=7.2, linespacing=1.3)
        arrow(ax, (x - (.45 if i == 0 else .18), 1.62), (x - .03, 1.62))
    ax.text(3.33, 2.4, "Ordinary re-sharing changes every pixel", ha="center", fontsize=8.5, color=GREY)
    arrow(ax, (4.93, 1.62), (5.25, 1.62))
    box(ax, 5.28, 1.0, 1.72, 1.25, "AI editor encodes it", "The copy that reaches an editor is not the file you protected.", fc=NAVY, ec=NAVY, tc="white", wrap=26)
    ax.add_patch(plt.Rectangle((1.75, .3), 5.25, .035, color=TEAL))
    ax.text(1.75, .22, "Question: how much of a protection added before upload is still there at the encoder?", fontsize=8.5, color=TEAL, va="top", fontweight="bold")
    export(fig, "fig01_motivation")


def fig2(img):
    fig, ax = canvas(7.1, 3.75)
    photo(ax, img, .1, 2.05, 1.05)
    ax.text(.625, 1.97, "Photo $x$", ha="center", va="top", fontsize=8.5, color=NAVY, fontweight="bold")
    box(ax, 1.55, 2.0, 1.25, 1.15, "Add change", "$x+\\delta$, kept within\nthe budget $\\varepsilon\\,m(x)$", fc="#EFF6FF", ec=BLUE, wrap=60, bfs=7.4)
    box(ax, 3.1, 2.0, 1.55, 1.15, "Simulate sharing", "Random resize and\ndifferentiable JPEG,\nonce or twice", fc="#F0FDFA", ec=TEAL, wrap=30)
    box(ax, 4.95, 2.0, 2.05, 1.15, "Encode in one random space", "", fc="white", ec=NAVY)
    ax.patches[-1].set_facecolor(PALE); ax.texts[-1].set_position((5.975, 2.96)); ax.texts[-1].set_fontsize(8)
    for i, s in enumerate(["SD 1.x", "SDXL", "SD3", "FLUX.1"]):
        x, y = 5.05 + (i % 2) * .97, 2.48 - (i // 2) * .37
        ax.add_patch(FancyBboxPatch((x, y), .88, .29, boxstyle="round,pad=0,rounding_size=0.05", fc="white", ec=LINE))
        ax.text(x + .44, y + .145, s, ha="center", va="center", fontsize=7.6)
    for a, b in (((1.17, 2.575), (1.53, 2.575)), ((2.82, 2.575), (3.08, 2.575)), ((4.67, 2.575), (4.93, 2.575))):
        arrow(ax, a, b)
    box(ax, 4.95, .85, 2.05, .72, "Objective", "Push the latent away from the clean photo's latent", fc=NAVY, ec=NAVY, tc="white", wrap=30)
    arrow(ax, (5.975, 1.98), (5.975, 1.59))
    box(ax, 1.55, .85, 3.1, .72, "Update", "Smooth the gradient, take its sign, step, clip to the budget", fc="white", ec=BLUE, wrap=48)
    arrow(ax, (4.93, 1.21), (4.67, 1.21), BLUE); arrow(ax, (2.175, 1.59), (2.175, 1.98), BLUE)
    ax.text(2.27, 1.78, "repeat 40 times", fontsize=7.4, color=BLUE, va="center")
    box(ax, .1, .85, 1.1, .72, "Protected\nphoto", fc="#EFF6FF", ec=BLUE, tc=BLUE)
    arrow(ax, (1.53, 1.21), (1.22, 1.21), BLUE)
    ax.text(.1, .48, "$m(x)$ gives smooth skin and sky half the budget of textured areas. Encoders are distilled (about 1.2 M parameters), so the loop runs", fontsize=7.4, color=GREY)
    ax.text(.1, .3, "on a laptop-class CPU. One space and one chain are drawn per step, so a step costs about the same as a single-encoder attack.", fontsize=7.4, color=GREY)
    export(fig, "fig02_architecture")


def fig5():
    fig, ax = canvas(7.35, 3.35)
    cols = ["Family", "When it acts", "What it changes", "What it can stop", "What it cannot do"]
    xs = [.05, 1.78, 2.82, 3.95, 5.38]
    rows = [
        ("Editing immunization\n(PhotoGuard, EditShield)", "Before sharing", "Pixels, slightly", "Edits by models with a\nsimilar image encoder", "Protect copies already public;\nresist a determined remover"),
        ("Anti-personalization\n(Anti-DreamBooth, MetaCloak)", "Before sharing", "Pixels, slightly", "Fine-tuning a model\non your photos", "Stop single-image edits\nby design"),
        ("Style cloaks\n(Glaze, Mist)", "Before sharing", "Pixels, slightly", "Imitation of an\nartist's style", "Reliable defense, per later\nindependent tests"),
        ("Recognition cloaks\n(Fawkes, LowKey)", "Before sharing", "Pixels, slightly", "Face matching or\nrecognizer training", "Affect generation\nor editing"),
        ("Provenance\n(C2PA, watermarks)", "At capture or\ngeneration", "Metadata or a\nhidden mark", "Nothing directly;\nsupports verification", "Prevent an edit; metadata\ncan be stripped"),
    ]
    top = 3.05
    for x, c in zip(xs, cols):
        ax.text(x + .06, top + .1, c, fontsize=8.5, fontweight="bold", color=NAVY)
    ax.plot([0.05, 7.3], [top, top], color=NAVY, lw=1.2)
    for i, r in enumerate(rows):
        y = top - .56 * (i + 1)
        if i == 0:
            ax.add_patch(plt.Rectangle((.03, y + .01), 7.27, .54, fc="#EFF6FF", ec="none"))
        for j, (x, t) in enumerate(zip(xs, r)):
            ax.text(x + .06, y + .28, t, fontsize=7.3, va="center", fontweight="bold" if j == 0 and False else None, color=BLUE if (i == 0 and j == 0) else INK, linespacing=1.25)
        ax.plot([0.05, 7.3], [y, y], color=LINE, lw=.7)
    ax.text(.11, .06, "Shaded: the family studied here.", fontsize=7.3, color=GREY)
    export(fig, "fig05_approaches")


def fig6():
    fig, ax = canvas(7.1, 2.55)
    st = [("50 portraits", "synthetic adults,\nheld out from\nthe pilot"), ("4 conditions", "noise, PhotoGuard-\nstyle, EditShield-\nstyle, ConsentVision"),
          ("6 channels", "none, JPEG, WebP,\nupload, screenshot,\nchain of three"), ("4 latent spaces", "SD 1.x, SDXL,\nSD3, FLUX.1, plus\none GAN edit"),
          ("Paired scores", "protected against\nunprotected, same\nchannel and model")]
    for i, (t, b) in enumerate(st):
        x = .08 + i * 1.42
        last = i == 4
        ax.add_patch(FancyBboxPatch((x, 1.05), 1.24, 1.2, boxstyle="round,pad=0,rounding_size=0.06", fc=NAVY if last else PALE, ec=NAVY if last else LINE))
        ax.text(x + .09, 2.1, t, fontsize=8.8, fontweight="bold", color="white" if last else NAVY, va="top")
        ax.text(x + .09, 1.82, b, fontsize=7.4, color="white" if last else INK, va="top", linespacing=1.35)
        if i:
            arrow(ax, (x - .165, 1.65), (x - .015, 1.65))
    ax.text(.08, .75, "Fixed before the run: hypotheses, primary outcome, settings, split and tests (docs/protocol.md, committed after the pilot).", fontsize=7.6, color=INK)
    ax.text(.08, .5, "Unit of analysis: the image. 95% bootstrap intervals, paired effect sizes, Wilcoxon tests with Holm correction.", fontsize=7.6, color=INK)
    ax.text(.08, .25, "Not run: full diffusion edits, which need a GPU (notebooks/gpu_diffusion_editing.ipynb).", fontsize=7.6, color=AMBER)
    export(fig, "fig06_workflow")


def fig13():
    fig, ax = canvas(7.1, 2.1)
    st = [("1  Still images", "This study. One change per photo, tested through re-sharing.", BLUE, "done"),
          ("2  Real editors", "Confirm on full diffusion editors with a GPU, using harmless edits.", TEAL, "next"),
          ("3  Short clips", "Share one change across frames so it does not flicker; follow motion.", GREY, "planned"),
          ("4  Video codecs", "Train through H.264 or AV1 instead of JPEG; test re-uploads.", GREY, "planned")]
    for i, (t, b, c, s) in enumerate(st):
        x = .08 + i * 1.77
        ax.add_patch(plt.Rectangle((x, 1.72), 1.6, .05, color=c))
        ax.text(x, 1.6, t, fontsize=8.8, fontweight="bold", color=NAVY, va="top")
        ax.text(x, 1.33, textwrap.fill(b, 27), fontsize=7.5, va="top", linespacing=1.35)
        ax.text(x, .42, s, fontsize=7.5, color=c, va="top", fontweight="bold")
    ax.text(.08, .12, "Conceptual roadmap. No video experiment has been run.", fontsize=7.4, color=GREY)
    export(fig, "fig13_video_roadmap")


def timeline():
    ev = [(2020, ["Disrupting Deepfakes", "Fawkes"]), (2021, ["Unlearnable Examples", "LowKey"]), (2022, ["CMUA-Watermark", "TAFIM", "Anti-Forgery"]),
          (2023, ["PhotoGuard", "AdvDM, Mist, Glaze", "Anti-DreamBooth", "JPEG bypass shown", "IMPRESS"]),
          (2024, ["DF-RAP", "MetaCloak, SimAC", "EditShield", "PID, SDS"]), (2025, ["DiffusionGuard", "FastProtect, FaceLock", "DCT-Shield, LEAT", "FaceShield, BlurGuard", "Limits shown (Hönig)"]),
          (2026, ["DiffVax", "Sun et al. (chains)", "SRIM (resizing)", "Baek et al. benchmark", "Lee et al. (cross-VAE)"])]
    red = {"JPEG bypass shown", "IMPRESS", "Limits shown (Hönig)", "Sun et al. (chains)", "Baek et al. benchmark"}
    fig, ax = canvas(7.35, 2.2)
    ax.plot([.1, 7.25], [1.75, 1.75], color=NAVY, lw=1.4)
    for i, (y, names) in enumerate(ev):
        x = .1 + [0, 1.08, 2.18, 3.05, 4.05, 5.0, 6.13][i]
        ax.plot([x + .04], [1.75], "o", color=NAVY, ms=6)
        ax.text(x, 1.9, str(y), fontsize=9, fontweight="bold", color=NAVY)
        for j, n in enumerate(names):
            ax.text(x, 1.52 - j * .22, n, fontsize=6.6, color=AMBER if n in red else INK)
    ax.text(.1, .1, "Year of publication or preprint.", fontsize=7, color=GREY)
    ax.text(2.0, .1, "Orange: work that tests or breaks protections.", fontsize=7, color=AMBER)
    export(fig, "fig00_timeline")


if __name__ == "__main__":
    style()
    d = ROOT / "datasets/portraits"
    fig1(d / "male_91.jpg"); fig2(d / "male_91.jpg"); fig5(); fig6(); fig13(); timeline()
