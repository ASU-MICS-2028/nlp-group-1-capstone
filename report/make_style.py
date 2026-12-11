"""Make report/reference.docx, the Word style build.py uses: 11 pt text, 2 cm margins, compact headings.

    uv run --with pypandoc_binary --with python-docx python report/make_style.py
"""
import io
import subprocess
from pathlib import Path

import pypandoc
from docx import Document
from docx.shared import Cm, Pt, RGBColor

out = Path(__file__).resolve().parent / "reference.docx"
raw = subprocess.run([pypandoc.get_pandoc_path(), "--print-default-data-file", "reference.docx"],
                     capture_output=True, check=True).stdout
doc = Document(io.BytesIO(raw))
for s in doc.sections:
    s.top_margin = s.bottom_margin = s.left_margin = s.right_margin = Cm(2)
st = doc.styles
for name in ("Normal", "Body Text", "First Paragraph", "Compact"):
    if name in [x.name for x in st]:
        f = st[name]
        f.font.name, f.font.size = "Calibri", Pt(11)
        f.paragraph_format.space_before, f.paragraph_format.space_after = Pt(0), Pt(5)
for name, size in (("Title", 17), ("Heading 1", 14), ("Heading 2", 12), ("Heading 3", 11)):
    h = st[name]
    h.font.size, h.font.color.rgb = Pt(size), RGBColor(0x1F, 0x3A, 0x5F)
    h.paragraph_format.space_before, h.paragraph_format.space_after = Pt(9 if name != "Heading 3" else 6), Pt(3)
doc.save(out)
print(out)
