# Scores the models and the human editors on the 2,000 sentences.
import json, re, collections, math
import numpy as np
from pathlib import Path
from extract2 import nlp, verbs, prep, CITE
from align2 import fate
from lexicon import LEX
R = Path(__file__).resolve().parent.parent
M = ["opus56", "sonnet55", "haiku55", "llama33", "gemma4", "commanda", "qwen25"]
WRITER = {"note", "mention", "say", "hold"}                        # writer's own comments unless a source is the subject
def valid(v): return v["integral"] or v["lemma"] not in WRITER
def clean(t):
    t = re.sub(r"^\s*(\*\*)?[^\n]{0,60}(sentence|version)[^\n]{0,20}:(\*\*)?\s*\n+", "", t.strip(), flags=re.I)
    return re.split(r"\n\s*\n", t.strip().strip('"'))[0].strip()
def main():
    rows = [json.loads(l) for l in open(R/"data"/"sample2000.jsonl", encoding="utf-8")]; byid = {r["id"]: r for r in rows}
    B = dict(zip(byid, nlp.pipe([prep(r["before"]) for r in rows], batch_size=200)))
    V = {i: [v for v in verbs(B[i]) if valid(v)] for i in byid}
    rec = []; qc = collections.Counter()
    def add(who, p, items):
        for (i, t), d in zip(items, nlp.pipe([prep(t) for _, t in items], batch_size=200)):
            lost = byid[i]["before"].count("_CITE_") - t.count("_CITE_"); qc[(who, p, "cite_lost")] += lost > 0; qc[(who, p, "n")] += 1
            qc[(who, p, "unchanged")] += t == byid[i]["before"]
            for v, f in zip(V[i], fate(B[i], d, V[i])):
                rec.append(dict(id=i, src=byid[i]["src"], group=byid[i]["group"], who=who, p=p, k=f[0], x=f[1], y=f[2], that=v["that"], integral=v["integral"], process=v["process"], s=v["strength"], vi=v["i"]))
    add("human", "edit", [(i, r["after"]) for i, r in byid.items() if r["src"] == "aesw"])
    for m in M:
        J = [json.loads(l) for l in open(R/"data"/"edited"/f"{m}.jsonl", encoding="utf-8")]
        for p in ("proofread", "polish"): add(m, p, [(j["id"], clean(j["reply"])) for j in J if j["p"] == p and j["reply"]])
        print("scored", m, flush=True)
    with open(R/"results"/"records.jsonl", "w", encoding="utf-8") as f:
        for r in rec: f.write(json.dumps(r) + "\n")
    json.dump({" ".join(k): v for k, v in qc.items()}, open(R/"results"/"qc.json", "w"), indent=1)
if __name__ == "__main__": main()
