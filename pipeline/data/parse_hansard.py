"""Turn the Daily Report PDFs since August 2024 into a second utterance table (#32, decision 0003).

    uv run python -m pipeline.data.parse_hansard    # reads data/hansard/pdfs/<date>.pdf, writes data/utterances_hansard.csv

The PDFs are downloaded by hand (parliament.gh's robots.txt disallows /epanel/, decision 0005; the list is
data/hansard/links.csv). Needs poppler's `pdftotext` (brew install poppler / apt install poppler-utils).
Never commit the PDFs or the table: they stay in git-ignored data/.

Reads:
    - data/hansard/pdfs/<date>.pdf, one per sitting (214 sittings, 3 Sep 2024 to 26 Nov 2026), turned into
      text by `pdftotext`, which reads the two columns in order;
    - common/mps.csv, for the speaker linker.
Writes:
    - data/utterances_hansard.csv, in the same columns as the corpus table (decision 0003): 56,135 speeches,
      about 33 s on a laptop (eval/results/d-hansard/run.md).

Place in the pipeline: it extends data/utterances_corpus.csv (build_corpus.py, which ends in July 2024)
to the present (decision 0015). pipeline/retrieval/bm25.py indexes both tables together.
"""

import csv
import re
import subprocess
from pathlib import Path

from common.contracts import MP, Utterance, read_mps
from pipeline.data.build_corpus import COLUMNS
from pipeline.data.link_speakers import Linker

ROOT = Path(__file__).resolve().parents[2]
PDFS = ROOT / "data" / "hansard" / "pdfs"
OUT = ROOT / "data" / "utterances_hansard.csv"

# A heading starts with a title or a role and ends at the first colon, at most 4 lines down:
# "Minority Leader (Dr Cassiel Ato\nBaah Forson): Mr Speaker, ..."
FIRST = ("Mr Mrs Ms Miss Madam Dr Prof Alhaji Hajia Nana Rev Hon Ing Lt Col Maj Capt Brig Gen Some The An "
         "Minority Majority Chairman Chairperson Deputy First Second Minister Attorney Leader").split()
PERSONAL = set(FIRST[:16])  # Mr ... Maj: a heading that starts with one names the member directly
SMALL ={"of", "the", "for", "and", "on", "in", "to", "/", "-", "–"}
DATE_HEADER = re.compile(r"\d{1,2}(st|nd|rd|th) [A-Z][a-z]+,? \d{4}")
TIME = re.compile(r"\d{1,2}[.:]\d{2} ?[ap]\.? ?m\.?")


def _heading(lines: list[str], i: int) -> tuple[str, str, int] | None:
    """(speaker, rest of the line after the colon, last line used) if a heading starts at line i.

    A heading starts with a word from FIRST (a title or role) and ends at the first colon within 4
    lines, because long role headings wrap. The text before the colon is only a heading if it looks like a
    name: at most 150 characters and 16 words, no sentence punctuation, and every word outside brackets
    capitalised or a small word like "of". That rule keeps "Mr Speaker, I said: ..." inside a speech.

    Args:
        lines: the sitting's lines, stripped.
        i: the line to test.

    Returns:
        (speaker with spaces collapsed, text after the colon, index of the line with the colon), or None.
    """
    if not lines[i].split() or lines[i].split()[0] not in FIRST:
        return None
    joined = ""
    for j in range(i, min(i + 4, len(lines))):
        joined = f"{joined} {lines[j]}".strip()
        if ":" in lines[j]:
            who, rest = joined.split(":", 1)
            outside = re.sub(r"\([^)]*\)", " ", who).split()  # the words outside brackets
            if len(who) > 150 or len(who.split()) > 16:  # too long for a name
                return None
            if re.search(r"[,.;?!\"“”]", who):  # a sentence, not a name
                return None
            for w in outside:
                if not (w[0].isupper() or w in SMALL):  # "Minister for Roads", but not "he said"
                    return None
            return (" ".join(who.split()), rest.strip(), j)
    return None


