#!/usr/bin/env bash
# Build both PDFs. Figures are copied next to the sources so the folder compiles on its own.
set -e; cd "$(dirname "$0")"; mkdir -p figures
for f in $(grep -oh 'includegraphics\[[^]]*\]{[^}]*}' *.tex | sed 's/.*{//;s/}//' | sort -u); do cp ../figures/$f.pdf figures/; done
L="pdflatex -no-shell-escape -interaction=nonstopmode"
$L research_paper >/dev/null; bibtex research_paper >/dev/null || true; $L research_paper >/dev/null; $L research_paper | grep -aE "^!|undefined|Overfull|Output" || true
$L supplementary_material >/dev/null; $L supplementary_material | grep -aE "^!|undefined|Overfull|Output" || true
rm -f *.aux *.log *.out *.blg
