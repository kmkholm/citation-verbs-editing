# AESW -> citation sentences with a reporting verb, before and after the human editor.
import re, bz2, zipfile, json, html, difflib, collections, sys
from pathlib import Path
from extract import nlp, verbs
R = Path(__file__).resolve().parent.parent; D = R/"data"/"aesw_raw"
def load():
    yield "train", bz2.open(D/"train.xml.bz2","rt",encoding="utf-8").read()
    yield "dev", bz2.open(D/"dev.xml.bz2","rt",encoding="utf-8").read()
    z = zipfile.ZipFile(D/"test.xml.zip"); yield "test", z.read(z.namelist()[0]).decode("utf-8")
def clean(x): return re.sub(r"\s+"," ",html.unescape(re.sub(r"<[^>]+>","",x))).strip()
def main():
    rows=[]; n=collections.Counter()
    for sp,t in load():
        for m in re.finditer(r'<par [^>]*domain="([^"]*)"[^>]*>(.*?)</par>',t,re.S):
            for s in re.finditer(r'<sentence sid="([^"]+)">(.*?)</sentence>',m[2],re.S):
                n["sent"]+=1; x=s[2]
                if "_CITE_" not in x: continue
                n["cite"]+=1
                b=clean(re.sub(r"<ins>.*?</ins>","",x,flags=re.S)); a=clean(re.sub(r"<del>.*?</del>","",x,flags=re.S))
                rows.append(dict(id=f"{sp}-{s[1]}",domain=m[1],before=b,after=a))
    print(dict(n),flush=True)
    kw=dict(batch_size=400,n_process=6)
    B=nlp.pipe([r["before"] for r in rows],**kw)
    ch=[r for r in rows if r["before"]!=r["after"]]
    for r,d in zip(rows,B): r["vb"]=verbs(d)
    for r,d in zip(ch,nlp.pipe([r["after"] for r in ch],**kw)): r["va"]=verbs(d)
    keep=[r for r in rows if r["vb"]]
    with open(R/"data"/"cite_sentences.jsonl","w",encoding="utf-8") as f:
        for r in keep: r.setdefault("va",r["vb"]); f.write(json.dumps(r)+"\n")
    print("with reporting verb",len(keep),"edited by human",sum(r["before"]!=r["after"] for r in keep))
if __name__=="__main__": main()
