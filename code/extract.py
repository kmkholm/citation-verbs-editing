# Finds reporting verbs tied to a citation. Citation marks in the corpus are placeholder tokens such as _CITE_.
import re, spacy
from lexicon import LEX
CITE = re.compile(r"_CITE_|\(\s*[A-Z][^()]*\b(?:19|20)\d\d[a-z]?\s*\)|\b(?:19|20)\d\d[a-z]?\s*\)|\[\d+(?:\s*[,-]\s*\d+)*\]")
nlp = spacy.load("en_core_web_sm", disable=["ner"])
def has_cite(s): return bool(CITE.search(s))
def verbs(sent):
    out = []
    for t in (nlp(sent) if isinstance(sent, str) else sent):
        if t.pos_ not in ("VERB",) or t.lemma_.lower() not in LEX: continue
        kids = [c.dep_ for c in t.children]
        that = "ccomp" in kids
        subj = [c for c in t.children if c.dep_ in ("nsubj", "nsubjpass")]
        if any(c.lower_ in ("we", "i") for c in subj): continue          # the writer's own claim
        if not (that or subj or "agent" in kids): continue               # needs a source or a reported claim
        p, s = LEX[t.lemma_.lower()]
        out.append(dict(lemma=t.lemma_.lower(), process=p, strength=s, tense=t.tag_, that=that, i=t.i))
    return out
if __name__ == "__main__":
    T = [("Smith et al. _CITE_ suggest that the effect is small .", ["suggest"]),
         ("It has been shown that the rate is constant _CITE_ .", ["show"]),
         ("We show that the bound is tight _CITE_ .", []),
         ("This problem was studied by Jones _CITE_ .", ["study"]),
         ("Lee _CITE_ demonstrated that the model fails .", ["demonstrate"]),
         ("Brown (2019) argues that the claim is weak .", ["argue"]),
         ("The authors of _CITE_ claimed that no such map exists .", ["claim"])]
    ok = 0
    for s, g in T:
        r = [v["lemma"] for v in verbs(s)]; ok += r == g and has_cite(s); print("ok " if r == g else "BAD", r, "|", s)
    print(ok, "of", len(T)); print("verbs in lexicon", len(LEX))
