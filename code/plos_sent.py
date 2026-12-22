# PLOS articles -> citation sentences with a reporting verb; numbered citations become _CITE_.
import json, re, collections
from pathlib import Path
from extract2 import nlp, verbs, prep
R = Path(__file__).resolve().parent.parent
C = re.compile(r"\[\d+\](?:\s*[,–-]\s*\[\d+\])*")
if __name__ == "__main__":
    S = []
    for l in open(R/"data"/"plos_articles.jsonl", encoding="utf-8"):
        x = json.loads(l); b = x["body"] if isinstance(x["body"], str) else x["body"][0]
        for par in re.split(r"\s{2,}", b):
            for k, s in enumerate(re.split(r"(?<=[a-z\]\)][.?!])\s+(?=[A-Z])", re.sub(r"\bal\.\s", "al.~", par))):
                s = s.replace("al.~", "al. ").strip()
                if C.search(s) and 8 <= len(s.split()) <= 60 and s[-1] in ".?!":
                    S.append((x["id"], x["field"], re.sub(r"\s+([,.;:)])", r"\1", C.sub("_CITE_", s))))
    S = list(dict.fromkeys(S)); print("citation sentences", len(S), flush=True); n = collections.Counter()
    with open(R/"data"/"plos_sentences.jsonl", "w", encoding="utf-8") as f:
        for i, ((d, fl, s), doc) in enumerate(zip(S, nlp.pipe([prep(s) for _, _, s in S], batch_size=300, n_process=5))):
            v = verbs(doc)
            if v: n[fl] += 1; f.write(json.dumps(dict(id=f"plos-{i}", doc=d, domain=fl, before=s, vb=v)) + "\n")
    print("with reporting verb", sum(n.values()), dict(n))
