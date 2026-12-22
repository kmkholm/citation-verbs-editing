# Statistics, with the verb classes of Hyland (1999, 2002).
import json, collections, itertools, math
import numpy as np, pandas as pd
from pathlib import Path
from scipy.stats import binomtest
from hyland import H
from lexicon import LEX
R = Path(__file__).resolve().parent.parent
rec = [json.loads(l) for l in open(R/"results"/"records.jsonl", encoding="utf-8")]
F = json.load(open(R/"results"/"verb_freq.json")); vf = F["verbs"]
M = ["opus56", "sonnet55", "haiku55", "gemma4", "qwen25", "llama33", "commanda"]
rng = np.random.default_rng(1); out = {}
def ci(rs, f):
    by = collections.defaultdict(lambda: [0, 0])
    for r in rs: by[r["id"]][0] += f(r); by[r["id"]][1] += 1
    a = np.array(list(by.values()), float); ix = rng.integers(0, len(a), (1000, len(a))); b = a[ix].sum(1); q = 100 * b[:, 0] / b[:, 1]
    return [round(float(x), 1) for x in (100 * a[:, 0].sum() / a[:, 1].sum(), *np.percentile(q, [2.5, 97.5]))]
sw = lambda r: r["k"] == "swap"; lost = lambda r: r["k"] in ("gone", "nominal")
for r in rec: r["c"] = H[r["x"]][1] if r["x"] in H else None; r["s"] = H[r["x"]][2] if r["x"] in H else None
print("unplaced source verbs", collections.Counter(r["x"] for r in rec if r["c"] is None and r["who"] == "gemma4" and r["p"] == "polish"))
def S(w, p, **k): return [r for r in rec if r["who"] == w and r["p"] == p and all(r[a] == b for a, b in k.items())]
W = [("human", "edit")] + [(m, p) for p in ("proofread", "polish") for m in M]
rep = lambda x: [r for r in x if r["c"] != "procedure"]
print("== overall / by corpus / without procedure verbs / that-clauses: swap%, lost%, tense%")
for w, p in W:
    a = S(w, p); d = dict(n=len(a), swap=ci(a, sw), lost=ci(a, lost), tense=round(100 * np.mean([r["k"] == "tense" for r in a]), 1))
    for s in ("aesw", "plos"):
        x = [r for r in a if r["src"] == s]
        if x: d[s] = [len(x), ci(x, sw), ci(x, lost)]
    x = rep(a); d["rep"] = [len(x), ci(x, sw)]; t = [r for r in x if r["that"]]; d["that"] = [len(t), ci(t, sw)]
    out[f"{w} {p}"] = d; print(w, p, d)
print("== commitment in that-clauses (reporting verbs)")
def direction(t, sch, src):
    c = collections.Counter()
    for r in t:
        if not sw(r): c["kept" if not lost(r) else "lost"] += 1; continue
        c["other" if sch(r["y"]) is None else "up" if sch(r["y"]) > src(r) else "down" if sch(r["y"]) < src(r) else "level"] += 1
    n = c["up"] + c["down"]; return dict(c), (float(binomtest(c["up"], n).pvalue) if n else 1.0)
hs = lambda y: H[y][2] if y in H else None; ls = lambda y: LEX[y][1] if y in LEX else None; li = lambda y: H[y][2] if y in H and H[y][3] else None
for m in M:
    t = [r for r in rep(S(m, "polish")) if r["that"] and r["s"]]
    c, pv = direction(t, hs, lambda r: r["s"]); ch = ci(t, lambda r: sw(r) and hs(r["y"]) not in (None, r["s"]))
    tl = [r for r in t if H[r["x"]][3]]; c2, p2 = direction(tl, li, lambda r: r["s"])
    c3, p3 = direction([r for r in t if r["x"] in LEX], ls, lambda r: LEX[r["x"]][1])
    mat = collections.Counter((r["s"], hs(r["y"])) for r in t if r["k"] in ("same", "tense", "swap"))
    out[f"commit {m}"] = dict(n=len(t), c=c, p=pv, changed=ch, listed=[len(tl), c2, p2], four=[c3, p3], mat={f"{a}{b}": v for (a, b), v in mat.items()})
    print(m, len(t), c, "p=%.2g" % pv, "changed", ch, "| listed only", len(tl), c2, "p=%.2g" % p2, "| 4-level", c3, "p=%.2g" % p3); print("    ", dict(mat))
