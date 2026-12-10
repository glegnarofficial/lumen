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

def raw0(url):
    import urllib.request as ur
    try:
        with ur.urlopen(ur.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=15) as r:
            return f"{r.status} {r.read(400)!r}"
    except Exception as e:  # noqa: BLE001
        return f"{e}"


check("Steam-Bewertung (live)", lambda: deals.steam_reviews("620"))
check("Steam-Bewertung Info (live)", lambda: deals.steam_info("1091500")["rating"])
check("CheapShark Hollow Knight (live)", lambda: [(o["shop"], o["price"]) for o in deals.cheapshark_offers("Hollow Knight", "EUR")[:4]])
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


def _src_toggle():
    st = {"country": "DE", "sources_off": ["steam", "itch"]}
    d = deals.Deals(lambda: st)
    names = {x["name"] for x in d.search({"query": "hades"})["sources"]}
    assert "Steam" not in names and "itch.io" not in names and "GOG" in names, names
    st["sources_off"] = ["epic", "gamerpower"]
    free = d.free()
    assert not free["sources"], free["sources"]
    g = d.search({"query": "portal 2"})["results"][0]
    det = d.game(g["key"])
    assert all(o.get("source") != "epic" for o in det["offers"])
    return sorted(names), len(free["results"])


check("Quellen an/aus (live)", _src_toggle)


def _hltb_live():
    import gameinfo
    cands = gameinfo._hltb_discover()
    res = gameinfo.howlongtobeat("Portal 2")
    return {"kandidaten": cands[:6], "genutzt": dict(gameinfo._hltb_api), "portal2": res,
            "bg3": gameinfo.howlongtobeat("Baldur's Gate 3")}


def _ach_live():
    import gameinfo
    import owned
    acc = owned.resolve_steam_id("https://steamcommunity.com/id/glegnartv/")
    out = {"global620": len(gameinfo.global_percentages("620"))}
    for appid in ("620", "1091500", "271590"):
        r = gameinfo.steam_achievements(appid, [acc["id64"]])
        out[appid] = {k: r.get(k) for k in ("ok", "source", "achieved", "total", "error", "hint")}
    return out


check("HowLongToBeat (live)", _hltb_live)
check("Steam-Erfolge (live)", _ach_live)


def _owned_live():
    import owned
    acc = owned.resolve_steam_id("https://steamcommunity.com/id/glegnartv/")
    out = {"konto": {k: acc[k] for k in ("id64", "name", "public")}}
    try:
        games = owned.steam_owned_public(acc["id64"])
        out["spiele"] = len(games)
        out["beispiele"] = [g["name"] for g in games[:5]]
    except owned.OwnedError as exc:
        out["spieleliste"] = str(exc)[:120]
    return out


check("Steam-Besitz (live, öffentliches Profil)", _owned_live)


def _plugins_live():
    import shutil
    import subprocess
    import tempfile
    from pathlib import Path
    import plugins
    root = Path(tempfile.mkdtemp())
    state, events = {}, []
    game_dir = root / "Games" / "TestSpiel"
    game_dir.mkdir(parents=True)
    exe = game_dir / "testspiel.exe"
    shutil.copy(r"C:\Windows\System32\ping.exe", exe)
    games = [{"id": "test:1", "name": "Testspiel", "install_dir": str(game_dir)}]
    m = plugins.PluginManager(root / "plugins", state, lambda: None, lambda: games,
                              lambda e, p: events.append(e), lambda t, b: None, lambda *a: None, lambda u: None)
    cat = [c["id"] for c in m.catalog()]
    m.install("fancontrol")
    ui = m.ui("fancontrol")
    assert ui["ok"], ui
    procs = len(plugins.process_paths())
    proc = subprocess.Popen([str(exe), "-n", "8", "127.0.0.1"], stdout=subprocess.DEVNULL)
    time.sleep(1.5)
    started = list(m.watcher.scan())
    proc.kill(); proc.wait()
    time.sleep(0.5)
    after = list(m.watcher.scan())
    assert started == ["test:1"] and after == [], (started, after)
    gpu = m.loaded["fancontrol"].gpu()
    m.uninstall("fancontrol")
    return {"katalog": cat, "prozesse": procs, "erkannt": started, "events": sorted(set(events)),
            "bausteine": len(ui["blocks"]), "gpu": gpu}


