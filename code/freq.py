# Verb lemma frequencies in 50,000 sentences of the edited AESW text (reference for how common a verb is).
import re, random, json, collections
from pathlib import Path
from extract2 import nlp, prep
from build import load, clean
R = Path(__file__).resolve().parent.parent
if __name__ == "__main__":
    S = []
    for sp, t in load():
        if sp == "train": continue
        S += [clean(re.sub(r"<del>.*?</del>", "", m[1], flags=re.S)) for m in re.finditer(r"<sentence sid=\"[^\"]+\">(.*?)</sentence>", t, re.S)]
    random.Random(2026).shuffle(S); S = S[:50000]; c = collections.Counter(); n = 0
    for d in nlp.pipe([prep(s) for s in S], batch_size=400, n_process=5):
        n += len(d); c.update(t.lemma_.lower() for t in d if t.pos_ == "VERB")
    json.dump(dict(sentences=len(S), tokens=n, verbs=c), open(R/"results"/"verb_freq.json", "w")); print(len(S), n, c.most_common(8))
