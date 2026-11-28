"""Spiele, die dir gehören, aber nicht installiert sind.

Steam:  1) mit eigenem Web-API-Schlüssel (vollständig, auch bei privatem Profil)
        2) über das öffentliche Profil (Steam liefert das seit 2025 ohne Schlüssel meist nicht mehr)
        3) ohne Schlüssel: die Bibliothek des Steam-Clients auf diesem PC (Bild-Cache aller Spiele der Bibliothek)
        4) immer zusätzlich: Spiele, die auf diesem PC schon einmal gespielt wurden (localconfig.vdf)
Epic:   Katalog-Cache des Epic Games Launchers (enthält alle Spiele des Kontos, auch Gratis-Aktionen)
"""
from __future__ import annotations

import base64
import html
import json
import os
import re
import urllib.parse
import urllib.request
from pathlib import Path

import net
import scanners

UA = "Lumen (Windows game launcher; https://github.com/glegnarofficial/lumen)"


class OwnedError(Exception):
    pass


def _get(url: str, timeout=20) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "de-DE,de;q=0.9,en;q=0.8",
                                               "Cookie": "birthtime=0; lastagecheckage=1-0-1990; wants_mature_content=1"})
    try:
        with net.urlopen(req, timeout=timeout) as resp:
            return resp.read().decode("utf-8", "replace")
    except Exception as exc:  # noqa: BLE001
        raise OwnedError(net.describe(exc)) from exc


# --------------------------------------------------------------------------- Steam-Konto
def parse_profile(text: str) -> tuple[str, str] | None:
    """('id64', '7656…') oder ('vanity', 'name') aus Link, ID oder Profilname."""
    t = (text or "").strip().rstrip("/")
    if not t:
        return None
    m = re.search(r"steamcommunity\.com/profiles/(\d{17})", t)
    if m:
        return ("id64", m.group(1))
    m = re.search(r"steamcommunity\.com/id/([^/?#]+)", t)
    if m:
        return ("vanity", m.group(1))
    if re.fullmatch(r"\d{17}", t):
        return ("id64", t)
    if re.fullmatch(r"[A-Za-z0-9_-]{2,32}", t):
        return ("vanity", t)
    return None


def resolve_steam_id(text: str, key: str | None = None) -> dict:
    """Profil-Link → {'id64', 'name', 'avatar', 'public'}."""
    parsed = parse_profile(text)
    if not parsed:
        raise OwnedError("Das sieht nicht nach einem Steam-Profil aus (z. B. https://steamcommunity.com/id/deinname).")
    kind, val = parsed
    if kind == "vanity" and key:
        try:
            r = json.loads(_get("https://api.steampowered.com/ISteamUser/ResolveVanityURL/v1/?" +
                                urllib.parse.urlencode({"key": key, "vanityurl": val})))["response"]
            if r.get("success") == 1:
                kind, val = "id64", r["steamid"]
        except (OwnedError, ValueError, KeyError):
            pass
    base = f"https://steamcommunity.com/{'profiles' if kind == 'id64' else 'id'}/{val}"
    xml = _get(base + "/?xml=1")
    if "<steamID64>" not in xml:
        if "The specified profile could not be found" in xml or "<error>" in xml:
            raise OwnedError("Steam-Profil nicht gefunden – stimmt der Link?")
        raise OwnedError("Steam hat keine Profildaten geliefert. Bitte später erneut versuchen.")
    tag = lambda t: (re.search(rf"<{t}>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</{t}>", xml, re.S) or [None, ""])[1].strip()  # noqa: E731
    return {"id64": tag("steamID64"), "name": html.unescape(tag("steamID")), "avatar": tag("avatarMedium"),
            "public": tag("privacyState") == "public"}


def steam_owned_api(id64: str, key: str) -> list[dict]:
    data = json.loads(_get("https://api.steampowered.com/IPlayerService/GetOwnedGames/v1/?" + urllib.parse.urlencode(
        {"key": key, "steamid": id64, "include_appinfo": 1, "include_played_free_games": 1, "format": "json"})))
    games = (data.get("response") or {}).get("games")
    if games is None:
        raise OwnedError("Steam hat keine Spieleliste geliefert – ist der API-Schlüssel richtig?")
    return [{"appid": str(g["appid"]), "name": g.get("name") or f"App {g['appid']}",
             "playtime": int(g.get("playtime_forever") or 0), "last": int(g.get("rtime_last_played") or 0)} for g in games]


