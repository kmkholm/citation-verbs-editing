# What became of each reporting verb: same, tense, swap, nominal (kept only as a noun) or gone.
# A verb is matched by the words it governs (complement and subject), by its position and by its lemma.
import difflib
from lexicon import LEX
STOP = {"be", "the", "a", "an", "of", "in", "to", "and", "that", "it", "have", "for", "by", "on", "with", "as", "this", "these", "citeref", ",", ".", "(", ")"}
NOUN = {"suggestion": "suggest", "demonstration": "demonstrate", "finding": "find", "evidence": "show", "assumption": "assume", "proof": "prove", "conclusion": "conclude",
        "observation": "observe", "claim": "claim", "argument": "argue", "proposal": "propose", "hypothesis": "hypothesize", "report": "report", "study": "study", "investigation": "investigate",
        "analysis": "analyze", "discussion": "discuss", "indication": "indicate", "confirmation": "confirm", "consideration": "consider", "belief": "believe", "statement": "state"}
EXTRA = "quantify extend highlight characterize characterise propose adopt derive outline provide elaborate offer".split()
FORMS = {"posits": "posit", "posited": "posit", "purports": "purport", "contends": "contend", "evidenced": "evidence"}
def form(x):                                                     # verb lemma of a token, also when the tagger took "posits" for a noun
    if x.text.lower() in FORMS: return FORMS[x.text.lower()]
    l = x.lemma_.lower(); return l if x.tag_.startswith("V") and (l in LEX or l in EXTRA) else None
def bag(ts): return {t.lemma_.lower() for t in ts if t.lemma_.lower() not in STOP and not t.is_punct}
def parts(t):
    subj = [x for c in t.children if c.dep_ in ("nsubj", "nsubjpass", "agent") for x in c.subtree]
    comp = [x for c in t.children if c.dep_ not in ("nsubj", "nsubjpass", "agent", "aux", "auxpass", "conj", "cc", "punct") and c.i > t.i for x in c.subtree]
    heads = {c.lemma_.lower() for c in t.children if c.dep_ in ("ccomp", "dobj", "nsubjpass")}
    return bag(subj), bag(comp), heads
def jac(a, b): return len(a & b) / len(a | b) if a and b else 0
def fate(db, da, vb):
    lb = [t.lemma_.lower() for t in db]; la = [t.lemma_.lower() for t in da]
    eq = {}
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, lb, la, autojunk=False).get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1): eq[i1 + k] = j1 + k
    cand = [t for t in da if (t.pos_ in ("VERB", "AUX") or t.tag_ in ("VBN", "VBD", "VBZ", "VBP", "VBG")) and t.dep_ not in ("aux", "auxpass") and not (t.dep_ == "amod" and t.i + 1 < len(da))]
    bv = {t.i for t in db if t.pos_ == "VERB"}
    taken = {eq[i] for i in bv if i in eq}                       # target verbs already matched to an unchanged source verb
    out = []
    def pos(i, eqs):                                             # expected target position from the unchanged neighbours
        L = [k for k in eqs if k < i]; Rr = [k for k in eqs if k > i]
        lo = eqs[max(L)] if L else 0; hi = eqs[min(Rr)] if Rr else len(la) - 1
        return min(lo, hi), max(lo, hi)
    for v in vb:
        i, lem = v["i"], v["lemma"]; t = db[i]
        if i in eq:
            out.append(("same" if da[eq[i]].tag_ == t.tag_ else "tense", lem, lem, eq[i])); continue
        s0, c0, h0 = parts(t); lo, hi = pos(i, eq); best = None
        for c in cand:
            if c.i in taken: continue
            cl = c.lemma_.lower(); s1, c1, h1 = parts(c)
            sc = 2.0 * jac(c0, c1) + jac(s0, s1) + .5 * bool(h0 & h1) + .6 * (cl in LEX) + 1.5 * (cl == lem) + .6 * (lo - 1 <= c.i <= hi + 1) + .4 * ("ccomp" in [x.dep_ for x in c.children]) * v["that"]
            sc -= 1.2 * (cl == "be") + 1.0 * abs(c.i / max(len(la), 1) - i / len(lb))
            if best is None or sc > best[0]: best = (sc, c)
        near = best and best[1].lemma_.lower() in LEX and lo - 1 <= best[1].i <= hi + 1
        if best and best[0] >= (0.9 if near else 1.25):
            c = best[1]; taken.add(c.i); cl = c.lemma_.lower()
            out.append((("tense" if c.tag_ != t.tag_ else "same") if cl == lem else "swap", lem, cl, c.i))
        else:
            free = [x for x in da if x.i not in eq.values() and x.i not in taken]
            k = [x for x in free if x.lemma_.lower() == lem and x.tag_.startswith("V")]                  # moved, e.g. to an adjective position
            w = [(x, form(x)) for x in free if lo - 2 <= x.i <= hi + 2 and x.dep_ not in ("aux", "auxpass") and form(x) and not (x.pos_ == "NOUN" and x.text.lower() not in FORMS)]
            if k: out.append(("tense", lem, lem, k[0].i)); taken.add(k[0].i); continue
            if w:
                x, y = min(w, key=lambda z: abs(z[0].i / len(la) - i / len(lb))); taken.add(x.i); out.append(("swap", lem, y, x.i)); continue
            n = [t2 for t2 in da if t2.pos_ == "NOUN" and NOUN.get(t2.lemma_.lower()) == lem and t2.lemma_.lower() not in lb]
            out.append(("nominal", lem, n[0].lemma_.lower(), n[0].i) if n else ("gone", lem, None, None))
    return out
