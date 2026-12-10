"""Zusatzinfos für die Spielseite: Steam-Erfolge und „Wie lange dauert das Spiel“ (HowLongToBeat).

Erfolge (nur Steam-Spiele):
  1. Öffentliches Steam-Profil (vollständige Liste mit Freischalt-Datum, ohne Schlüssel)
  2. Ohne öffentliches Profil: Cache des Steam-Clients auf diesem PC
     (userdata/<konto>/config/librarycache/<appid>.json – Anzahl + ein paar Beispiele)
  Seltenheit (% aller Spieler) kommt aus Steams öffentlicher Statistik.

HowLongToBeat hat keine offizielle Schnittstelle. Lumen liest die Such-Adresse aus der
Webseite selbst aus, damit es auch nach Änderungen auf der Seite weiter funktioniert.
Schlägt alles fehl, zeigt die Spielseite den Bereich einfach nicht an.
"""
from __future__ import annotations

import difflib
import html
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import net
import scanners

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
STEAM_ID_BASE = 76561197960265728
ACH_IMG = "https://cdn.fastly.steamstatic.com/steamcommunity/public/images/apps/{appid}/{img}"


class InfoError(Exception):
    pass


def _get(url: str, headers=None, timeout=15, data=None) -> str:
    h = {"User-Agent": UA, "Accept-Language": "de-DE,de;q=0.9,en;q=0.8"}
    h.update(headers or {})
    req = urllib.request.Request(url, data=data, headers=h, method="POST" if data is not None else "GET")
    try:
        with net.urlopen(req, timeout=timeout) as resp:
            return resp.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as exc:
        raise InfoError(f"HTTP {exc.code}") from exc
    except Exception as exc:  # noqa: BLE001
        raise InfoError(net.describe(exc)) from exc


# =========================================================================== Steam-Erfolge
def _ach(name, desc, icon, unlocked, when=0, pct=None, api=""):
    return {"name": name or api, "desc": desc or "", "icon": icon or "", "unlocked": bool(unlocked),
            "time": int(when or 0), "pct": pct, "api": api}


def parse_achievements_xml(text: str) -> list[dict]:
    """Steam-Community-XML (…/stats/<appid>/achievements/?xml=1) → Liste aller Erfolge."""
    if "<achievements>" not in text:
        if "<error>" in text or "private" in text.lower():
            raise InfoError("Profil oder Spieldetails sind nicht öffentlich")
        raise InfoError("Keine Erfolge gefunden")

    def tag(block, name):
        m = re.search(rf"<{name}>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</{name}>", block, re.S)
        return html.unescape(m.group(1).strip()) if m else ""

    out = []
    for attrs, block in re.findall(r"<achievement([^>]*)>(.*?)</achievement>", text, re.S):
        closed = re.search(r'closed="(\d)"', attrs)
        unlocked = (closed and closed.group(1) == "1") or tag(block, "unlockTimestamp") not in ("", "0")
        out.append(_ach(tag(block, "name"), tag(block, "description"),
                        tag(block, "iconClosed") if unlocked else tag(block, "iconOpen") or tag(block, "iconClosed"),
                        unlocked, int(tag(block, "unlockTimestamp") or 0), api=tag(block, "apiname")))
    if not out:
        raise InfoError("Keine Erfolge gefunden")
    return out


def steam_achievements_online(id64: str, appid: str) -> list[dict]:
    last = None
    for path in (f"stats/{appid}/achievements/?xml=1&l=german", f"stats/{appid}/?xml=1&tab=achievements&l=german"):
        try:
            return parse_achievements_xml(_get(f"https://steamcommunity.com/profiles/{id64}/{path}"))
        except InfoError as exc:
            last = exc
    raise last or InfoError("Keine Erfolge gefunden")


