# Reporting verbs that attribute a claim or an act to a cited source (stricter than extract.py).
import re, spacy
from lexicon import LEX
nlp = spacy.load("en_core_web_sm", disable=["ner"])
CITE = "Citeref"
def prep(x):                                                     # placeholders become name-like words so that the parser reads them as nouns
    for a, b in (("_CITE_", " Citeref "), ("_MATHDISP_", " Mathx "), ("_MATH_", " Mathx "), ("_REF_", " Refx ")): x = x.replace(a, b)
    return re.sub(r"\s+", " ", x).strip()
OWN = {"we", "i", "our", "my", "us"}
SELF = {"paper", "article", "section", "figure", "fig", "fig.", "table", "example", "theorem", "lemma", "equation", "eq", "refx", "mathx", "proof", "proposition", "corollary", "appendix"}
def verbs(sent):
    d = nlp(prep(sent)) if isinstance(sent, str) else sent
    cites = [t.i for t in d if CITE in t.text]
    out = []
    if not cites: return out
    for t in d:
        lem = t.lemma_.lower()
        if t.pos_ != "VERB" or lem not in LEX: continue
        ch = list(t.children)
        if any(c.tag_ == "TO" for c in ch): continue                                     # "to show that ..."
        if any(c.tag_ == "MD" and c.lower_ not in ("can", "could") for c in ch): continue  # "it should be noted that"
        head = t
        while head.dep_ == "conj" and head.head.pos_ == "VERB": head = head.head
        subj = [c for c in ch if c.dep_ in ("nsubj", "nsubjpass")] or [c for c in head.children if c.dep_ in ("nsubj", "nsubjpass")]
        if any(x.lower_ in OWN for s in subj for x in s.subtree): continue
        cs = any(CITE in x.text for s in subj for x in s.subtree)
        if any(s.lemma_.lower() in SELF for s in subj) and not cs: continue
        cc = [c for c in ch if c.dep_ == "ccomp"]
        that = bool(cc) and cc[0].i > t.i
        agent = any(c.dep_ == "agent" and any(CITE in x.text for x in c.subtree) for c in ch)
        near = any(c.dep_ in ("prep", "dobj", "npadvmod", "punct", "dep", "appos", "nmod") and any(CITE in x.text for x in c.subtree) for c in ch)
        incl = that and any(CITE in x.text for x in t.subtree)
        if not (cs or agent or (subj and near and t.dep_ != "amod") or incl): continue
        p, s = LEX[lem]
        out.append(dict(lemma=lem, process=p, strength=s, tense=t.tag_, that=that, i=t.i, integral=bool(cs or agent)))
    return out
if __name__ == "__main__":
    T = [("Smith et al. _CITE_ suggest that the effect is small .", ["suggest"]),
         ("It has been shown that the rate is constant _CITE_ .", ["show"]),
         ("We show that the bound is tight _CITE_ .", []),
         ("It should be noted that the rate is constant _CITE_ .", []),
         ("To show that it is positive we use the result of _CITE_ .", []),
         ("Figure 2 shows that the rate is constant _CITE_ .", []),
         ("This problem was studied by _CITE_ .", ["study"]),
         ("Lee _CITE_ demonstrated that the model fails .", ["demonstrate"]),
         ("The authors of _CITE_ claimed that no such map exists .", ["claim"]),
         ("In _CITE_ it is proved that the map is smooth .", ["prove"]),
         ("Lee _CITE_ studied the problem and showed that the map is smooth .", ["study", "show"])]
    ok = 0
    for s, g in T:
        r = [v["lemma"] for v in verbs(s)]; ok += r == g; print("ok " if r == g else "BAD", r, "|", s)
    print(ok, "of", len(T))