def steam_owned_public(id64: str) -> list[dict]:
    """Öffentliche Spieleliste – zuerst das XML-Format, sonst die eingebetteten Daten der Webseite."""
    base = f"https://steamcommunity.com/profiles/{id64}/games/?tab=all"
    text = _get(base + "&xml=1")
    if "<gamesList>" in text:
        out = []
        for block in re.findall(r"<game>(.*?)</game>", text, re.S):
            appid = re.search(r"<appID>(\d+)</appID>", block)
            name = re.search(r"<name>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</name>", block, re.S)
            hours = re.search(r"<hoursOnRecord>([\d.,]+)</hoursOnRecord>", block)
            if appid and name:
                out.append({"appid": appid.group(1), "name": html.unescape(name.group(1).strip()),
                            "playtime": int(float(hours.group(1).replace(",", "")) * 60) if hours else 0, "last": 0})
        if out or "<games>" in text:
            return out
    page = _get(base)
    m = re.search(r'data-profile-gameslist="([^"]+)"', page)
    if m:
        data = json.loads(html.unescape(m.group(1)))
        return [{"appid": str(g["appid"]), "name": g.get("name") or "", "playtime": int(g.get("playtime_forever") or 0),
                 "last": int(g.get("rtime_last_played") or 0)} for g in data.get("rgGames", [])]
    m = re.search(r"var rgGames\s*=\s*(\[.*?\]);", page, re.S)
    if m:
        return [{"appid": str(g["appid"]), "name": g.get("name") or "", "playtime": int(float(g.get("hours_forever") or 0) * 60),
                 "last": int(g.get("last_played") or 0)} for g in json.loads(m.group(1))]
    raise OwnedError("Steam gibt die Spieleliste ohne Schlüssel nicht heraus.")


def steam_local_history() -> list[dict]:
    """Spiele, die auf diesem PC mit Steam schon gespielt wurden (auch wenn sie inzwischen deinstalliert sind)."""
    root = scanners._steam_root()
    if not root:
        return []
    stats = scanners.steam_playtime(root)
    return [{"appid": a, "name": "", "playtime": p, "last": last} for a, (p, last) in stats.items()
            if a.isdigit() and (p or last) and a not in scanners.STEAM_SKIP_IDS]


def steam_library_cache() -> list[dict]:
    """Alle Spiele, die der Steam-Client auf diesem PC in deiner Bibliothek anzeigt (aus dem Bild-Cache)."""
    root = scanners._steam_root()
    cache = root / "appcache" / "librarycache" if root else None
    if not cache or not cache.is_dir():
        return []
    ids = set()
    for p in cache.iterdir():
        name = p.name
        if p.is_dir() and name.isdigit():          # neues Format: librarycache/<appid>/…
            ids.add(name)
        else:                                       # altes Format: <appid>_library_600x900.jpg
            m = re.match(r"(\d+)_(library|header|logo|icon)", name)
            if m:
                ids.add(m.group(1))
    return [{"appid": a, "name": "", "playtime": 0, "last": 0} for a in sorted(ids, key=int)]


def steam_entry(g: dict) -> dict:
    appid = g["appid"]
    return {"id": f"steam:{appid}", "name": g["name"] or f"Steam-Spiel {appid}", "source": "steam", "installed": False,
            "launch": {"type": "uri", "target": f"steam://install/{appid}"}, "art": {"steam_appid": appid},
            "playtime": g.get("playtime") or 0, "steam_last_played": g.get("last") or 0}