def global_percentages(appid: str) -> dict:
    """Anteil aller Spieler, die einen Erfolg haben (öffentlich, ohne Schlüssel)."""
    text = _get("https://api.steampowered.com/ISteamUserStats/GetGlobalAchievementPercentagesForApp/v2/?gameid=" + str(appid))
    data = json.loads(text)
    items = (data.get("achievementpercentages") or {}).get("achievements") or []
    return {a["name"]: round(float(a.get("percent") or 0), 1) for a in items if a.get("name")}


def _librarycache_entries(raw) -> dict:
    """Die Datei ist eine Liste aus [name, {version, data}] – data ist manchmal ein JSON-Text."""
    out = {}
    pairs = raw.items() if isinstance(raw, dict) else raw if isinstance(raw, list) else []
    for pair in pairs:
        try:
            key, val = pair
        except (TypeError, ValueError):
            continue
        data = val.get("data") if isinstance(val, dict) and "data" in val else val
        if isinstance(data, str):
            try:
                data = json.loads(data)
            except ValueError:
                pass
        out[str(key)] = data
    return out


def parse_librarycache_achievements(raw, appid: str) -> dict | None:
    data = _librarycache_entries(raw).get("achievements")
    if not isinstance(data, dict) or not data.get("nTotal"):
        return None

    def conv(a, unlocked=None):
        img = a.get("strImage") or ""
        if img and not img.startswith("http"):
            img = ACH_IMG.format(appid=appid, img=img)
        pct = a.get("flAchieved")
        done = a.get("bAchieved") if unlocked is None else unlocked
        return _ach(a.get("strName"), a.get("strDescription"), img, done, a.get("rtUnlocked") or 0,
                    round(float(pct), 1) if isinstance(pct, (int, float)) else None, a.get("strID") or "")

    items = [conv(a) for a in data.get("vecHighlight") or []]
    items += [conv(a, False) for a in data.get("vecUnachieved") or []]
    return {"achieved": int(data.get("nAchieved") or 0), "total": int(data.get("nTotal") or 0), "items": items}


def steam_achievements_local(appid: str, account_ids=None) -> dict | None:
    root = scanners._steam_root()
    if not root:
        return None
    userdata = Path(root) / "userdata"
    files = []
    for acc in account_ids or []:
        files.append(userdata / str(acc) / "config" / "librarycache" / f"{appid}.json")
    files += [p for p in userdata.glob(f"*/config/librarycache/{appid}.json") if p not in files]
    best = None
    for f in files:
        try:
            res = parse_librarycache_achievements(json.loads(f.read_text("utf-8", "ignore")), appid)
        except (OSError, ValueError):
            continue
        if res and (not best or res["achieved"] > best["achieved"]):
            best = res
    return best


def summarize(items: list[dict], achieved=None, total=None, source="") -> dict:
    """Für die Spielseite: Zähler, zuletzt freigeschaltet, seltenste und die nächsten offenen Erfolge."""
    unlocked = [a for a in items if a["unlocked"]]
    locked = [a for a in items if not a["unlocked"]]
    achieved = len(unlocked) if achieved is None else achieved
    total = len(items) if total is None else total
    recent = sorted(unlocked, key=lambda a: (a["time"], a["pct"] if a["pct"] is not None else 101), reverse=True)
    rarest = min((a for a in unlocked if a["pct"] is not None), key=lambda a: a["pct"], default=None)
    nxt = sorted(locked, key=lambda a: -(a["pct"] if a["pct"] is not None else -1))
    return {"ok": True, "source": source, "achieved": achieved, "total": total,
            "pct": round(achieved * 100 / total) if total else 0,
            "recent": recent[:6], "next": nxt[:4], "rarest": rarest,
            "all": len(items) == total}


def account_ids(id64s) -> list[str]:
    out = []
    for i in id64s or []:
        try:
            n = int(i) - STEAM_ID_BASE
        except (TypeError, ValueError):
            continue
        if n > 0:
            out.append(str(n))
    return out


