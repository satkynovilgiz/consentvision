"""Paired statistics. The image is the unit of analysis; spaces and channels are averaged first."""
import numpy as np
from scipy.stats import wilcoxon


def boot_ci(v, n=10000, seed=0, level=0.95):
    """Percentile bootstrap CI of the mean, resampling images."""
    v = np.asarray(v, float)
    idx = np.random.default_rng(seed).integers(0, len(v), (n, len(v)))
    return tuple(np.quantile(v[idx].mean(1), [(1 - level) / 2, (1 + level) / 2]))


def paired(a, b):
    """a - b, paired by image: mean difference, CI, Cohen's d_z, rank-biserial r, two-sided Wilcoxon p."""
    d = np.asarray(a, float) - np.asarray(b, float)
    nz = d[d != 0]
    r = np.argsort(np.argsort(np.abs(nz))) + 1.0
    rb = float((r[nz > 0].sum() - r[nz < 0].sum()) / r.sum()) if len(nz) else 0.0
    lo, hi = boot_ci(d)
    return dict(n=len(d), diff=float(d.mean()), lo=lo, hi=hi, dz=float(d.mean() / d.std(ddof=1)), rank_biserial=rb,
                share_positive=float((d > 0).mean()), p=float(wilcoxon(d).pvalue))


def holm(p):
    p = np.asarray(p, float)
    o, m, out, run = np.argsort(p), len(p), np.empty(len(p)), 0.0
    for i, k in enumerate(o):
        run = max(run, min(1.0, (m - i) * p[k]))
        out[k] = run
    return out
