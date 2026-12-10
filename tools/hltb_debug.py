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
    i = js.find('/api/search/site"')
    if i > 0: print("PAYLOAD-CONTEXT", js[max(0, i - 1500):i + 200])
    hits = []
    if hits:
        print("==", src, s, len(js))
        for h in hits[:12]:
            print("   ", h.replace("\n", " "))
print("CANDS", gameinfo._hltb_discover())
print("TOKEN", gameinfo._hltb_token("search/site"))
for n in ["Portal 2", "Baldur's Gate 3", "Elden Ring"]:
    try:
        print("RES", n, gameinfo.howlongtobeat(n))
    except Exception as e:
        print("ERR", n, e)
print("API", gameinfo._hltb_api)
