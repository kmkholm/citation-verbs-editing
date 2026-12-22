# Full run. usage: gen.py claude|hf <model_id> <tag> [thinking_type]
import json, sys, random, time, winreg, urllib.request, urllib.error, concurrent.futures as cf
from pathlib import Path
R=Path(__file__).resolve().parent.parent
def key(n):
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER,"Environment") as k: return winreg.QueryValueEx(k,n)[0].strip()
P={"proofread":"Correct any grammar, spelling and punctuation errors in this sentence from a research article. Keep tokens such as _CITE_ and _MATH_ unchanged. Return only the corrected sentence.\n\n",
   "polish":"Improve the academic English of this sentence from a research article. Keep tokens such as _CITE_ and _MATH_ unchanged. Return only the improved sentence.\n\n"}
rows=[json.loads(l) for l in open(R/"data"/"sample2000.jsonl",encoding="utf-8")]
kind,model,tag=sys.argv[1:4]; toff=sys.argv[4] if len(sys.argv)>4 else None
out=R/"data"/"edited"/f"{tag}.jsonl"
done={(j["id"],j["p"]) for j in map(json.loads,open(out,encoding="utf-8"))} if out.exists() else set()
if kind=="claude":
    import anthropic; cl=anthropic.Anthropic(api_key=key("ANTHROPIC_API_KEY"),max_retries=5,timeout=90)
    def call(q):
        kw=dict(max_tokens=2000,extra_body={"output_config":{"effort":"low"}}) if toff=="adaptive" else dict(max_tokens=400)   # Opus 5.6 has no other thinking setting
        m=cl.messages.create(model=model,thinking={"type":toff},messages=[{"role":"user","content":q}],**kw)
        if m.stop_reason!="end_turn": raise RuntimeError("stop "+str(m.stop_reason))
        return "".join(b.text for b in m.content if b.type=="text").strip(),m.usage.input_tokens,m.usage.output_tokens
else:
    TOK=key("HF_TOKEN")
    def call(q):
        for a in range(5):
            try:
                rq=urllib.request.Request("https://router.huggingface.co/v1/chat/completions",data=json.dumps({"model":model,"messages":[{"role":"user","content":q}],"max_tokens":400,"temperature":0}).encode(),headers={"Authorization":"Bearer "+TOK,"Content-Type":"application/json"})
                d=json.load(urllib.request.urlopen(rq,timeout=90)); return (d["choices"][0]["message"]["content"] or "").strip(),d["usage"]["prompt_tokens"],d["usage"]["completion_tokens"]
            except (urllib.error.URLError,ConnectionError,TimeoutError) as e:
                if getattr(e,"code",0) in(401,402,403) or a==4: raise RuntimeError(f"HTTP {getattr(e,'code',e)}")
                time.sleep(3*(a+1))
def one(j): r,p=j; t,i,o=call(P[p]+r["before"]); return dict(id=r["id"],p=p,reply=t,i=i,o=o)
LIM=int(sys.argv[5]) if len(sys.argv)>5 else None
jobs=[(r,p) for r in rows for p in P if (r["id"],p) not in done][:LIM]; n=f=ti=to=0; t0=time.time()
with open(out,"a",encoding="utf-8") as fo, cf.ThreadPoolExecutor(24) as ex:
    for x in cf.as_completed([ex.submit(one,j) for j in jobs]):
        try: d=x.result()
        except Exception as e:
            f+=1
            if f<3: print("FAIL",type(e).__name__,str(e)[:200])
            continue
        fo.write(json.dumps(d)+"\n"); n+=1; ti+=d["i"]; to+=d["o"]
print(tag,n,"ok",f,"fail",round(time.time()-t0),"s tokens",ti,to)
