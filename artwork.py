"""Findet Cover- und Hintergrundbilder für Spiele.

Reihenfolge der Quellen (die erste, die etwas liefert, gewinnt – die anderen bleiben als Ersatz):
  1. Eigenes Cover (vom Nutzer gesetzt)
  2. Lokaler Steam-Bildcache (appcache/librarycache) – offline, für alle installierten Steam-Spiele
  3. Steam Store API (IStoreBrowseService) – liefert die echten, aktuellen Bild-URLs (auch für neue Spiele)
  4. GOG API – Box-Art für GOG-Spiele
  5. SteamGridDB (optional, kostenloser Key) – riesige Community-Datenbank, auch für Nicht-Steam-Spiele
  6. Klassische Steam-CDN-Adressen als letzter Versuch
"""
from __future__ import annotations

import json
import re
import urllib.parse
import urllib.request
from difflib import SequenceMatcher

import net
from pathlib import Path

_HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Lumen/1.0", "Accept": "application/json"}
STEAM_ASSETS = "https://shared.cloudflare.steamstatic.com/store_item_assets/"
SGDB = "https://www.steamgriddb.com/api/v2"


def _get_json(url: str, timeout: float = 10, headers=None):
    req = urllib.request.Request(url, headers={**_HEADERS, **(headers or {})})
    with net.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8", "ignore"))


# --------------------------------------------------------------------------- Steam: statische Adressen
def steam_urls(appid: str) -> dict:
    new = f"{STEAM_ASSETS}steam/apps/{appid}/"
    old = f"https://cdn.cloudflare.steamstatic.com/steam/apps/{appid}/"
    return {
        "cover": [new + "library_600x900_2x.jpg", old + "library_600x900_2x.jpg", old + "library_600x900.jpg"],
        "hero": [new + "library_hero.jpg", old + "library_hero.jpg", new + "header.jpg", old + "header.jpg"],
    }


# --------------------------------------------------------------------------- Steam: lokaler Cache
COVER_NAMES = ("library_600x900_2x.jpg", "library_600x900.jpg", "library_capsule_2x.jpg", "library_capsule.jpg")
HERO_NAMES = ("library_hero_2x.jpg", "library_hero.jpg", "header_2x.jpg", "header.jpg")


def local_steam_art(steam_root, appid) -> dict:
    """Steam legt die Bibliotheksbilder lokal ab – alte Form: 123_library_600x900.jpg, neue Form: 123/<hash>/…"""
    out = {"cover": [], "hero": []}
    if not steam_root:
        return out
    cache = Path(steam_root) / "appcache" / "librarycache"
    if not cache.exists():
        return out
    for kind, names in (("cover", COVER_NAMES), ("hero", HERO_NAMES)):
        for name in names:
            flat = cache / f"{appid}_{name}"
            if flat.exists():
                out[kind].append(flat)
        folder = cache / str(appid)
        if folder.is_dir():
            files = {p.name.lower(): p for p in folder.rglob("*.jpg")}
            for name in names:
                if name in files:
                    out[kind].append(files[name])
    return out


# --------------------------------------------------------------------------- Steam: Store-API (echte Bild-URLs)
def steam_store_assets(appids) -> dict:
    """Fragt bis zu 50 Spiele auf einmal ab. Liefert {appid: {"cover": [...], "hero": [...]}}."""
    result = {}
    appids = [str(a) for a in appids if str(a).isdigit()]
    for i in range(0, len(appids), 50):
        chunk = appids[i:i + 50]
        payload = {
            "ids": [{"appid": int(a)} for a in chunk],
            "context": {"language": "german", "country_code": "DE"},
            "data_request": {"include_assets": True},
        }
        url = "https://api.steampowered.com/IStoreBrowseService/GetItems/v1/?" + \
              urllib.parse.urlencode({"input_json": json.dumps(payload)})
        try:
            data = _get_json(url, timeout=15)
        except Exception:
            continue
        for item in (data.get("response") or {}).get("store_items") or []:
            appid = str(item.get("appid") or item.get("id") or "")
            assets = item.get("assets") or {}
            fmt = assets.get("asset_url_format")
            if not appid or not fmt:
                continue
            build = lambda name: STEAM_ASSETS + fmt.replace("${FILENAME}", name) if name else None
            cover = [build(assets.get(k)) for k in ("library_capsule_2x", "library_capsule")]
            hero = [build(assets.get(k)) for k in ("library_hero_2x", "library_hero", "header", "main_capsule")]
            result[appid] = {"cover": [u for u in cover if u], "hero": [u for u in hero if u]}
    return result


# --------------------------------------------------------------------------- Steam: Suche per Name
_EDITION = re.compile(r"\b(goty|game of the year|definitive|complete|deluxe|ultimate|standard|gold|"
                      r"enhanced|edition|remastered|director'?s cut|anniversary)\b")