check("Plugins + Spiel-Erkennung", _plugins_live)


def _temps_plugin():
    import json as _json
    import tempfile
    from pathlib import Path
    import plugins
    root = Path(tempfile.mkdtemp())
    m = plugins.PluginManager(root / "plugins", {}, lambda: None, lambda: [], lambda e, p: None, lambda t, b: None,
                              lambda *a: None, lambda u: None)
    m.install("temps")
    for _ in range(40):  # erste Messung abwarten (PowerShell startet auf frischen Rechnern langsam)
        if (root / "sensors.json").is_file():
            break
        time.sleep(0.5)
    ui = m.ui("temps")
    assert ui["ok"], ui
    inst = m.loaded["temps"]
    shared = _json.loads((root / "sensors.json").read_text("utf-8"))
    m.install("fancontrol")
    fan = m.ui("fancontrol")
    assert fan["ok"], fan
    out = {"quellen": inst.reader.sources, "fehler": inst.reader.errors, "sensoren": len(inst.current),
           "bereiche": {k: v["value"] for k, v in shared["summary"].items()},
           "bausteine": [b["type"] for b in ui["blocks"]], "fan_bausteine": [b.get("title") or b["type"] for b in fan["blocks"]][:8]}
    m.stop_all()
    return out


check("Plugin Temperaturen", _temps_plugin)


def _rgb_plugin():
    import tempfile
    from pathlib import Path
    import plugins
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import fake_openrgb
    fake_openrgb.serve(6742)
    root = Path(tempfile.mkdtemp())
    games = [{"id": "steam:271590", "name": "Grand Theft Auto V", "install_dir": ""}]
    m = plugins.PluginManager(root / "plugins", {}, lambda: None, lambda: games, lambda e, p: None,
                              lambda t, b: None, lambda *a: None, lambda u: None)
    m.install("rgb")
    rgb = m.loaded["rgb"]
    for _ in range(30):
        if rgb.connected:
            break
        time.sleep(0.2)
    assert rgb.connected, rgb.error
    empty_before = len(rgb.empty_zones())
    m.action("rgb", "zone", {"key": "zone:0:1", "value": 24})
    empty_after = len(rgb.empty_zones())
    m.action("rgb", "preset", "rainbow")
    time.sleep(1.0)
    rgb.on_game_start(games[0])
    preset = rgb.game_preset
    time.sleep(0.3)
    sent = [x for x in fake_openrgb.LOG if x[1] == 1050]
    bad = [x for x in fake_openrgb.LOG if x[1] == "leds_bad"]
    devs = [(d.name, d.leds) for d in rgb.devices]
    ui = m.ui("rgb")
    m.uninstall("rgb")
    assert len(sent) > 10 and preset == "vicecity" and ui["ok"] and not bad, (len(sent), preset, len(bad))
    assert empty_before == 2 and empty_after == 1, (empty_before, empty_after)
    return {"geraete": devs, "led_updates": len(sent), "spiel_vorlage": preset, "leere_anschluesse": [empty_before, empty_after]}


check("RGB-Plugin (OpenRGB-Testserver)", _rgb_plugin)


def _shutdown_watch():
    import ctypes
    import winutil
    hit = []
    assert winutil.watch_shutdown(lambda: hit.append(time.time()))
    hwnd = None
    for _ in range(30):
        hwnd = ctypes.windll.user32.FindWindowW(winutil.SHUTDOWN_CLASS, None)
        if hwnd:
            break
        time.sleep(0.1)
    assert hwnd, "Fenster nicht gefunden"
    res = ctypes.windll.user32.SendMessageW(hwnd, 0x0011, 0, 0)  # WM_QUERYENDSESSION
    time.sleep(0.2)
    assert hit and res == 1, (hit, res)
    return {"fenster": bool(hwnd), "rueckmeldung": res, "ausgeloest": len(hit)}


check("Herunterfahren erkennen (RGB aus)", _shutdown_watch)

# ---- Diagnose: Rohdaten einzelner Endpunkte
import urllib.request  # noqa: E402


def raw(url, headers=None):
    req = urllib.request.Request(url, headers=headers or {"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return f"{r.status} {r.read(300)!r}"
    except urllib.error.HTTPError as e:
        return f"HTTP {e.code} {e.read(200)!r}"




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
