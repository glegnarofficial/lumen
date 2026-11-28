"""Selbsttest auf einem echten Windows-PC (läuft in GitHub Actions).

Ergebnisse erscheinen als Hinweise (Annotations) am Commit auf GitHub.
"""
import json
import os
import sys
import time
import traceback

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
results = []


def note(title, msg, level="notice"):
    msg = str(msg).replace("\n", " | ")[:700]
    print(f"{level.upper()}: {title}: {msg}", flush=True)
    results.append((level, title, msg))


def check(title, fn):
    t = time.time()
    try:
        out = fn()
        note(title, f"OK ({time.time() - t:.1f}s): {out}")
    except Exception as exc:  # noqa: BLE001
        note(title, f"FEHLER: {type(exc).__name__}: {exc} {traceback.format_exc()[-300:]}", "error")


os.environ.setdefault("APPDATA", os.path.join(ROOT, "_selftest_appdata"))

import artwork  # noqa: E402
import deals  # noqa: E402
import perf  # noqa: E402
import scanners  # noqa: E402
import updater  # noqa: E402
import winutil  # noqa: E402

check("Scanner", lambda: f"{len(scanners.scan_all())} Spiele, Steam-Pfad: {scanners._steam_root()}")
check("Hardware", lambda: (lambda h: f"CPU={h['cpu']} ({perf.cpu_score(h['cpu'] or '')}) GPU={h['gpu']} ({perf.gpu_score(h['gpu'] or '')}) RAM={h['ram_gb']} VRAM={h['vram_gb']}")(perf.detect_hardware()))
check("Autostart", lambda: (winutil.set_autostart(True), winutil.autostart_enabled(), winutil.set_autostart(False), winutil.autostart_enabled())[1:4:2])
check("Updater GitHub", lambda: updater.check_github("glegnarofficial/lumen")["version"])

f = deals.Deals.normalize_filters
check("Steam-Suche (live)", lambda: [(g["title"], g["offers"][0]["price"] if g["offers"] else None, (g.get("rating") or {}).get("pct"), sorted(g["tags"])[:3]) for g in deals.steam_search("portal", f({"query": "portal"}), "DE", "EUR")[:3]])
check("Steam-Angebote (live)", lambda: len(deals.steam_search("", f({}), "DE", "EUR")))
check("Steam-Details (live)", lambda: (lambda d: (d["offer"], bool(d["requirements"]["minimum"]), d["rating"]))(deals.steam_details("620", "DE", "EUR")))
check("Steam-Info/Perf (live)", lambda: (lambda i: (perf.parse_requirements(i["minimum"]), len(i["screenshots"])))(deals.steam_info("1091500")))
check("GOG-Katalog (live)", lambda: [(g["title"], g["offers"][0]["price"] if g["offers"] else None, (g.get("rating") or {}).get("pct")) for g in deals.gog_search("witcher", f({"query": "witcher"}), "DE", "EUR")[:3]])
check("Epic gratis (live)", lambda: [(g["title"], g["free"]["status"]) for g in deals.epic_free("DE", "de", "EUR")])
check("GamerPower (live)", lambda: [g["title"] for g in deals.gamerpower_free("EUR")[:4]])
check("FreeToGame (live)", lambda: [g["title"] for g in deals.freetogame_search("", f({}), "EUR")[:4]])
check("itch.io (live)", lambda: [(g["title"], g["offers"][0]["price"]) for g in deals.itch_search("platformer", f({"query": "platformer"}), "EUR")[:4]])
check("GitHub Open Source (live)", lambda: [g["title"] for g in deals.github_search("", f({"scope": "opensource"}), "EUR")[:4]])
check("CheapShark (live)", lambda: [(o["shop"], o["price"]) for o in deals.cheapshark_offers("Portal 2", "EUR")[:3]])
check("Steam-News (live)", lambda: [n["title"] for n in deals.steam_news("620", 2)])
check("Store-Bilder (live)", lambda: artwork.steam_store_assets(["1091500"]))
check("Steam-Name-Suche (live)", lambda: artwork.find_steam_appid("Hollow Knight"))
check("Wunschliste Steam (live)", lambda: len(deals.steam_items(["620", "1091500"])))
check("Gesamtsuche (live)", lambda: (lambda r: [(s["name"], s["ok"], s.get("count"), s.get("error")) for s in r["sources"]])(deals.Deals(lambda: {"country": "DE"}).search({"query": "hades"})))

# ---- Diagnose: Rohdaten einzelner Endpunkte
import urllib.request  # noqa: E402


def raw(url, headers=None):
    req = urllib.request.Request(url, headers=headers or {"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return f"{r.status} {r.read(300)!r}"
    except urllib.error.HTTPError as e:
        return f"HTTP {e.code} {e.read(200)!r}"


check("Diag CheapShark A", lambda: raw("https://www.cheapshark.com/api/1.0/games?title=portal&limit=5"))
check("Diag CheapShark B", lambda: raw("https://www.cheapshark.com/api/1.0/games?title=Portal%202&limit=10"))
check("Diag CheapShark C", lambda: raw("https://www.cheapshark.com/api/1.0/games?title=Portal+2&limit=10", deals._HEADERS))
check("Diag Steam Reviews", lambda: raw("https://store.steampowered.com/appreviews/620?json=1&language=all&purchase_type=all&num_per_page=0&filter=summary"))
check("Diag Steam Reviews 2", lambda: raw("https://store.steampowered.com/appreviews/620?json=1&language=all&purchase_type=all&num_per_page=1&cursor=*&filter=all"))


def autostart_diag():
    import winreg
    ok = winutil.set_autostart(True)
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, winutil.RUN_KEY) as k:
        val = winreg.QueryValueEx(k, winutil.RUN_NAME)[0]
    on = winutil.autostart_enabled()
    winutil.set_autostart(False)
    return ok, on, val, winutil.autostart_enabled()


check("Diag Autostart", autostart_diag)

errors = [r for r in results if r[0] == "error"]
# GitHub zeigt pro Schritt nur 10 Hinweise -> alles in einem Bericht zusammenfassen
report = " ##### ".join(f"[{'FEHLER' if lvl == 'error' else 'OK'}] {t}: {m}" for lvl, t, m in results)
print(f"::notice title=Selbsttest-Bericht ({len(results) - len(errors)}/{len(results)} OK)::{report[:60000]}", flush=True)
for lvl, t, m in errors[:8]:
    print(f"::error title={t}::{m}", flush=True)
print(json.dumps({"errors": len(errors), "total": len(results)}))