def _norm(s: str) -> str:
    s = re.sub(r"[™®©]", "", (s or "").lower())
    s = _EDITION.sub("", s)
    return re.sub(r"[^a-z0-9]", "", s)


def _similar(a: str, b: str) -> float:
    na, nb = _norm(a), _norm(b)
    if not na or not nb:
        return 0.0
    if na == nb:
        return 1.0
    if na.startswith(nb) or nb.startswith(na):
        return 0.9 if min(len(na), len(nb)) >= 5 else 0.7
    return SequenceMatcher(None, na, nb).ratio()


def find_steam_appid(name: str):
    candidates = [name]
    simple = re.sub(r"\s*[-:–(\[].*$", "", name).strip()  # "Spiel: Untertitel" -> "Spiel"
    if simple and simple != name:
        candidates.append(simple)
    for term in candidates:
        try:
            data = _get_json("https://store.steampowered.com/api/storesearch/?" +
                             urllib.parse.urlencode({"term": term, "l": "english", "cc": "DE"}))
        except Exception:
            continue
        best, score = None, 0.0
        for item in (data.get("items") or [])[:10]:
            s = _similar(name, item.get("name", ""))
            if s > score:
                best, score = item, s
        if best and score >= 0.82:
            return str(best["id"])
    return None


# --------------------------------------------------------------------------- GOG
def _href(links: dict, key: str):
    val = links.get(key)
    href = val.get("href") if isinstance(val, dict) else None
    if not href:
        return None
    href = href.replace("_{formatter}", "").replace("{formatter}", "")
    return "https:" + href if href.startswith("//") else href


def gog_art(gog_id: str) -> dict:
    try:
        d = _get_json(f"https://api.gog.com/v2/games/{gog_id}?locale=en-US")
    except Exception:
        return {}
    links = d.get("_links") or {}
    out = {}
    cover = _href(links, "boxArtImage")
    hero = _href(links, "galaxyBackgroundImage") or _href(links, "backgroundImage")
    if cover:
        out["cover"] = [cover]
    if hero:
        out["hero"] = [hero]
    return out


# --------------------------------------------------------------------------- SteamGridDB
def sgdb_art(key: str, name: str, steam_appid=None) -> dict:
    if not key:
        return {}
    auth = {"Authorization": f"Bearer {key}"}
    game_id = None
    try:
        if steam_appid:
            game_id = (_get_json(f"{SGDB}/games/steam/{steam_appid}", headers=auth).get("data") or {}).get("id")
        if not game_id:
            found = _get_json(f"{SGDB}/search/autocomplete/{urllib.parse.quote(name)}", headers=auth).get("data") or []
            best, score = None, 0.0
            for g in found[:8]:
                s = _similar(name, g.get("name", ""))
                if s > score:
                    best, score = g, s
            if best and score >= 0.75:
                game_id = best["id"]
        if not game_id:
            return {}
        out = {}
        grids = _get_json(f"{SGDB}/grids/game/{game_id}?dimensions=600x900,342x482,660x930&types=static&nsfw=false",
                          headers=auth).get("data") or []
        if grids:
            out["cover"] = [g["url"] for g in grids[:3] if g.get("url")]
        heroes = _get_json(f"{SGDB}/heroes/game/{game_id}?types=static&nsfw=false", headers=auth).get("data") or []
        if heroes:
            out["hero"] = [h["url"] for h in heroes[:2] if h.get("url")]
        return out
    except Exception:
        return {}


def test_sgdb_key(key: str) -> bool:
    try:
        _get_json(f"{SGDB}/search/autocomplete/portal", headers={"Authorization": f"Bearer {key}"})
        return True
    except Exception:
        return False


# --------------------------------------------------------------------------- Alles zusammen
def lookup(game: dict, name: str | None = None, sgdb_key: str = "") -> dict:
    """Online-Suche für ein Spiel. Lokale Bilder und eigene Cover behandelt app.py."""
    name = name or game["name"]
    art = game.get("art") or {}
    out = {"cover": [], "hero": []}

    def add(found):
        for k in ("cover", "hero"):
            out[k] += [u for u in found.get(k, []) if u and u not in out[k]]

    appid = art.get("steam_appid")
    if not appid:
        appid = find_steam_appid(name)
        if appid:
            out["steam_appid"] = appid
    if appid:
        add(steam_store_assets([appid]).get(str(appid), {}))
    if art.get("gog_id"):
        add(gog_art(art["gog_id"]))
    if sgdb_key and (len(out["cover"]) == 0 or not appid):
        add(sgdb_art(sgdb_key, name, appid))
    return out
