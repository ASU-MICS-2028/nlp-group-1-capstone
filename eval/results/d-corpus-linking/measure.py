"""Measure how many corpus speeches link to an MP (issue #6). Counts only: coverage, not accuracy.

Run (from the repo root, after building the corpus table):

    uv run python -m pipeline.data.build_corpus && PYTHONPATH=. uv run python eval/results/d-corpus-linking/measure.py > eval/results/d-corpus-linking/scores.json

Reads: common/mps.csv and data/utterances_corpus.csv (written by pipeline.data.build_corpus).
Writes: scores.json (to stdout): rows, rows per link method, named-member rows (those whose printed name
has a name word, by pipeline.data.link_speakers.speaker_tokens) and their link methods, the share of
those that link, the number of different MPs linked, the number of sittings, and the 40 named speakers
that most often stay unlinked. The presiding Speaker and groups are not named members, so they are not
counted against the share. d-link-check measures how many of the links are right.
"""
import collections, json, sys
from common.contracts import read_utterances, read_mps
from pipeline.data.link_speakers import speaker_tokens
mps=read_mps("common/mps.csv"); u=read_utterances("data/utterances_corpus.csv", mps=mps)
n=len(u); c=collections.Counter(x.link_method for x in u)
member=[x for x in u if speaker_tokens(x.speaker_raw)]; cm=collections.Counter(x.link_method for x in member)
unl=collections.Counter(x.speaker_raw for x in member if x.link_method=="unknown")
out={"rows":n,"by_link_method":dict(c.most_common()),"named_member_rows":len(member),"named_member_by_link_method":dict(cm.most_common()),
     "named_member_linked_share":round(1-cm["unknown"]/len(member),4),"people_linked":len({x.mp_id for x in u if x.mp_id}),
     "sittings":len({x.sitting_date for x in u}),"top_unlinked_named_speakers":unl.most_common(40)}
print(json.dumps(out,indent=1))
