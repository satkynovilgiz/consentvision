"""Word version of the paper: flatten LaTeX features pandoc drops, then tidy tables.  python paper/build_docx.py"""
import re, subprocess, tempfile
from pathlib import Path
from PIL import Image
P = Path(__file__).resolve().parent
s = (P / "research_paper.tex").read_text()
s = s.replace("\\input{tables}", (P / "tables.tex").read_text())
s = re.sub(r"\\(begin|end)\{(figure|table)\*\}", r"\\\1{\2}", s)
s = re.sub(r"\\resizebox\{\\columnwidth\}\{!\}\{(\\tab\w+)\}", r"\1", s)
s = re.sub(r"\\setlength\{\\tabcolsep\}\{\w+\}|\\cmidrule(\(\w+\))?\{[\d-]+\}", "", s)
defs = dict(re.findall(r"\\newcommand\{(\\tab\w+)\}\{(\\begin\{tabular\}.*?\\end\{tabular\})\}", s, flags=re.S))
s = re.sub(r"\\newcommand\{\\tab\w+\}\{\\begin\{tabular\}.*?\\end\{tabular\}\}", "", s, flags=re.S)
for k, v in defs.items(): s = re.sub(re.escape(k) + r"(?![a-z])", lambda m: v, s)
# numbered references
num = {}
for kind, word in (("figure", "Figure"), ("table", "Table")):
    for i, b in enumerate(re.findall(r"\\begin\{%s\}.*?\\end\{%s\}" % (kind, kind), s, flags=re.S), 1):
        num[re.search(r"\\label\{(.*?)\}", b)[1]] = i
        s = s.replace(b, b.replace("\\caption{", "\\caption{%s %d. " % (word, i)))
num["sec:related"] = 3; num["eq:score"] = 1
s = re.sub(r"\\eqref\{(.*?)\}", lambda m: f"({num[m[1]]})", s); s = re.sub(r"\\ref\{(.*?)\}", lambda m: str(num[m[1]]), s); s = re.sub(r"\\label\{.*?\}", "", s)
# simple inline math as text
U = {r"\times": "×", r"\pm": "±", r"\uparrow": "↑", r"\downarrow": "↓", r"\varepsilon": "ε", r"\approx": "≈", r"\sigma": "σ", r"\rho": "ρ", r"\delta": "δ"}
def plain(m):
    t = m[1]
    for a, b in U.items(): t = t.replace(a, b)
    t = t.replace("-", "−").replace("{,}", ",").replace("\\,", " ")
    t = re.sub(r"\^\{?(−?\d+)\}?", lambda q: "\\textsuperscript{%s}" % q[1], t)
    return t if re.fullmatch(r"[\w\s.,=×±↑↓ε≈σρδ−+/()%]*(\\textsuperscript\{−?\d+\})?", t) and "_" not in t else m[0]
s = re.sub(r"(?<!\\)\$([^$]{1,40})\$", plain, s)
with tempfile.TemporaryDirectory() as d:
    for f in (P.parent / "figures").glob("*.png"):
        i = Image.open(f).convert("RGB"); i.thumbnail((1700, 1700)); i.save(Path(d) / (f.stem + ".jpg"), quality=90)
    (Path(d) / "p.tex").write_text(s)
    subprocess.run(["pandoc", "p.tex", "--citeproc", f"--bibliography={P/'references.bib'}", "-M", "link-citations=true", "--default-image-extension=jpg", "--resource-path=.", "-o", str(P / "research_paper.docx")], cwd=d, check=True)
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.shared import Inches, Pt
D = Document(P / "research_paper.docx")
for sec in D.sections: sec.left_margin = sec.right_margin = Inches(.9); sec.top_margin = sec.bottom_margin = Inches(.9)
W = [[1.35, 1, .9, .9, 1.6, .9], [.45, 2.3, .4, 1.75, .5, .85, .95], [1.4, 1.1, 1.3, 1.3, 1.3], [2.3, .8, 2.3, 1.1]]
for t, w in zip(D.tables, W):
    t.autofit = False; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    pr = t._tbl.tblPr
    for e in pr.findall(qn("w:tblW")): pr.remove(e)
    for g, x in zip(t._tbl.tblGrid.findall(qn("w:gridCol")), w): g.set(qn("w:w"), str(int(x * 1440)))
    for r in t.rows:
        for c, x in zip(r.cells, w): c.width = Inches(x)
        for c in r.cells:
            for p in c.paragraphs:
                p.paragraph_format.space_after = p.paragraph_format.space_before = Pt(1)
                for u in p.runs: u.font.size = Pt(8.5)
for sh in D.inline_shapes:
    if sh.width > Inches(6.6): sh.height = int(sh.height * Inches(6.6) / sh.width); sh.width = Inches(6.6)
D.save(P / "research_paper.docx"); print(len(D.tables), "tables", len(D.inline_shapes), "figures")

from docx import Document as _D
_d = _D(P / "research_paper.docx"); _m = _d.core_properties
_m.title, _m.author, _m.last_modified_by = "ConsentVision: Robust Image Protection Against Non-Consensual Deepfakes in Social Media", "Ilgiz Satkynov", "Ilgiz Satkynov"
_m.subject = "This research was conducted independently by Ilgiz Satkynov, a member of the Apart Research community. Community membership does not imply institutional sponsorship or endorsement."
_d.save(P / "research_paper.docx")
