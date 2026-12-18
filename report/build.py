"""Assemble the report sections into an IEEE-format PDF (LaTeX) and a Word copy (#23, #149).

    uv run --with pypandoc_binary python report/build.py [out_dir]

Writes report.md here and "What Did My MP Say - Final Report.pdf" and ".docx" (default: the team Drive's
final project/report/, so everyone sees the latest). Citations are pandoc keys into references.bib, rendered as
numbered IEEE references by ieee.csl. The PDF is typeset with IEEEtran by tectonic (brew install tectonic); the
Word copy keeps the style of reference.docx (make_style.py). Prints the PDF's page count.
"""

import re
import subprocess
import sys
import tempfile
from pathlib import Path

import pypandoc

HERE = Path(__file__).resolve().parent
DRIVE = Path.home() / "Library/CloudStorage/GoogleDrive-joseph.etse@ashesi.edu.gh/My Drive/NLP-GROUP-1/final project/report"
NAME = "What Did My MP Say - Final Report"
CITE = ["--citeproc", "--bibliography", str(HERE / "references.bib"), "--csl", str(HERE / "ieee.csl")]

front, *body = [(HERE / f).read_text() for f in sorted(p.name for p in HERE.glob("0*.md"))]
body = "\n\n".join(body) + "\n\n# References\n\n::: {#refs}\n:::\n"
text = front + "\n\n" + body
(HERE / "report.md").write_text(text)

out = Path(sys.argv[1]) if len(sys.argv) > 1 else DRIVE
out.mkdir(parents=True, exist_ok=True)

docx = out / f"{NAME}.docx"
pypandoc.convert_text(text, "docx", format="markdown", outputfile=str(docx),
                      extra_args=CITE + ["--reference-doc", str(HERE / "reference.docx")])
print(docx)

# IEEE title block from 00-front.md: title, course line, authors, links.
lines = [l for l in front.splitlines() if l.strip()]
title = lines[0].lstrip("# ")
course, authors, links = (re.sub(r"\*\*(.*?)\*\*", r"\1", l) for l in lines[1:4])
links = re.sub(r"(https://\S+)", r"\\url{\1}", links)
tex = pypandoc.convert_text(body, "latex", format="markdown", extra_args=CITE + [
    "--standalone", "-V", "documentclass=IEEEtran", "-V", "classoption=conference", "-V", "mainfont=Times New Roman", "-V", "colorlinks", "-V", "urlcolor=blue",
    "-V", f"title={title}", "-V", f"author={authors}\\\\{course}\\\\{links}"])
# IEEEtran is two-column, where longtable cannot run: set each table as a plain tabular in place.
tex = re.sub(r"\\begin\{longtable\}\[\]\{(.*?)\\end\{longtable\}",
             lambda m: "\\begin{center}\\footnotesize\\setlength{\\tabcolsep}{3pt}\\begin{tabular}{" + re.sub(
                 r"\\(endhead|endfirsthead|endfoot|endlastfoot)\n|\\bottomrule\\noalign\{\}\n", "", m.group(1))
             + "\\bottomrule\n\\end{tabular}\\end{center}", tex, flags=re.S)
with tempfile.TemporaryDirectory() as tmp:
    src = Path(tmp) / f"{NAME}.tex"
    src.write_text(tex)
    run = subprocess.run(["tectonic", "--keep-logs", "--outdir", tmp, str(src)], capture_output=True, text=True)
    log = (Path(tmp) / f"{NAME}.log").read_text(errors="ignore") if (Path(tmp) / f"{NAME}.log").exists() else ""
    missing = sorted(set(re.findall(r"Missing character: There is no (.)", log)))
    if run.returncode or missing:
        sys.exit(run.stderr[-3000:] + f"\nmissing glyphs: {missing}")
    pdf = out / f"{NAME}.pdf"
    pdf.write_bytes((Path(tmp) / f"{NAME}.pdf").read_bytes())
pages = next(l.split()[-1] for l in subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True).stdout.splitlines() if l.startswith("Pages"))
print(pdf, "pages:", pages)
