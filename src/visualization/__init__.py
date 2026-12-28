"""Shared figure style: palette, condition identities, and three-format export."""
from pathlib import Path
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt

FIG = Path(__file__).resolve().parents[2] / "figures"
NAVY, BLUE, TEAL, INK, GREY, PALE = "#10243E", "#2563EB", "#0D9488", "#172033", "#475569", "#F1F5F9"
LINE = "#CBD5E1"
COND = {"noise": ("Random noise", "#8492A6", "s"), "photoguard": ("PhotoGuard-style", "#C2660A", "^"),
        "editshield": ("EditShield-style", "#7A3E9D", "D"), "consentvision": ("ConsentVision", BLUE, "o")}


def style(base=9):
    plt.rcParams.update({
        "font.family": "sans-serif", "font.sans-serif": ["Inter", "Helvetica Neue", "Arial", "Liberation Sans", "DejaVu Sans"],
        "font.size": base, "axes.titlesize": base, "axes.labelsize": base, "legend.fontsize": base - 1,
        "xtick.labelsize": base - 1.5, "ytick.labelsize": base - 1.5, "axes.titlelocation": "left",
        "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": GREY, "axes.linewidth": 0.8,
        "xtick.color": GREY, "ytick.color": GREY, "text.color": INK, "axes.labelcolor": INK, "axes.titlecolor": INK,
        "legend.frameon": False, "svg.fonttype": "none", "pdf.fonttype": 3, "savefig.dpi": 300,
        "savefig.bbox": "tight", "savefig.pad_inches": 0.04, "axes.axisbelow": True, "grid.color": "#E2E8F0", "grid.linewidth": 0.7})


def export(fig, name):
    FIG.mkdir(exist_ok=True)
    for ext in ("png", "svg", "pdf"):
        fig.savefig(FIG / f"{name}.{ext}", dpi=300 if ext == "png" else 230)
    plt.close(fig)
