"""LaTeX tables from results/summary.json, so that no number in a table is typed by hand."""
import json
from pathlib import Path
R = Path(__file__).resolve().parents[1]; S = json.loads((R / "results/summary.json").read_text())
O = ["noise", "photoguard", "editshield", "consentvision"]; N = dict(noise="Random noise", photoguard="PhotoGuard-style", editshield="EditShield-style", consentvision="ConsentVision", unprotected="Unprotected")
m = lambda t, c, k=3: f"{t[c]['mean']:.{k}f}"
ms = lambda t, c, k=3: f"{t[c]['mean']:.{k}f} $\\pm$ {t[c]['sd']:.{k}f}"
o = []
q = S["quality"]
o.append("\\newcommand{\\tabquality}{\\begin{tabular}{@{}lcccc@{}}\\toprule\nCondition & PSNR (dB) $\\uparrow$ & SSIM $\\uparrow$ & LPIPS $\\downarrow$ & Face sim. $\\uparrow$\\\\\\midrule\n" + "\\\\\n".join(f"{N[c]} & {ms(q['psnr'],c,1)} & {ms(q['ssim'],c)} & {ms(q['lpips'],c)} & {ms(q['id_cos'],c)}" for c in O) + "\\\\\\bottomrule\\end{tabular}}")
r = S["roundtrip_by_channel"]; P = S["primary"]
o.append("\\newcommand{\\tabmain}{\\begin{tabular}{@{}lccccc@{}}\\toprule\n & \\multicolumn{3}{c}{Round-trip LPIPS $\\uparrow$ after} & Primary outcome & Kept after\\\\\\cmidrule(lr){2-4}\nCondition & no sharing & upload & full chain & mean [95\\% CI] & full chain\\\\\\midrule\n" + "\\\\\n".join(f"{N[c]} & {m(r['none'],c)} & {m(r['upload'],c)} & {m(r['chain2'],c)} & {P[c]['mean']:.3f} [{P[c]['lo']:.3f}, {P[c]['hi']:.3f}] & {100*S['retained_after_chain'][c]:.0f}\\%" for c in O) + "\\\\\\bottomrule\\end{tabular}}")
def pv(p):
    if p >= .001: return f"{p:.3f}"
    a, b = f"{p:.1e}".split("e"); return f"${a}\\times10^{{{int(b)}}}$"
sg = lambda v: f"${v:+.3f}$"
L = {"H1": ("H1", "ConsentVision $-$ PhotoGuard-style, primary", "supported"), "H2": ("H2", "ConsentVision $-$ EditShield-style, primary", "differs; baseline stronger"), "H3": ("H3", "ConsentVision $-$ EditShield-style, input LPIPS", "supported"),
     "H4a": ("H4", "Held-out space: ConsentVision $-$ PhotoGuard-style", "supported"), "H4b": ("H4", "Held-out space: ConsentVision $-$ EditShield-style", "\\textbf{refuted}; baseline stronger")}
o.append("\\newcommand{\\tabtests}{\\begin{tabular}{@{}llccccl@{}}\\toprule\n & Paired comparison & $n$ & Difference [95\\% CI] & $d_z$ & $p$ (Holm) & Outcome\\\\\\midrule\n" + "\\\\\n".join(
    f"{L[k.split()[0]][0]} & {L[k.split()[0]][1]} & {t['n']} & {sg(t['diff'])} [{sg(t['lo'])}, {sg(t['hi'])}] & {t['dz']:.2f} & {pv(t['p_holm'])} & {L[k.split()[0]][2]}" for k, t in S["tests"].items()) + "\\\\\\bottomrule\\end{tabular}}")
A = S["ablation"]; nm = dict(consentvision="Full method", no_eot="Without simulated re-sharing", no_ensemble="One space (SD 1.x) instead of four", no_mask="Without budget map", no_smooth="Without gradient smoothing")
o.append("\\newcommand{\\tabablation}{\\begin{tabular}{@{}lccc@{}}\\toprule\nVariant & Primary $\\uparrow$ & Change from full [95\\% CI] & Input LPIPS $\\downarrow$\\\\\\midrule\n" + "\\\\\n".join(
    f"{nm[c]} & {A[c]['primary']['mean']:.3f} & " + ("--" if not A[c]["vs_full"] else f"{sg(A[c]['vs_full']['diff'])} [{sg(A[c]['vs_full']['lo'])}, {sg(A[c]['vs_full']['hi'])}]") + f" & {A[c]['input_lpips']['mean']:.3f}" for c in nm) + "\\\\\\bottomrule\\end{tabular}}")
D = S["disp_by_channel"]; ch = dict(none="None", jpeg75="JPEG 75", webp75="WebP 75", upload="Upload", screenshot="Screenshot", chain2="Chain")
o.append("\\newcommand{\\tabdisp}{\\begin{tabular}{@{}lcccccc@{}}\\toprule\nCondition & " + " & ".join(ch.values()) + "\\\\\\midrule\n" + "\\\\\n".join(f"{N[c]} & " + " & ".join(m(D[k], c) for k in ch) for c in O) + "\\\\\\bottomrule\\end{tabular}}")
sp = dict(sd1="SD 1.x", sdxl="SDXL", sd3="SD3", flux1="FLUX.1")
o.append("\\newcommand{\\tabspaces}{\\begin{tabular}{@{}lcccccccc@{}}\\toprule\n & \\multicolumn{4}{c}{No re-sharing} & \\multicolumn{4}{c}{Full chain}\\\\\\cmidrule(lr){2-5}\\cmidrule(l){6-9}\nCondition & " + " & ".join(list(sp.values()) * 2) + "\\\\\\midrule\n" + "\\\\\n".join(f"{N[c]} & " + " & ".join(m(S[t][k], c) for t in ("roundtrip_by_space_none", "roundtrip_by_space_chain2") for k in sp) for c in O) + "\\\\\\bottomrule\\end{tabular}}")
o.append("\\newcommand{\\tabident}{\\begin{tabular}{@{}lcccc@{}}\\toprule\n & \\multicolumn{2}{c}{Face similarity after round trip} & \\multicolumn{2}{c}{GAN edit, LPIPS}\\\\\\cmidrule(lr){2-3}\\cmidrule(l){4-5}\nCondition & no sharing & full chain & no sharing & full chain\\\\\\midrule\n" + "\\\\\n".join(f"{N[c]} & {m(S['identity_roundtrip']['none'],c)} & {m(S['identity_roundtrip']['chain2'],c)} & " + (f"{m(S['gan']['none'],c)} & {m(S['gan']['chain2'],c)}" if c != "unprotected" else "-- & --") for c in ["unprotected"] + O) + "\\\\\\bottomrule\\end{tabular}}")
B = S["budget"]
o.append("\\newcommand{\\tabbudget}{\\begin{tabular}{@{}llcccc@{}}\\toprule\nCondition & $\\varepsilon$ & PSNR & Input LPIPS & No sharing & Full chain\\\\\\midrule\n" + "\\\\\n".join(f"{N[c] if e==4 else ''} & {e}/255 & {B[f'{c}_{e}']['psnr']:.1f} & {B[f'{c}_{e}']['input_lpips']:.3f} & {B[f'{c}_{e}']['none']:.3f} & {B[f'{c}_{e}']['chain2']:.3f}" for c in O for e in (4, 8, 16)) + "\\\\\\bottomrule\\end{tabular}}")
(R / "paper/tables.tex").write_text("\n".join(o) + "\n")