cc = collections.Counter()
for m in M:
    for r in rep(S(m, "polish")):
        if r["that"] and sw(r) and r["s"] and hs(r["y"]) not in (None, r["s"]): cc[(r["x"], r["y"])] += 1
print("changes of commitment", cc.most_common(24)); print("unclassified in that", collections.Counter(r["y"] for m in M for r in rep(S(m, "polish")) if r["that"] and sw(r) and r["y"] not in H).most_common(15))
print("== frequency of the replacement (per million verbs)")
pol = [r for m in M for r in S(m, "polish")]; fr = lambda v: vf.get(v, 0) + .5
for m in M + ["all"]:
    x = [r for r in pol if sw(r) and r["who"] in (m, *(M if m == "all" else []))]
    q = np.array([math.log2(fr(r["y"]) / fr(r["x"])) for r in x]); L = np.array([len(r["y"]) - len(r["x"]) for r in x])
    out[f"freq {m}"] = dict(n=len(x), rarer=round(100 * float((q < 0).mean()), 1), med=round(float(np.median(q)), 2), longer=round(100 * float((L > 0).mean()), 1), dlen=round(float(L.mean()), 2)); print(m, out[f"freq {m}"])
tot = sum(vf.values()); print({v: round(1e6 * vf.get(v, 0) / tot) for v in "show demonstrate use employ utilize study investigate suggest propose indicate find reveal know establish claim assert prove argue contend posit consider examine".split()}, "tokens", F["tokens"], "verbs", tot)
BY = collections.defaultdict(list)                               # baseline: another verb of the same class, drawn in proportion to its frequency
for v, h in H.items(): BY[h[1]].append(v)
e = []
for r in pol:
    if sw(r):
        o = [v for v in BY[r["c"]] if v != r["x"]]; p = np.array([fr(v) for v in o]); e.append(float(p[np.array([fr(v) < fr(r["x"]) for v in o])].sum() / p.sum()))
same = [r for r in pol if sw(r) and r["y"] in H and H[r["y"]][1] == r["c"]]
out["freq base"] = [round(100 * float(np.mean(e)), 1), round(100 * len(same) / len(e), 1), round(100 * float(np.mean([fr(r["y"]) < fr(r["x"]) for r in same])), 1)]; print("expected rarer %, swaps within the class %, rarer % among them", out["freq base"])
print("== by class"); 
for c in sorted({r["c"] for r in pol if r["c"]}):
    x = [r for r in pol if r["c"] == c]; out[f"class {c}"] = [round(len(x) / len(M)), ci(x, sw), ci(x, lost)]; print(c, out[f"class {c}"])
print("== verbs"); V = {}
for v, n in collections.Counter(r["x"] for r in pol).most_common(40):
    x = [r for r in pol if r["x"] == v]; t = collections.Counter(r["y"] for r in x if sw(r)); per = {m: round(100 * np.mean([sw(r) for r in x if r["who"] == m]), 1) for m in M}
    V[v] = dict(n=round(n / len(M)), swap=round(100 * np.mean([sw(r) for r in x]), 1), per=per, to=[(a, round(100 * b / max(1, sum(t.values())), 1)) for a, b in t.most_common(4)])
