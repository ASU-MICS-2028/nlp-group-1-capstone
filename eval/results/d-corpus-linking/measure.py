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
