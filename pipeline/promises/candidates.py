"""Step 1 of promise tracking (#25, decision 0010): sentences that sound like a commitment.

A cheap, high-recall filter: Haiku decides later which of these are real pledges, so a false positive costs a
fraction of a cent and a miss costs the pledge. Procedural "will" (the Speaker calling Members, adjourning) is dropped.
"""

import re

SENT = re.compile(r"(?<=[.!?])\s+")
# No \b: the PDF text lost spaces at line breaks ("I willensure", "toYendi")
PLEDGE = re.compile(
    r"(\bI|we|government|ministry|assembly)\s*(will|shall|am going to|are going to|is going to|intend to|promise|"
    r"assure|pledge|undertake|commit)|(\bI|we)\s*(have\s*)?(promised|pledged|assured|undertook|committed)", re.I)
WORK = re.compile(r"build|construct|complet|provid|rehabilitat|repair|tarred|tarring|extend|connect|supply|establish|"
                  r"upgrad|award|releas|recruit|employ|ensure|deliver|install|drill|borehole|electrif|creat", re.I)
PROCEDURE = re.compile(r"\b(call on|put the question|adjourn|suspend|now read|now take|yield|give the floor|"
                       r"take questions|come to|move to|proceed to|allow|recognise|recognize)\b", re.I)


def sentences(text: str) -> list[str]:
    return [s for s in SENT.split(text.strip()) if s]


def candidates(text: str) -> list[str]:
    return [s for s in sentences(text) if PLEDGE.search(s) and WORK.search(s) and not PROCEDURE.search(s)]