def speeches(text: str) -> list[tuple[str, str]]:
    """(speaker heading, speech) in order. Text before the first heading (contents, front matter) is dropped.

    Steps:
      1. Walk the lines. A heading starts a new speech; any text after its colon is the speech's first line.
      2. Drop page furniture: the running header (a date line, then the section title under it, unless
         that line ends like a sentence), blank lines, column numbers, times ("10.15 a.m."), and lines with
         no lowercase letter (ALL-CAPS section titles).
      3. Every other line joins the current speech. Words split by a line-end hyphen ("Afenyo-" /
         "Markin") are joined back, and speeches left empty are dropped.

    Args:
        text: one sitting's text from pdftotext.

    Returns:
        (heading, speech text) pairs.
    """
    lines = [ln.strip() for ln in text.splitlines()]
    out = []  # [speaker heading, [lines of the speech]]
    i = 0
    skip_title = False
    while i < len(lines):
        ln = lines[i]
        h = _heading(lines, i)
        if h:
            first = [h[1]] if h[1] else []  # the speech may start on the heading's own line
            out.append([h[0], first])
            i = h[2] + 1
            continue
        i += 1
        if DATE_HEADER.fullmatch(ln):
            skip_title = True  # the running header: the date, then the section title
            continue
        if skip_title and ln:
            skip_title = False
            if not re.search(r"[.,;:?!]$", ln):
                continue
        # page furniture: column numbers, times, ALL-CAPS section headings
        if not out or not ln or ln.isdigit() or TIME.fullmatch(ln) or not re.search(r"[a-z]", ln):
            continue
        out[-1][1].append(ln)
    result = []
    for who, body in out:
        s = re.sub(r"(\w)- (\w)", r"\1-\2", " ".join(body))  # "Afenyo-\nMarkin"
        if s:
            result.append((who, s))
    return result


def who(heading: str) -> str:
    """The name the linker should see: the one in brackets after a role ("Minority Leader (Dr ...)").
    The chair stays as it is, so it links as `unknown` like the corpus's "Speaker".

    A heading that starts with a personal title (PERSONAL: Mr, Dr, ...) already names the member, and a
    Speaker or chair heading must stay `unknown`; both are returned whole. Otherwise the first bracket that
    is not a party and seat (those hold a long dash between the two) or "(MP)" is the name; with no such
    bracket the heading is returned as it is.
    """
    role = heading.split("(")[0]
    if role.split() and role.split()[0] in PERSONAL or re.search(r"speaker|chair", role, re.I):
        return heading  # a named member ("Dr X (NPP — Walewale)"): the linker drops the brackets itself
    for g in re.findall(r"\(([^)]*)\)", heading):  # the first bracket that is a name, not "(NPP — Walewale)" or "(MP)"
        if "—" not in g and g.strip() != "MP":
            return g.strip()
    return heading


def build(sittings: dict[str, str], out: Path, mps: list[MP]) -> int:
    """Split each sitting into speeches, link the speakers, and write the utterance table.

    The utt_id is "hansard_pdf:<date>:<number in the sitting>" and the source_ref "<date>.pdf#<number>",
    so a quote can be traced back to its PDF.

    Args:
        sittings: ISO date -> the sitting's text.
        out: where to write the table; its folder is made if needed.
        mps: the MP list.

    Returns:
        The number of utterances written.
    """
    linker = Linker(mps)
    n = 0
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(COLUMNS)
        for day in sorted(sittings):
            rows = speeches(sittings[day])
            links = linker.link_sitting(day, [who(s) for s, _ in rows])
            for seq, ((speaker, text), (mp_id, method)) in enumerate(zip(rows, links), 1):
                u = Utterance(f"hansard_pdf:{day}:{seq:05d}", day, "hansard_pdf", f"{day}.pdf#{seq}", speaker, mp_id, method, text)
                w.writerow([u.utt_id, u.sitting_date, u.source, u.source_ref, u.speaker_raw, u.mp_id or "", u.link_method, u.text])
                n += 1
    return n


def main() -> None:
    """Run pdftotext on every PDF in data/hansard/pdfs/ and build data/utterances_hansard.csv."""
    sittings = {}  # date -> the sitting's text
    for p in sorted(PDFS.glob("*.pdf")):
        sittings[p.stem] = subprocess.run(["pdftotext", str(p), "-"], capture_output=True, text=True, check=True).stdout
    n = build(sittings, OUT, read_mps(ROOT / "common" / "mps.csv"))
    print(f"wrote {n} utterances from {len(sittings)} sittings to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
