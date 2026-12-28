"""Pre-specified and exploratory analysis. python experiments/analyze.py  ->  results/summary.json + tables"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from src.evaluation.stats import boot_ci, holm, paired
from src.preprocessing import load_image, split
R = Path(__file__).resolve().parents[1] / "results"
ORDER = ["noise", "photoguard", "editshield", "consentvision"]
load = lambda n: pd.read_csv(R / n / "metrics.csv")
d, ab, bu = load("main"), load("ablation"), load("budget")


def score(df, stage, metric, channels=None, spaces=None):
    q = df[(df.stage == stage) & (df.metric == metric)]
    if channels: q = q[q.channel.isin(channels)]
    if spaces: q = q[q.space.isin(spaces)]
    return q.groupby(["image", "condition"]).value.mean().unstack()


def desc(t):
    out = {}
    for c in t:
        lo, hi = boot_ci(t[c].dropna()); out[c] = dict(mean=t[c].mean(), sd=t[c].std(), lo=lo, hi=hi, n=int(t[c].notna().sum()))
    return out


S = {"n_main": d.image.nunique(), "n_ablation": ab.image.nunique(), "n_budget": bu.image.nunique()}
prim = score(d, "roundtrip", "lpips", ["upload", "chain2"])
S["primary"] = desc(prim)
S["quality"] = {m: desc(score(d, "input", m)) for m in ("psnr", "ssim", "lpips", "linf", "id_cos")}
S["roundtrip_by_channel"] = {ch: desc(score(d, "roundtrip", "lpips", [ch])) for ch in ("none", "upload", "chain2")}
S["roundtrip_ssim_by_channel"] = {ch: desc(score(d, "roundtrip", "ssim", [ch])) for ch in ("none", "upload", "chain2")}
S["disp_by_channel"] = {ch: desc(score(d, "latent", "disp", [ch])) for ch in ("none", "jpeg75", "webp75", "upload", "screenshot", "chain2")}
S["roundtrip_by_space_chain2"] = {k: desc(score(d, "roundtrip", "lpips", ["chain2"], [k])) for k in ("sd1", "sdxl", "sd3", "flux1")}
S["roundtrip_by_space_none"] = {k: desc(score(d, "roundtrip", "lpips", ["none"], [k])) for k in ("sd1", "sdxl", "sd3", "flux1")}
S["identity_roundtrip"] = {ch: desc(score(d, "roundtrip", "id_cos", [ch])) for ch in ("none", "chain2")}
_q = d[(d.stage == "roundtrip") & (d.metric == "id_cos") & (d.channel == "chain2")]
S["face_match_share_chain2"] = (_q.assign(m=_q.value > 0.363).groupby("condition").m.mean()).to_dict()   # OpenCV same-person threshold
S["gan"] = {ch: desc(score(d, "gan", "lpips", [ch])) for ch in ("none", "chain2")}
S["retained_after_chain"] = {c: S["roundtrip_by_channel"]["chain2"][c]["mean"] / S["roundtrip_by_channel"]["none"][c]["mean"] for c in ORDER}

inp = score(d, "input", "lpips")
T = {"H1 primary: ConsentVision - PhotoGuard-style": paired(prim.consentvision, prim.photoguard),
     "H2 primary: ConsentVision - EditShield-style": paired(prim.consentvision, prim.editshield),
     "H3 input LPIPS: ConsentVision - EditShield-style": paired(inp.consentvision, inp.editshield)}
held = {}
ids = ab.image.unique()
for k in ("sdxl", "sd3", "flux1"):
    a = score(ab, "roundtrip", "lpips", ["chain2"], [k])[f"holdout_{k}"]
    b = score(d[d.image.isin(ids)], "roundtrip", "lpips", ["chain2"], [k])
    held[k] = pd.concat([a.rename("holdout"), b], axis=1)
H = sum(held.values()) / 3
S["holdout"] = desc(H); S["holdout_by_space"] = {k: desc(v) for k, v in held.items()}
T["H4a held-out space: ConsentVision - PhotoGuard-style"] = paired(H.holdout, H.photoguard)
T["H4b held-out space: ConsentVision - EditShield-style"] = paired(H.holdout, H.editshield)
for k, p in zip(T, holm([v["p"] for v in T.values()])): T[k]["p_holm"] = p
S["tests"] = T
E = {}
for c in ("photoguard", "editshield", "consentvision"):
    E[f"primary {c} - noise"] = paired(prim[c], prim.noise)
sd1 = score(d, "roundtrip", "lpips", ["upload", "chain2"], ["sd1"]); oth = score(d, "roundtrip", "lpips", ["upload", "chain2"], ["sdxl", "sd3", "flux1"])
E["SD 1.x only: ConsentVision - EditShield-style"] = paired(sd1.consentvision, sd1.editshield)
E["Other spaces: ConsentVision - EditShield-style"] = paired(oth.consentvision, oth.editshield)
rt0 = score(d, "roundtrip", "lpips", ["none"], ["sd1"])
E["No re-sharing, SD 1.x: ConsentVision - PhotoGuard-style"] = paired(rt0.consentvision, rt0.photoguard)
eff = prim / inp
E["Protection per visible change (primary / input LPIPS): ConsentVision - EditShield-style"] = paired(eff.consentvision, eff.editshield)
S["efficiency"] = desc(eff)
S["exploratory"] = E
al = pd.concat([d[(d.condition == "consentvision") & d.image.isin(ids)], ab])
A, AI = score(al, "roundtrip", "lpips", ["upload", "chain2"]), score(al, "input", "lpips")
S["ablation"] = {c: dict(primary=desc(A)[c], input_lpips=desc(AI)[c], vs_full=None if c == "consentvision" else paired(A[c], A.consentvision)) for c in ("consentvision", "no_eot", "no_ensemble", "no_mask", "no_smooth")}
m8 = d[d.image.isin(bu.image.unique())]
S["budget"] = {}
for c in ORDER:
    for e, src, nm in ((4, bu, f"{c}_e4"), (8, m8, c), (16, bu, f"{c}_e16")):
        S["budget"][f"{c}_{e}"] = dict(input_lpips=score(src, "input", "lpips")[nm].mean(), psnr=score(src, "input", "psnr")[nm].mean(),
                                       none=score(src, "roundtrip", "lpips", ["none"])[nm].mean(), chain2=score(src, "roundtrip", "lpips", ["chain2"])[nm].mean())
meta = pd.DataFrame(split()[1]).set_index("id").loc[prim.index]
meta["luma"] = [float(load_image(R.parent / f"datasets/portraits/{i}.jpg", 256)[..., 40:190, 78:178].mean()) for i in meta.index]
meta["cv"] = prim.consentvision
g = meta.groupby("sex").cv
rho = spearmanr(meta.luma, meta.cv)
S["groups_exploratory"] = dict(by_prompt_sex={k: dict(n=len(v), mean=v.mean(), ci=boot_ci(v)) for k, v in g}, spearman_with_centre_brightness=dict(rho=rho.statistic, p=rho.pvalue))
# exploratory: equal visibility. Interpolate each image's ConsentVision curve at the EditShield-style input LPIPS (eps 8)
rows = []
for i in bu.image.unique():
    f = lambda df, c, st, ch: df[(df.image == i) & (df.condition == c) & (df.stage == st) & (df.metric == "lpips") & (df.channel == ch)].value.mean()
    x = [f(bu, "consentvision_e4", "input", "none"), f(m8, "consentvision", "input", "none"), f(bu, "consentvision_e16", "input", "none")]
    y = [f(bu, "consentvision_e4", "roundtrip", "chain2"), f(m8, "consentvision", "roundtrip", "chain2"), f(bu, "consentvision_e16", "roundtrip", "chain2")]
    t = f(m8, "editshield", "input", "none")
    rows.append((np.interp(t, x, y), f(m8, "editshield", "roundtrip", "chain2"), x[0] <= t <= x[2]))
mv = np.array(rows, float)
S["equal_visibility_exploratory"] = dict(paired(mv[:, 0], mv[:, 1]), consentvision=mv[:, 0].mean(), editshield=mv[:, 1].mean(), all_inside_range=bool(mv[:, 2].all()))
o3 = ["sdxl", "sd3", "flux1"]
S["ablation_spaces"] = {n: dict(paired(q.no_ensemble, q.consentvision), one_space=q.no_ensemble.mean(), four_spaces=q.consentvision.mean())
                        for n, q in (("sd1", score(al, "roundtrip", "lpips", ["upload", "chain2"], ["sd1"])), ("others", score(al, "roundtrip", "lpips", ["upload", "chain2"], o3)))}
# reproducibility: independent re-run of 2 images, if present
if (R / "repro/metrics.csv").exists():
    r = load("repro").merge(d, on=["image", "condition", "stage", "channel", "space", "metric"], suffixes=("_r", ""))
    S["reproducibility"] = dict(rows=len(r), max_abs_diff=float((r.value_r - r.value).abs().max()))
json.dump(S, open(R / "summary.json", "w"), indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
pd.DataFrame(T).T.to_csv(R / "tests_prespecified.csv"); pd.DataFrame(E).T.to_csv(R / "tests_exploratory.csv")
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
if __name__ == "__main__":
    f = lambda x: {k: {c: round(v["mean"], 3) for c, v in t.items()} for k, t in x.items()}
    print("PRIMARY", {c: tuple(round(v[k], 4) for k in ("mean", "sd", "lo", "hi")) for c, v in S["primary"].items()})
    for k in ("quality", "roundtrip_by_channel", "roundtrip_ssim_by_channel", "disp_by_channel", "roundtrip_by_space_none", "roundtrip_by_space_chain2", "identity_roundtrip", "gan"): print(k); print(pd.DataFrame(f(S[k])).T)
    print("retained", S["retained_after_chain"]); print(pd.DataFrame(T).T.to_string()); print(pd.DataFrame(E).T.to_string())
    print("eff", f({"e": S["efficiency"]})); print("holdout", f({"H": S["holdout"]}), f(S["holdout_by_space"]))
    for c, v in S["ablation"].items(): print(c, round(v["primary"]["mean"], 4), round(v["input_lpips"]["mean"], 4), v["vs_full"] and (round(v["vs_full"]["diff"], 4), round(v["vs_full"]["lo"], 4), round(v["vs_full"]["hi"], 4)))
    print(pd.DataFrame(S["budget"]).T.round(4)); print("EQVIS", S["equal_visibility_exploratory"]); print("ENS", S["ablation_spaces"]); print(S["groups_exploratory"]); print(S.get("reproducibility"))
