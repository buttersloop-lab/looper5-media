import json, os, re, sys, urllib.request, urllib.parse, time
SRC = "https://looper5-media.netlify.app"
files = [l.strip() for l in open("files.txt", encoding="utf-8") if l.strip()]
# case variants referenced in Looper5 + PAOK Playbook (posts and pages)
variants = {}
pat = re.compile(r'looper5-media\.netlify\.app(/[^"\'\s<>)?#]+)')
def scan(base):
    for kind in ("posts", "pages"):
        start = 1
        while True:
            u = f"{base}/feeds/{kind}/default?alt=json&max-results=150&start-index={start}"
            try:
                d = json.load(urllib.request.urlopen(u, timeout=60))
            except Exception as e:
                print("feed error", u, e); break
            ents = d.get("feed", {}).get("entry", [])
            for e in ents:
                for p in pat.findall(json.dumps(e, ensure_ascii=False)):
                    p = urllib.parse.unquote(p)
                    variants.setdefault(p.lower(), set()).add(p)
            if len(ents) < 150: break
            start += 150
scan("https://www.looper5.org")
scan("https://www.paokplaybook.gr")
print("referenced paths:", sum(len(v) for v in variants.values()))
missing_ref = [p for p in variants if p not in set(f.lower() for f in files)]
print("referenced but not on netlify:", len(missing_ref), missing_ref[:20])
ok = fail = 0
for f in files:
    targets = {f} | variants.get(f.lower(), set())
    data = None
    for attempt in range(3):
        try:
            data = urllib.request.urlopen(SRC + urllib.parse.quote(f), timeout=60).read(); break
        except Exception as e:
            time.sleep(2)
    if data is None:
        fail += 1; print("FAIL", f); continue
    for t in targets:
        out = "." + t
        os.makedirs(os.path.dirname(out), exist_ok=True)
        open(out, "wb").write(data)
    ok += 1
print("ok", ok, "fail", fail)