# --------------------------------------------------------------------------- Epic
def epic_owned() -> list[dict]:
    path = Path(os.environ.get("PROGRAMDATA", r"C:\ProgramData")) / "Epic" / "EpicGamesLauncher" / "Data" / "Catalog" / "catcache.bin"
    if not path.is_file():
        return []
    try:
        items = json.loads(base64.b64decode(path.read_bytes()))
    except (ValueError, OSError):
        return []
    out = []
    for it in items if isinstance(items, list) else []:
        cats = {c.get("path") for c in it.get("categories") or []}
        if "games" not in cats or it.get("mainGameItem") or "addons" in cats:
            continue
        rel = (it.get("releaseInfo") or [{}])[0]
        app = rel.get("appId")
        if not app or "Windows" not in (rel.get("platform") or ["Windows"]):
            continue
        ns, cid = it.get("namespace"), it.get("id")
        title = it.get("title") or app
        img = next((k.get("url") for k in it.get("keyImages") or [] if k.get("type") in ("DieselGameBoxTall", "OfferImageTall")), None)
        out.append({"id": f"epic:{app}", "name": title, "source": "epic", "installed": False,
                    "launch": {"type": "uri", "target": f"com.epicgames.launcher://apps/{ns}%3A{cid}%3A{app}?action=install"},
                    "art": {"cover_url": img} if img else {}})
    return out


# --------------------------------------------------------------------------- Alles zusammen
def collect(settings: dict, name_lookup=None) -> dict:
    """Ergebnis: {'games': [...], 'steam': {...Status...}, 'epic': {...}}."""
    result = {"games": [], "steam": {}, "epic": {}}
    steam = []
    profile = (settings.get("steam_profile") or "").strip()
    key = (settings.get("steam_api_key") or "").strip() or None
    if profile:
        try:
            acc = resolve_steam_id(profile, key)
            result["steam"].update(acc)
        except (OwnedError, ValueError, KeyError) as exc:
            result["steam"].update({"ok": False, "error": str(exc)})
        if result["steam"].get("id64"):
            try:
                steam = steam_owned_api(result["steam"]["id64"], key) if key else steam_owned_public(result["steam"]["id64"])
                result["steam"].update({"ok": True, "via": "api" if key else "profil"})
            except (OwnedError, ValueError, KeyError) as exc:
                if key:
                    result["steam"].update({"ok": False, "error": str(exc)})
    if not steam:  # ohne Schlüssel: Bibliothek des Steam-Clients auf diesem PC
        steam = steam_library_cache()
        if steam:
            result["steam"].update({"ok": True, "via": "client"})
            result["steam"].pop("error", None)
        elif profile and not result["steam"].get("error"):
            result["steam"].update({"ok": False, "error": "Steam gibt deine Spieleliste ohne Schlüssel nicht heraus und auf diesem PC "
                                    "wurde keine Steam-Bibliothek gefunden. Trage einen kostenlosen Web-API-Schlüssel ein."})
    seen = {g["appid"] for g in steam}
    steam += [g for g in steam_local_history() if g["appid"] not in seen]
    local = {a: (p, last) for a, (p, last) in (scanners.steam_playtime(scanners._steam_root()).items() if scanners._steam_root() else [])}
    for g in steam:  # Spielzeit aus dem lokalen Verlauf ergänzen
        if g["appid"] in local and not g.get("playtime"):
            g["playtime"], g["last"] = local[g["appid"]]
    missing = [g["appid"] for g in steam if not g["name"]]
    if missing and name_lookup:
        try:
            names = name_lookup(missing)
            for g in steam:
                if not g["name"]:
                    g["name"] = names.get(g["appid"], "")
        except Exception:  # noqa: BLE001
            pass
    steam = [g for g in steam if g["name"] and g["appid"] not in scanners.STEAM_SKIP_IDS
             and not scanners.STEAM_SKIP_NAME.search(g["name"])
             and not re.search(r"\b(demo|playtest|beta|benchmark|trailer|wallpaper engine)\b", g["name"], re.I)]
    result["steam"]["count"] = len(steam)
    result["games"] += [steam_entry(g) for g in steam]
    try:
        epic = epic_owned()
        result["epic"] = {"ok": True, "count": len(epic)} if epic else {}
        result["games"] += epic
    except Exception as exc:  # noqa: BLE001
        result["epic"] = {"ok": False, "error": str(exc)}
    return result
