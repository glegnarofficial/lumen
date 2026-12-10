import json, re, sys, os, time, urllib.request, urllib.error
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import gameinfo
H = gameinfo.HLTB
def get(url, data=None, headers=None):
    h = {"User-Agent": gameinfo.UA, "Referer": H + "/", "Origin": H, "Accept": "*/*"}
    if data is not None: h["Content-Type"] = "application/json"
    h.update(headers or {})
    req = urllib.request.Request(url, data=data, headers=h, method="POST" if data is not None else "GET")
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")[:300]
    except Exception as e:
        return -1, str(e)
st, page = get(H + "/")
print("HOME", st, len(page))
scripts = re.findall(r'src="([^"]+\.js)"', page)
print("SCRIPTS", scripts)
for src in scripts:
    url = src if src.startswith("http") else H + src
    s, js = get(url)
    hits = sorted(set(re.findall(r'.{0,160}/api/[a-zA-Z0-9_]+.{0,260}', js)))
    if hits:
        print("==", src, s, len(js))
        for h in hits[:12]:
            print("   ", h.replace("\n", " "))
print("CANDS", gameinfo._hltb_discover())
for ep in ["search", "seek", "finder", "find", "lookup", "s", "locate", "ouija", "bleed"]:
    s, t = get(f"{H}/api/{ep}/init?t={int(time.time()*1000)}")
    print("INIT", ep, s, t[:200])
