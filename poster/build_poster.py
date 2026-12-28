"""Build every poster format from results/summary.json.  python poster/build_poster.py"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from layout import *
ROOT = Path(__file__).resolve().parents[1]; A = ROOT / "poster/assets"; OUT = ROOT / "poster/output"; OUT.mkdir(exist_ok=True)
S = json.loads((ROOT / "results/summary.json").read_text())
v = lambda t, c: S[t][c]["mean"]
P = {c: v("primary", c) for c in ("noise", "photoguard", "editshield", "consentvision")}
KEPT = {c: round(100 * x) for c, x in S["retained_after_chain"].items()}
RATIO = P["consentvision"] / P["photoguard"]
VIS = {c: S["quality"]["lpips"][c]["mean"] for c in P}
TITLE = "Robust Image Protection Against Non-Consensual Deepfakes in Social Media"
F, G = "female_1", "male_4"        # example portraits: synthetic adults (CC0), not among the 50 scored ones
AMBER, PURPLE = "#C2660A", "#7A3E9D"


def arrow(c, x, y, L, color=GREY, d="r", t=2.2):
    """Solid arrow built from a bar and a stepped head, so it stays editable in both formats."""
    c.el.append(("arrow", x, y, L, t, color, d))


# teach the writers one more element
_svg, _ppt = Canvas.svg, Canvas.pptx
def _arrow_poly(e):
    _, x, y, L, t, col, d = e
    h = t * 2.6; pts = [(0, -t / 2), (L - h, -t / 2), (L - h, -h / 1.6), (L, 0), (L - h, h / 1.6), (L - h, t / 2), (0, t / 2)]
    r = {"r": lambda a, b: (x + a, y + b), "l": lambda a, b: (x - a, y - b), "d": lambda a, b: (x - b, y + a), "u": lambda a, b: (x + b, y - a)}[d]
    return [r(*p) for p in pts]
def svg(self, path):
    arrows = [e for e in self.el if e[0] == "arrow"]; keep = self.el; self.el = [e for e in keep if e[0] != "arrow"]
    _svg(self, path); self.el = keep
    s = Path(path).read_text().rsplit("</svg>", 1)[0]
    s += "".join('<polygon fill="%s" points="%s"/>\n' % (e[5], " ".join(f"{a:.2f},{b:.2f}" for a, b in _arrow_poly(e))) for e in arrows)
    Path(path).write_text(s + "</svg>\n")
def pptx(self, path):
    from pptx import Presentation
    from pptx.dml.color import RGBColor
    keep = self.el; arrows = [e for e in keep if e[0] == "arrow"]; self.el = [e for e in keep if e[0] != "arrow"]
    _ppt(self, path); self.el = keep
    k = min(36000 if self.unit == "mm" else 9525, 51206400 / max(self.W, self.H)); P_ = Presentation(path); s = P_.slides[0]
    for e in arrows:
        pts = [(int(a * k), int(b * k)) for a, b in _arrow_poly(e)]
        fb = s.shapes.build_freeform(*pts[0]); fb.add_line_segments(pts[1:], close=True); sh = fb.convert_to_shape()
        sh.fill.solid(); sh.fill.fore_color.rgb = RGBColor.from_string(e[5][1:]); sh.line.fill.background(); sh.shadow.inherit = False
    P_.save(path)
Canvas.svg, Canvas.pptx = svg, pptx


def head(c, t, x, y, w, f):
    c.rect(x, y, w, f * .13, NAVY)
    return c.text(t, x, y + f * .42, w, f * 1.42, NAVY, True, lead=1.2) + f * .28


def big_poster(W, H, name, grow, people=True):
    c = Canvas(W, H, "mm"); M = 30; f = 10.0 if grow == 1 else 10.6           # f: body size in mm (28 to 30 pt)
    # ---- header
    hx = M
    y = c.text("ConsentVision", hx, 24, 520, 40, NAVY, True, lead=1.1)
    c.text(TITLE, hx, y + 1, 640, 16.5, NAVY, False, lead=1.22)
    c.text("Ilgiz Satkynov", hx, y + 47, 300, 12.5, BLUE, True)
    c.text("Independent Computer Vision Researcher  |  Apart Research Community Member  |  AI Safety & Digital Privacy", hx + 98, y + 48.7, 560, 10, GREY)
    bx = W - M - 455
    c.rect(bx, 24, 455, 112, NAVY, 5)
    yy = c.text("Main finding", bx + 14, 33, 300, 10, "#9FC3FF", True)
    c.text(f"A PhotoGuard-style protection is no better than random noise after re-sharing. Training for re-sharing keeps {KEPT['consentvision']}% of the effect.", bx + 14, yy + 1.5, 428, 18.2, WHITE, True, lead=1.24)
    top, bot = 152, H - 84
    gap = 24; wl, wr = (W - 2 * M - 2 * gap) * .285, (W - 2 * M - 2 * gap) * .315; wc = W - 2 * M - 2 * gap - wl - wr
    xl, xc, xr = M, M + wl + gap, M + wl + wc + 2 * gap

    # ---- left column
    def abstract(c, x, y, w):
        y = head(c, "Abstract", x, y, w, f)
        return c.text(f"Small changes to a photo can disrupt AI image editors. Social media then resizes and compresses the photo. We measured what is left, with {S['n_main']} synthetic adult portraits, three protection objectives, six sharing channels and four AI model families. The hypotheses were fixed in advance.", x, y, w, f)
    def motive(c, x, y, w):
        y = head(c, "Motivation", x, y, w, f)
        c.text("2.2%", x, y - 2, 84, 30, TEAL, True, lead=1.1)
        return max(y + 33, c.text("of 16,000+ people in 10 countries reported being a victim of non-consensual synthetic intimate imagery [7].", x + 84, y, w - 84, f))
    def problem(c, x, y, w):
        y = head(c, "What spreads is not your file", x, y, w, f)
        s = (w - 3 * 13) / 4; lab = ["Upload\nresized", "Screenshot\nre-sampled", "Re-upload\ncompressed"]
        if people: c.image(A / f"{F}_prot.jpg", x, y, s, s, "Protected synthetic portrait"); c.text("Your photo", x, y + s + 2, s, f * .9, NAVY, True)
        else: c.rect(x, y, s, s, NAVY, 3); c.text("Your photo", x, y + s * .32, s, f * (.9 if w > 315 else .86), WHITE, True, "center"); c.text("protected", x, y + s * .55, s, f * .86, "#C9D8EC", False, "center")
        for i, l in enumerate(lab):
            xx = x + (i + 1) * (s + 13); arrow(c, xx - 11.5, y + s / 2, 10)
            c.rect(xx, y, s, s, PALE, 3); a, b = l.split("\n")
            c.text(a, xx, y + s * .32, s, f * (.9 if w > 315 else .86), NAVY, True, "center"); c.text(b, xx, y + s * .55, s, f * .86, INK, False, "center")
        return y + s + (2 + f * 1.2 if people else 0)
    def related(c, x, y, w):
        y = head(c, "Related work", x, y, w, f)
        for t, b in (("Editing immunization", "PhotoGuard [1] and EditShield [2] disturb the model's image encoder. We study this family."),
                     ("Known weakness", "JPEG and resizing remove much of the effect [3, 4]."),
                     ("Known remedies", "Training through compression [5] and model ensembles [6]. Neither is our invention.")):
            y = c.text(t, x, y, w, f, BLUE, True); y = c.text(b, x, y, w, f) + f * .32
        return y - f * .32
    def questions(c, x, y, w):
        y = head(c, "Research questions", x, y, w, f)
        for i, t in enumerate(("How much protection survives re-sharing?", "Does it carry over to models it never saw?", "What does it cost in visible change and time?"), 1):
            c.text(str(i), x, y, 10, f * 1.15, TEAL, True); y = c.text(t, x + 11, y, w - 11, f) + f * .22
        return y

    # ---- center column
    def method(c, x, y, w):
        y = head(c, "ConsentVision learns a change that survives sharing", x, y, w, f)
        p = 62; g = 15; bw = (w - p - 3 * g) / 3; h1 = p
        if people: c.image(A / f"{G}_orig.jpg", x, y, p, p, "Original synthetic portrait")
        else: c.rect(x, y, p, p, PALE, 4); c.text("Original\nphoto", x, y + p / 2 - f * 1.3, p, f, NAVY, True, "center")
        X = [x + p + g + i * (bw + g) for i in range(3)]
        for i, (t, b, fc, col) in enumerate((("Add a small change", "At most 8 of 255 levels per pixel, half on smooth skin", PALE, BLUE), ("Simulate sharing", "Random resizing and JPEG, once or twice", "#E3F5F2", TEAL), ("Encode", "", "#E8EDF4", NAVY))):
            arrow(c, X[i] - g + 1.5, y + h1 / 2, g - 3); c.rect(X[i], y, bw, h1, fc, 4)
            yy = c.text(t, X[i] + 6, y + 6, bw - 9, f, col, True, lead=1.2)
            if b: c.text(b, X[i] + 6, yy + 2, bw - 10, f * .94, INK, lead=1.28)
        for j, n in enumerate(("SD 1.x", "SDXL", "SD3", "FLUX.1")):
            ww = (bw - 17) / 2; xx, yy = X[2] + 6 + (j % 2) * (ww + 5), y + 22 + (j // 2) * 19
            c.rect(xx, yy, ww, 15, WHITE, 2.5, LINE, .5); c.text(n, xx, yy + 2.1, ww, f * .88, INK, False, "center")
        y2 = y + h1 + 15; h2 = 47 if grow == 1 else 58
        arrow(c, X[2] + bw / 2, y + h1 + 1.5, 12, d="d")
        c.rect(X[2], y2, bw, h2, NAVY, 4); yy = c.text("Objective", X[2] + 6, y2 + 5, bw - 9, f, "#9FC3FF", True); c.text("Move the encoding away from the original", X[2] + 6, yy + .5, bw - 10, f * .92, WHITE, lead=1.22)
        c.rect(X[0], y2, 2 * bw + g, h2, WHITE, 4, BLUE, 1); yy = c.text("Update, 40 times", X[0] + 6, y2 + 5, bw * 2, f, BLUE, True); c.text("Blur the gradient, step along its sign, stay within the budget", X[0] + 6, yy + .5, 2 * bw, f * .94)
        arrow(c, X[2] - 1.5, y2 + h2 / 2, g - 3, BLUE, "l"); arrow(c, X[0] + bw / 2, y2 - 1.5, 12, BLUE, "u")
        c.rect(x, y2, p, h2, PALE, 4); c.text("Protected\nphoto", x, y2 + 7, p, f, BLUE, True, "center"); arrow(c, X[0] - 1.5, y2 + h2 / 2, g - 3, BLUE, "l")
        return y2 + h2
    def photos(c, x, y, w):
        y = head(c, "Before and after", x, y, w, f)
        g = 9; s = (w - 3 * g) / 4
        for i, (k, n, t, b) in enumerate(((F, "orig", "Original", "synthetic portrait"), (F, "prot", "Protected", "33 dB PSNR on average"), (G, "orig", "Original", "synthetic portrait"), (G, "prot", "Protected", f"LPIPS {VIS['consentvision']:.3f} on average"))):
            xx = x + i * (s + g); c.image(A / f"{k}_{n}.jpg", xx, y, s, s, f"{t} synthetic portrait")
            c.text(t, xx, y + s + 2.5, s + 5, f, NAVY, True); c.text(b, xx, y + s + 2.5 + f * 1.25, s + 8, f * .88, GREY)
        return y + s + 2.5 + f * 2.45
    def seen(c, x, y, w):
        y = head(c, "What the SD 1.x encoder keeps of the protection", x, y, w, f)
        g = 9; s = (w - 3 * g) / 4
        for i, (n, t, b, col) in enumerate((("rt_pg", "PhotoGuard-style", "before sharing", AMBER), ("rtc_pg", "PhotoGuard-style", "after: effect gone", AMBER), ("rt_cv", "ConsentVision", "before sharing", BLUE), ("rtc_cv", "ConsentVision", "after: texture stays", BLUE))):
            xx = x + i * (s + g); c.image(A / f"{F}_{n}.jpg", xx, y, s, s, f"{t}, {b}")
            c.text(t, xx, y + s + 2.5, s + 5, f * .95, col, True); c.text(b, xx, y + s + 2.5 + f * 1.25, s + 6, f * .88, GREY)
        return y + s + 2.5 + f * 2.45
    def table(c, x, y, w):
        y = head(c, "Results in numbers", x, y, w, f)
        cols = [("Before\nre-sharing", .33), ("After\nre-sharing", .50), ("Effect\nkept", .66), ("Visible change\n(lower is better)", .79)]; cw = w * .2
        for t, a in cols: c.text(t, x + w * a, y, cw, f * .88, GREY, True, "center")
        y += f * 2.75; ch = S["roundtrip_by_channel"]
        for k, n, col in (("consentvision", "ConsentVision", BLUE), ("editshield", "EditShield-style", PURPLE), ("photoguard", "PhotoGuard-style", AMBER), ("noise", "Random noise", GREY)):
            if k == "consentvision": c.rect(x, y, w, f * 1.95, PALE, 3)
            else: c.rect(x, y, w, .4, LINE)
            c.text(n, x + 5, y + f * .33, w * .33, f, col, True)
            for (_, a), t in zip(cols, (f"{ch['none'][k]['mean']:.3f}", f"{ch['chain2'][k]['mean']:.3f}", f"{KEPT[k]}%", f"{VIS[k]:.3f}")): c.text(t, x + w * a, y + f * .33, cw, f, INK, a == .50, "center")
            y += f * 1.95
        return c.text(f"Scores are LPIPS differences, mean of {S['n_main']} synthetic portraits. After: upload, screenshot, re-upload.", x, y + f * .35, w, f * .88, GREY)
    def unseen(c, x, y, w):
        y = head(c, "The effect carries over to unseen AI models", x, y, w, f)
        y = c.image(A / "holdout.png", x, y, w, alt="Difference after re-sharing on model families left out of training")
        return c.text(f"Each model family was left out of training in turn, then tested. n = {S['holdout']['holdout']['n']}, 95% intervals.", x, y + 1, w, f * .88, GREY)
    def workflow(c, x, y, w):
        y = head(c, "Every score compares two copies that took the same route", x, y, w, f)
        it = [(str(S["n_main"]), "portraits"), ("4", "conditions"), ("6", "channels"), ("4", "AI models"), ("5", "fixed tests")]
        g = 9; bw = (w - 4 * g) / 5; h = 43 * grow
        for i, (n, t) in enumerate(it):
            xx = x + i * (bw + g); c.rect(xx, y, bw, h, WHITE, 4, LINE, .7)
            c.text(n, xx + 6, y + 3.5, bw * .45, 22, BLUE, True, lead=1.1); c.text(t, xx + (32 if len(n) > 1 else 23), y + 7.5, bw - 22, f * .88, INK, lead=1.22) if False else c.text(t.replace("\n", " "), xx + 6, y + 27.5, bw + 4, f * .8 if len(t) > 14 else f * .86, INK, lead=1.15)
        return y + h

    # ---- right column
    def results(c, x, y, w):
        y = head(c, "One protection fades, two persist", x, y, w, f)
        y = c.image(A / "main.png", x, y, w, alt="Round-trip difference before and after the sharing chain, four conditions")
        return c.text(f"Mean of four model families, n = {S['n_main']}, 95% intervals. Higher = stronger protection.", x, y + 1, w, f * .86, GREY)
    def trade(c, x, y, w):
        y = head(c, "Stronger protection is easier to see", x, y, w, f)
        y = c.image(A / "trade.png", x, y, w, alt="Protection after re-sharing against visible change")
        return c.text(f"Budgets of 4, 8 and 16 of 255 levels, n = {S['n_budget']}.", x, y + 1, w, f * .86, GREY)
    def findings(c, x, y, w):
        y = head(c, "Findings", x, y, w, f)
        for a, b in ((f"{RATIO:.1f}x", "the PhotoGuard-style score after re-sharing"), (f"{S['holdout']['holdout']['mean']/S['holdout']['photoguard']['mean']:.1f}x", "on model families it never saw"), ("13 s", "per 256 px photo on two CPU cores")):
            c.text(a, x, y - 1.5, 46, 16.5, TEAL, True, lead=1.1); y = c.text(b, x + 48, y + 2.6, w - 48, f) + 5
        y = c.text("Not the strongest.", x, y, w, f, AMBER, True)
        return c.text(f"EditShield-style protects more ({P['editshield']:.3f} against {P['consentvision']:.3f}) with a more visible change. Sampling four families did not help.", x, y, w, f)
    def limits(c, x, y, w):
        y = head(c, "Limitations and next step", x, y, w, f)
        return c.text("We tested the encoding step, not finished diffusion edits. The person stays recognizable, and a GAN edit barely changed. Protection can be removed on purpose. Next: full editors on a GPU.", x, y, w, f)

    def column(blocks, x, w):
        d = Canvas(W, H, "mm"); hs = [b(d, x, 0, w) for b in blocks]
        g = (bot - top - sum(hs)) / (len(blocks) - 1); print(f"{name}: free {bot-top-sum(hs):.0f} mm, gap {g:.1f}")
        y = top
        for b, h in zip(blocks, hs): b(c, x, y, w); y += h + g
    column([abstract, motive, problem, related, questions], xl, wl)
    column([method, photos, seen, workflow] if people else [method, table, unseen, workflow], xc, wc)
    column([results, trade, findings, limits], xr, wr)
    # ---- footer
    y = H - 72; c.rect(0, H - 78, W, 78, "#EEF3F9"); s = 7.0
    rw = (W - 2 * M) * .56
    c.text("Selected references", M, y, rw, 8.8, NAVY, True)
    refs = ["[1] Salman et al. Raising the Cost of Malicious AI-Powered Image Editing. ICML 2023.", "[2] Chen et al. EditShield. ECCV 2024.", "[3] Sandoval-Segura et al. arXiv:2304.02234, 2023.",
            "[4] Sun et al. ACM MM 2026. doi 10.1145/3767308.3836342", "[5] Qu et al. DF-RAP. IEEE TIFS 2024.", "[6] Shim and Yoon. LEAT. Expert Syst. Appl. 2025.", "[7] Umbach et al. Non-Consensual Synthetic Intimate Imagery: Prevalence, Attitudes, and Knowledge in 10 Countries. CHI 2024.", ""]
    yy = y + 13
    for i in range(0, 8, 2):
        c.text(refs[i], M, yy, rw * (.62 if refs[i + 1] else 1), s)
        if refs[i + 1]: c.text(refs[i + 1], M + rw * .63, yy, rw * .38, s); yy += 10.2
    x2 = M + rw + 22; c.text("Acknowledgments", x2, y, 200, 8.8, NAVY, True)
    c.text("TAESD (O. B. Bohan), Faker portraits (CC0), AnimeGANv2, OpenCV Zoo. An AI assistant (Claude) helped with literature search, code, analysis and drafting. This research was conducted independently by Ilgiz Satkynov, a member of the Apart Research community. Community membership does not imply institutional sponsorship or endorsement.", x2, y + 13, 262, s, lead=1.4)
    x3 = x2 + 275; c.text("Contact", x3, y, 200, 8.8, NAVY, True); c.text("Ilgiz Satkynov\ngithub.com/satkynovilgiz" + ("\nAll people shown are computer-generated." if people else ""), x3, y + 13, W - x3 - M, s, lead=1.45)
    return c


def social(W, H, name):
    c = Canvas(W, H, "px"); M = 72; story = H > 1500
    y = M + (70 if story else -8)
    y = c.text("ConsentVision", M, y, W, 64, NAVY, True, lead=1.15); y = c.text(TITLE, M, y + 4, W - 2 * M, 31, GREY, lead=1.3) + (56 if story else 28)
    y = c.text("One upload can erase a photo's protection against AI editing", M, y, W - 2 * M, 56 if story else 50, NAVY, True, lead=1.14) + (44 if story else 40)
    w = W - 2 * M; g = 16; s = (w - 3 * g) / 4
    for i, (k, n, t) in enumerate(((F, "orig", "Original"), (F, "prot", "Protected"), (G, "orig", "Original"), (G, "prot", "Protected"))):
        c.image(A / f"{k}_{n}.jpg", M + i * (s + g), y, s, s, f"{t} synthetic portrait"); c.text(t, M + i * (s + g), y + s + 8, s, 25, GREY)
    y += s + (76 if story else 62); cw = 860 if story else 545; h = cw * 6.2 / 9.2; c.rect(M - 24, y - 14, w + 48, h + 28, WHITE, 18, LINE, 1.5); y = c.image(A / "main_social.png", M + (w - cw) / 2, y, cw, alt="Protection before and after re-sharing") + 34
    if story: y = c.text(f"After an upload, a screenshot and a re-upload, a PhotoGuard-style change is no better than random noise. ConsentVision keeps {KEPT['consentvision']}% of its effect.", M, y, w, 32, INK, lead=1.35) + 14
    else: y = c.text(f"ConsentVision keeps {KEPT['consentvision']}% of its effect after re-sharing.", M, y - 6, w, 29, INK, True, lead=1.35) + 4
    y = c.text("EditShield-style training protects more but shows more. No method makes a photo safe.", M, y, w, 32 if story else 27, AMBER, True, lead=1.35)
    c.text("Ilgiz Satkynov, Independent Computer Vision Researcher", M, H - M - (70 if story else 46), w, 27, NAVY, True); yy = H - M - (32 if story else 10); c.text("Apart Research Community Member | AI Safety & Digital Privacy", M, yy, w, 23, GREY); c.text(f"Encoder-stage test, {S['n_main']} synthetic portraits, not peer reviewed. People shown are AI-generated.", M, yy + 32, w, 20, GREY)
    print(name, "text ends", round(y), "footer", H - M - (70 if story else 46)); return c


def carousel():
    W, H, M = 1080, 1350, 84; out = []
    def base(n, dark=False):
        c = Canvas(W, H, "px", NAVY if dark else BG); c.text("ConsentVision", M, H - 92, 500, 26, "#9FC3FF" if dark else BLUE, True); c.text(f"{n} / 6", W - M - 200, H - 92, 200, 26, "#9FB3CC" if dark else GREY, False, "right"); return c
    w = W - 2 * M
    c = base(1, True); y = c.text("Can a photo carry its own protection against AI editing?", M, 150, w, 84, WHITE, True, lead=1.12)
    y = c.text("And is any of it left after social media has compressed it?", M, y + 34, w, 42, "#C9D8EC", lead=1.35); s = 444
    c.image(A / f"{F}_prot.jpg", M, H - 250 - s, s, s, "Protected synthetic portrait of a woman"); c.image(A / f"{G}_prot.jpg", M + s + 24, H - 250 - s, s, s, "Protected synthetic portrait of a man"); c.text("Both photos are protected. Both people are computer-generated.", M, H - 232, w, 28, "#9FB3CC")
    out.append(c)
    c = base(2); y = c.text("The copy that spreads is not the file you protected", M, 110, w, 66, NAVY, True, lead=1.15) + 50
    for t, b in (("Upload", "The photo is made smaller and compressed."), ("Screenshot", "Every pixel is sampled again."), ("Re-upload", "It is compressed a second time.")):
        c.rect(M, y, w, 170, WHITE, 16, LINE, 1.5); c.text(t, M + 36, y + 30, w, 44, BLUE, True); c.text(b, M + 36, y + 92, w - 70, 34); y += 194
    c.text("In a survey of over 16,000 people in 10 countries, 2.2% reported being a victim of non-consensual synthetic intimate imagery (Umbach et al., CHI 2024).", M, y + 24, w, 32, GREY, lead=1.38); out.append(c)
    c = base(3); y = c.text("Practice for the journey", M, 110, w, 66, NAVY, True, lead=1.15); y = c.text("ConsentVision adds a small change to the photo and tests it, 40 times, against simulated sharing.", M, y + 14, w, 36, INK, lead=1.38) + 40
    for i, (t, b, col) in enumerate((("1  Change", "At most 8 of 255 levels per pixel, less on smooth skin", BLUE), ("2  Simulate", "Resize and JPEG, once or twice", TEAL), ("3  Look through the model's eyes", "SD 1.x, SDXL, SD3 or FLUX.1 encoder", NAVY), ("4  Adjust", "Keep what still disturbs the encoding", BLUE))):
        c.rect(M, y, 10, 128, col); c.text(t, M + 38, y + 8, w, 42, col, True); c.text(b, M + 38, y + 68, w - 40, 34); y += 162
    c.text("Runs on a laptop-class CPU. Nothing leaves the computer.", M, y + 14, w, 34, GREY); out.append(c)
    c = base(4); y = c.text("One protection vanished. Two held on.", M, 110, w, 66, NAVY, True, lead=1.15) + 40
    h = w * 6.2 / 9.2; c.rect(M - 24, y - 16, w + 48, h + 32, WHITE, 18, LINE, 1.5); y = c.image(A / "main_social.png", M, y, w, alt="Results") + 46
    c.text(f"Higher means the AI model sees something more different from the real photo. Mean of four model families, {S['n_main']} portraits, 95% intervals.", M, y, w, 32, GREY, lead=1.38); out.append(c)
    c = base(5); y = c.text("What did not work", M, 110, w, 66, NAVY, True, lead=1.15) + 44
    for t, b in (("A simpler method was stronger", f"EditShield-style training scored {P['editshield']:.3f} against {P['consentvision']:.3f}, with a more visible change."), ("Four models were no better than one", "Splitting the effort across model families did not help."), ("Faces stay recognizable", "No method hid who is in the photo from a face recognizer."), ("Some AI edits ignore it", "A GAN style filter worked almost as usual.")):
        y = c.text(t, M, y, w, 42, AMBER, True); y = c.text(b, M, y + 4, w, 34, INK, lead=1.38) + 40
    out.append(c)
    c = base(6, True); y = c.text("A protected photo is harder to use after it spreads. It is not safe.", M, 150, w, 76, WHITE, True, lead=1.13) + 44
    y = c.text("Next: tests with full diffusion editors, real platforms and consenting participants.", M, y, w, 40, "#C9D8EC", lead=1.38) + 60
    y = c.text("Ilgiz Satkynov", M, y, w, 44, "#9FC3FF", True); y = c.text("Independent Computer Vision Researcher\nApart Research Community Member\nAI Safety & Digital Privacy\ngithub.com/satkynovilgiz", M, y + 4, w, 34, WHITE, lead=1.4) + 40
    c.text("Encoder-stage test on synthetic portraits. Not peer reviewed. An AI assistant helped with code, analysis and drafting. This research was conducted independently by Ilgiz Satkynov, a member of the Apart Research community. Community membership does not imply institutional sponsorship or endorsement.", M, y, w, 28, "#9FB3CC", lead=1.4); out.append(c)
    return out


if __name__ == "__main__":
    only = sys.argv[1:]
    for W, H, n, g in ((1189, 841, "poster_A0_landscape", 1.0), (1219.2, 914.4, "poster_48x36in", 1.12)):
        c = big_poster(W, H, n, g); c.svg(OUT / f"{n}.svg"); c.pptx(str(OUT / f"{n}.pptx")); render(OUT / f"{n}.svg", OUT / f"{n}.pdf", OUT / f"{n}.png", 7000)
    for W, H, n, g in ((1189, 841, "poster_no_photos_A0", 1.0), (1219.2, 914.4, "poster_no_photos_48x36in", 1.12)):
        c = big_poster(W, H, n, g, people=False); c.svg(OUT / f"{n}.svg"); c.pptx(str(OUT / f"{n}.pptx")); render(OUT / f"{n}.svg", OUT / f"{n}.pdf", OUT / f"{n}.png", 7000)
    for W, H, n in ((1080, 1350, "linkedin_portrait_1080x1350"), (1080, 1920, "instagram_story_1080x1920")):
        c = social(W, H, n); c.svg(OUT / f"{n}.svg"); render(OUT / f"{n}.svg", None, OUT / f"{n}.png")
    pages = []
    for i, c in enumerate(carousel(), 1):
        c.svg(OUT / f"carousel_{i}.svg"); render(OUT / f"carousel_{i}.svg", None, OUT / f"carousel_{i}.png"); pages.append(Image.open(OUT / f"carousel_{i}.png").convert("RGB"))
    pages[0].save(OUT / "linkedin_carousel.pdf", save_all=True, append_images=pages[1:], resolution=96)
    # document metadata
    from pypdf import PdfReader, PdfWriter
    from pptx import Presentation
    ACK = "This research was conducted independently by Ilgiz Satkynov, a member of the Apart Research community. Community membership does not imply institutional sponsorship or endorsement."; FULL = "ConsentVision: " + TITLE
    for q in OUT.glob("*.pdf"):
        w = PdfWriter(clone_from=PdfReader(q)); w.add_metadata({"/Title": FULL, "/Author": "Ilgiz Satkynov", "/Subject": ACK, "/Creator": "poster/build_poster.py"}); w.write(q)
    for q in OUT.glob("*.pptx"):
        d = Presentation(q); m = d.core_properties; m.title, m.author, m.last_modified_by, m.subject, m.comments = FULL, "Ilgiz Satkynov", "Ilgiz Satkynov", ACK, ""
        import datetime; m.created = m.modified = datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None); d.save(q)