def steam_achievements(appid: str, id64s=()) -> dict:
    appid = str(appid)
    pcts = {}
    try:
        pcts = global_percentages(appid)
    except (InfoError, ValueError):
        pass
    errors = []
    for id64 in id64s or []:
        try:
            items = steam_achievements_online(id64, appid)
        except InfoError as exc:
            errors.append(str(exc))
            continue
        for a in items:
            if a["pct"] is None and a["api"] in pcts:
                a["pct"] = pcts[a["api"]]
        return summarize(items, source="profil")
    local = steam_achievements_local(appid, account_ids(id64s))
    if local:
        for a in local["items"]:
            if a["pct"] is None and a["api"] in pcts:
                a["pct"] = pcts[a["api"]]
        return summarize(local["items"], local["achieved"], local["total"], "client")
    if pcts:
        return {"ok": True, "source": "global", "achieved": None, "total": len(pcts), "pct": 0,
                "recent": [], "next": [], "rarest": None, "all": False,
                "hint": "Mach in Steam unter Profil → Privatsphäre die Spieldetails öffentlich, dann zeigt Lumen deinen Fortschritt."}
    return {"ok": False, "error": errors[0] if errors else "Dieses Spiel hat keine Erfolge"}


# =========================================================================== HowLongToBeat
HLTB = "https://howlongtobeat.com"
_hltb_api: dict = {}  # gefundene Such-Adresse merken


def _norm(s: str) -> str:
    s = re.sub(r"[™®©:’'`\-–—_.,!?()]", " ", (s or "").lower()).replace("&", "and")
    return re.sub(r"\s+", " ", s).strip()


def hltb_candidates(js: str) -> list[str]:
    """Mögliche Such-Adressen aus den Webseiten-Skripten, z. B. ['search/site'] oder ['search/4b4c…']."""
    found = []
    # neu (2025/26): fetch(`/api/search/site/init?t=${Date.now()}`) + fetch("/api/search/site",{method:"POST",…})
    found += re.findall(r'/api/([a-zA-Z0-9_/]+?)/init\?t=', js)
    # alt: fetch("/api/search/".concat("4b4c").concat("dd5e"), {…method:"POST"…})
    for m in re.finditer(r'["\'`]/api/([a-zA-Z0-9_]+)/["\'`]((?:\s*\.concat\(\s*["\'][a-zA-Z0-9_]+["\']\s*\))+)', js):
        found.append(m.group(1) + "/" + "".join(re.findall(r'concat\(\s*["\']([a-zA-Z0-9_]+)["\']', m.group(2))))
    # allgemein: fetch("/api/seek/abcd1234", {…method:"POST"…})
    for m in re.finditer(r'fetch\(\s*["\'`]/api/([a-zA-Z0-9_/]+)["\'`]\s*,\s*\{(?:(?!fetch\()[\s\S]){0,400}?method\s*:\s*["\']POST', js):
        found.append(m.group(1))
    out = []
    for path in found:
        first = path.split("/")[0]
        if first in ("search", "seek", "find", "finder", "lookup", "s", "locate") and path not in out:
            out.append(path)
    return out


def _hltb_payload(name: str) -> bytes:
    body = {
        "searchType": "games", "searchTerms": name.split(), "searchPage": 1, "size": 20,
        "searchOptions": {
            "games": {"userId": 0, "platform": "", "sortCategory": "popular", "rangeCategory": "main",
                      "rangeTime": {"min": None, "max": None},
                      "gameplay": {"perspective": "", "flow": "", "genre": "", "difficulty": ""},
                      "rangeYear": {"min": "", "max": ""}, "year": {"min": "", "max": ""}, "modifier": ""},
            "users": {"sortCategory": "postcount"}, "lists": {"sortCategory": "follows"},
            "filter": "", "sort": 0, "randomizer": 0},
        "useCache": True,
    }
    return json.dumps(body).encode()


def _hltb_headers(extra=None):
    h = {"Content-Type": "application/json", "Accept": "*/*", "Origin": HLTB, "Referer": HLTB + "/"}
    h.update(extra or {})
    return h


