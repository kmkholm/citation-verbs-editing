# What professional editors did to the reporting verbs of every edited AESW citation sentence.
import json, collections
from pathlib import Path
from extract2 import nlp, verbs, prep
from align2 import fate
R = Path(__file__).resolve().parent.parent
if __name__ == "__main__":
    rows = [json.loads(l) for l in open(R/"data"/"cite_sentences.jsonl", encoding="utf-8")]
    rows = [r for r in rows if r["before"] != r["after"]]
    kw = dict(batch_size=300, n_process=5); c = collections.Counter()
    with open(R/"results"/"human_full.jsonl", "w", encoding="utf-8") as f:
        for r, b, a in zip(rows, nlp.pipe([prep(r["before"]) for r in rows], **kw), nlp.pipe([prep(r["after"]) for r in rows], **kw)):
            vb = verbs(b)
            if not vb: continue
            F = fate(b, a, vb); c.update(x[0] for x in F)
            f.write(json.dumps(dict(id=r["id"], domain=r["domain"], before=r["before"], after=r["after"], vb=vb, fate=F)) + "\n")
    print("human", dict(c), sum(c.values()))