out["verbs"] = V
print("== show: by frame")
sh = [r for r in pol if r["x"] == "show"]
for k in ("that", "integral", "src"): print(k, {str(v): (len([1 for r in sh if r[k] == v]) // len(M), round(100 * np.mean([sw(r) for r in sh if r[k] == v]), 1), round(100 * np.mean([r["y"] == "demonstrate" for r in sh if r[k] == v]), 1)) for v in {r[k] for r in sh}})
for m in M: x = [r for r in sh if r["who"] == m]; print(m, len(x), "swapped", sum(map(sw, x)), "to demonstrate", sum(r["y"] == "demonstrate" for r in x))
print("== closed-vocabulary variety (reporting-verb list on both sides)")
def ent(c): p = np.array(list(c.values()), float); p /= p.sum(); return float(-(p * np.log2(p)).sum())
for w, p in W:
    x = [r for r in S(w, p) if r["y"]]; b = collections.Counter(r["x"] for r in x); a = collections.Counter(r["y"] for r in x); al = collections.Counter({k: v for k, v in a.items() if k in H})
    out[f"var {w} {p}"] = [round(ent(b), 2), round(ent(a), 2), round(ent(al), 2), len(b), len(a), b["show"], a["show"], b["demonstrate"], a["demonstrate"]]; print(w, p, out[f"var {w} {p}"])
print("== all six models agree"); K = collections.defaultdict(dict)
for r in pol: K[(r["id"], r["vi"])][r["who"]] = r
ns = collections.Counter(sum(map(sw, d.values())) for d in K.values()); one = sum(len({r["y"] for r in d.values()}) == 1 for d in K.values() if sum(map(sw, d.values())) == len(M))
out["agree"] = [dict(ns), one, len(K)]; print(sorted(ns.items()), "same replacement in all", one, "of", ns[len(M)], "verbs", len(K))
kp = []
for a, b in itertools.combinations(M, 2):
    c = [(d[a], d[b]) for d in K.values() if a in d and b in d]; pa, pb = np.mean([sw(x) for x, _ in c]), np.mean([sw(y) for _, y in c]); po = np.mean([sw(x) == sw(y) for x, y in c]); pe = pa * pb + (1 - pa) * (1 - pb)
    bo = [x["y"] == y["y"] for x, y in c if sw(x) and sw(y)]; kp.append([a, b, round(float((po - pe) / (1 - pe)), 2), round(100 * float(np.mean(bo))), len(bo)])
out["kappa"] = kp; print(kp)
print("== human editors, all edited AESW sentences")
hc = collections.Counter(); hs2 = collections.Counter(); pairs = collections.Counter(); up = collections.Counter(); ids = 0
for l in open(R/"results"/"human_full.jsonl", encoding="utf-8"):
    r = json.loads(l); ids += 1
    for v, f in zip(r["vb"], r["fate"]):
        if not (v["integral"] or v["lemma"] not in ("note", "mention", "say", "hold")): continue   # as in score.py
        k = "reporting" if v["lemma"] in H and H[v["lemma"]][1] != "procedure" else "procedure"; hc[(k, f[0])] += 1
        if k == "reporting" and v["that"]: hc[("that", f[0])] += 1
        if v["lemma"] == "show": hs2[(f[0], f[2] if f[0] == "swap" else "")] += 1
        if f[0] == "swap": pairs[(f[1], f[2])] += 1
out["human_all"] = {" ".join(k): v for k, v in hc.items()}; print(ids, dict(hc)); print("show", hs2); print(pairs.most_common(25))
print("== regression (GEE, logit, sentences as clusters)")
import statsmodels.api as sm, statsmodels.formula.api as smf
D = pd.DataFrame([dict(y=int(sw(r)), who=r["who"], src=r["src"], that=int(r["that"]), integral=int(r["integral"]), cls=r["c"].split(",")[0] if r["c"] else None, lf=math.log2(1e6 * fr(r["x"]) / tot), id=r["id"]) for r in pol if r["c"]])
D["g"] = D.id.astype("category").cat.codes; D = D.sort_values("g")
g = smf.gee("y ~ C(who, Treatment('sonnet55')) + C(src) + that + integral + C(cls, Treatment('discourse')) + lf", "g", D, cov_struct=sm.cov_struct.Exchangeable(), family=sm.families.Binomial()).fit()
T = pd.DataFrame(dict(OR=np.exp(g.params), lo=np.exp(g.conf_int()[0]), hi=np.exp(g.conf_int()[1]), p=g.pvalues)); print(T.round(4).to_string()); out["gee"] = {k: [round(float(z), 4) for z in v] for k, v in zip(T.index, T.values)}; out["gee_n"] = [len(D), int(D.g.nunique())]
json.dump(out, open(R/"results"/"numbers.json", "w"), indent=1)