def _hltb_discover() -> list[str]:
    page = _get(HLTB + "/", {"Referer": HLTB + "/"})
    scripts = [s for s in re.findall(r'src="([^"]+?\.js)"', page) if "/_next/" in s]
    cands = []
    for src in scripts[:40]:
        url = src if src.startswith("http") else HLTB + src
        try:
            js = _get(url, {"Referer": HLTB + "/"})
        except InfoError:
            continue
        for c in hltb_candidates(js):
            if c not in cands:
                cands.append(c)
        if cands:
            break
    for path in ("search/site", "search", "seek", "finder"):
        if path not in cands:
            cands.append(path)
    return cands


def _hltb_token(path: str) -> dict:
    """Die Seite will vorher einen kurzlebigen Schlüssel: GET /api/<pfad>/init → {token}."""
    try:
        data = json.loads(_get(f"{HLTB}/api/{path}/init?t={int(time.time() * 1000)}", _hltb_headers(), timeout=10))
    except (InfoError, ValueError):
        return {}
    tok = data.get("token") if isinstance(data, dict) else None
    return {"x-auth-token": str(tok)} if tok else {}


def _hltb_try(path: str, name: str, token: dict | None = None):
    token = _hltb_token(path) if token is None else token
    try:
        data = json.loads(_get(f"{HLTB}/api/{path}", _hltb_headers(token), data=_hltb_payload(name), timeout=12))
    except (InfoError, ValueError):
        return None, token
    if isinstance(data, dict) and isinstance(data.get("data"), list):
        return data["data"], token
    return None, token


def hltb_search(name: str) -> list[dict]:
    if _hltb_api.get("path"):
        rows, tok = _hltb_try(_hltb_api["path"], name, _hltb_api.get("token"))
        if rows is None and _hltb_api.get("token"):  # Schlüssel abgelaufen → neu holen
            rows, tok = _hltb_try(_hltb_api["path"], name)
        if rows is not None:
            _hltb_api["token"] = tok
            return rows
    for path in _hltb_discover():
        rows, tok = _hltb_try(path, name)
        if rows is not None:
            _hltb_api.update({"path": path, "token": tok})
            return rows
    raise InfoError("HowLongToBeat hat nicht geantwortet")


def hltb_pick(name: str, rows: list[dict]) -> dict | None:
    want = _norm(name)
    best, score = None, 0.0
    for r in rows:
        names = [r.get("game_name") or "", r.get("game_alias") or ""]
        s = max(difflib.SequenceMatcher(None, want, _norm(n)).ratio() for n in names if n is not None)
        if any(_norm(n) == want for n in names if n):
            s = 1.0 + (r.get("comp_all_count") or 0) / 1e7
        if s > score:
            best, score = r, s
    return best if score >= 0.72 else None


def hltb_public(row: dict) -> dict:
    hours = lambda sec: round((sec or 0) / 3600, 1) or None  # noqa: E731
    img = row.get("game_image") or ""
    return {"ok": True, "name": row.get("game_name"), "id": row.get("game_id"),
            "main": hours(row.get("comp_main")), "plus": hours(row.get("comp_plus")),
            "complete": hours(row.get("comp_100")), "all": hours(row.get("comp_all")),
            "url": f"{HLTB}/game/{row.get('game_id')}" if row.get("game_id") else HLTB,
            "image": f"{HLTB}/games/{img}" if img and not img.startswith("http") else img}


def howlongtobeat(name: str) -> dict:
    clean = re.sub(r"\s*[™®©]\s*", " ", name or "").strip()
    tries = [clean]
    short = re.sub(r"\s*[-–:]\s*(game of the year|goty|definitive|complete|enhanced|remastered|deluxe|ultimate)\b.*$", "", clean, flags=re.I)
    if short and short != clean:
        tries.append(short)
    for term in tries:
        row = hltb_pick(term, hltb_search(term))
        if row and (row.get("comp_main") or row.get("comp_plus") or row.get("comp_100")):
            return hltb_public(row)
    return {"ok": False, "error": "Kein passender Eintrag bei HowLongToBeat"}
