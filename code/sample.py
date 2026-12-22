# The 2,000 sentences of the experiment: 1,200 from AESW (human-edited) and 800 from PLOS ONE, balanced over fields.
import json, random, collections
from pathlib import Path
R = Path(__file__).resolve().parent.parent
rd = random.Random(2026)
G = {"Astrophysics": "Physics", "Human Sciences": "Economics/Human Sciences", "Economics/Management": "Economics/Human Sciences"}
def ok(r): return 8 <= len(r["before"].split()) <= 60 and any(v["that"] or v["integral"] for v in r["vb"])
def fill(rows, N):                                               # equal shares; small fields give all they have
    by = collections.defaultdict(list)
    for r in rows: by[r["group"]].append(r)
    out = []; left = N; order = sorted(by, key=lambda k: len(by[k]))
    for i, k in enumerate(order):
        m = min(len(by[k]), left // (len(order) - i)); rd.shuffle(by[k])
        out += by[k][:m]; left -= m
    return out
A = [json.loads(l) for l in open(R/"results"/"human_full.jsonl", encoding="utf-8")]
A = [dict(r, src="aesw", group=G.get(r["domain"], r["domain"])) for r in A if ok(r)]
P, per = [], collections.Counter()
L = [json.loads(l) for l in open(R/"data"/"plos_sentences.jsonl", encoding="utf-8")]; rd.shuffle(L)
for r in L:
    if ok(r) and per[r["doc"]] < 5: per[r["doc"]] += 1; P.append(dict(r, src="plos", group=r["domain"]))
S = fill(A, 1200) + fill(P, 800)
with open(R/"data"/"sample2000.jsonl", "w", encoding="utf-8") as f:
    for r in S: f.write(json.dumps(r) + "\n")
print("available", len(A), len(P)); print(len(S), dict(collections.Counter((r["src"], r["group"]) for r in S)))
print("verbs", sum(len(r["vb"]) for r in S), collections.Counter(v["lemma"] for r in S for v in r["vb"]).most_common(25))
