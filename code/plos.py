# Published social-science and language articles (PLOS ONE, CC BY, 2014-2019) through the publisher's search API.
import json, time, re, urllib.request, urllib.parse
from pathlib import Path
R = Path(__file__).resolve().parent.parent; out = R/"data"/"plos_articles.jsonl"
S = ["Linguistics", "Sociology", "Education", "Political science", "Economics", "Psychology", "Archaeology", "Anthropology"]
seen = {json.loads(l)["id"] for l in open(out, encoding="utf-8")} if out.exists() else set()
with open(out, "a", encoding="utf-8") as f:
    for s in S:
        q = urllib.parse.urlencode({"q": f'subject:"{s}" AND journal:"PLOS ONE" AND article_type:"Research Article" AND publication_date:[2014-01-01T00:00:00Z TO 2019-12-31T23:59:59Z]', "fq": "doc_type:full", "fl": "id,title,publication_date,subject,body", "rows": 100, "sort": "id asc", "wt": "json"})
        try: d = json.load(urllib.request.urlopen("https://api.plos.org/search?" + q, timeout=90))["response"]
        except Exception as e: print(s, "FAIL", e); time.sleep(7); continue
        n = 0
        for x in d["docs"]:
            if x["id"] in seen or not x.get("body"): continue
            seen.add(x["id"]); n += 1; x["field"] = s; f.write(json.dumps(x) + "\n")
        print(s, "found", d["numFound"], "kept", n, flush=True); time.sleep(6.5)
