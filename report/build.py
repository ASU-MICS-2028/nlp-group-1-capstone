"""Assemble the report sections into one Word file and count its pages (#23).

    uv run --with pypandoc_binary python report/build.py [out_dir]

Writes report.md here and "What Did My MP Say - Final Report.docx" (default: the team Drive's final project/report/,
so everyone sees the latest), in the style of reference.docx (make_style.py). With LibreOffice installed it also writes a PDF and prints the page count.
"""

import re
import subprocess
import sys
from pathlib import Path

import pypandoc

HERE = Path(__file__).resolve().parent
DRIVE = Path.home() / "Library/CloudStorage/GoogleDrive-joseph.etse@ashesi.edu.gh/My Drive/NLP-GROUP-1/final project/report"
SOFFICE = Path("/Applications/LibreOffice.app/Contents/MacOS/soffice")

parts = [(HERE / f).read_text() for f in sorted(p.name for p in HERE.glob("0*.md"))]
refs = re.sub(r"^# References\n\n.*?\n\n", "# References\n\n", (HERE / "references.md").read_text(), count=1, flags=re.S)
text = "\n\n".join(parts + [refs])
(HERE / "report.md").write_text(text)

out = Path(sys.argv[1]) if len(sys.argv) > 1 else DRIVE
out.mkdir(parents=True, exist_ok=True)
docx = out / "What Did My MP Say - Final Report.docx"
pypandoc.convert_text(text, "docx", format="markdown", outputfile=str(docx),
                      extra_args=["--reference-doc", str(HERE / "reference.docx")])
print(docx)
if SOFFICE.exists():
    subprocess.run([str(SOFFICE), "--headless", "--convert-to", "pdf", "--outdir", str(out), str(docx)],
                   check=True, capture_output=True)
    pdf = docx.with_suffix(".pdf")
    pages = next(l.split()[-1] for l in subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True).stdout.splitlines() if l.startswith("Pages"))
    print(pdf, "pages:", pages)
