"""Findet installierte Spiele von Steam, Epic Games, GOG und Ubisoft Connect."""
from __future__ import annotations

import json
import os
import re
from pathlib import Path

try:  # nur unter Windows vorhanden
    import winreg
    HKLM, HKCU = winreg.HKEY_LOCAL_MACHINE, winreg.HKEY_CURRENT_USER
except ImportError:  # pragma: no cover
    winreg = None
    HKLM = HKCU = None


# --------------------------------------------------------------------------- Registry-Helfer
def _reg_value(root, path, name):
    if not winreg:
        return None
    try:
        with winreg.OpenKey(root, path) as key:
            return winreg.QueryValueEx(key, name)[0]
    except OSError:
        return None


def _reg_subkeys(root, path):
    if not winreg:
        return []
    keys = []
    try:
        with winreg.OpenKey(root, path) as key:
            i = 0
            while True:
                try:
                    keys.append(winreg.EnumKey(key, i))
                    i += 1
                except OSError:
                    break
    except OSError:
        pass
    return keys


# --------------------------------------------------------------------------- Steam
_VDF_TOKEN = re.compile(r'"((?:[^"\\]|\\.)*)"|([{}])')


def parse_vdf(text: str) -> dict:
    """Minimaler Parser für Valves KeyValues-Format (.vdf / .acf). Schlüssel werden kleingeschrieben."""
    tokens = [(m.group(1), True) if m.group(1) is not None else (m.group(2), False)
              for m in _VDF_TOKEN.finditer(text)]

    def parse(i):
        obj = {}
        while i < len(tokens):
            value, is_str = tokens[i]
            if not is_str and value == "}":
                return obj, i + 1
            key = value.lower()
            i += 1
            if i >= len(tokens):
                break
            nval, nstr = tokens[i]
            if not nstr and nval == "{":
                obj[key], i = parse(i + 1)
            else:
                obj[key] = nval.replace("\\\\", "\\")
                i += 1
        return obj, i

    return parse(0)[0]


STEAM_SKIP_IDS = {
    "228980",   # Steamworks Common Redistributables
    "250820",   # SteamVR
    "1070560", "1391110", "1628350", "2180100",  # Steam Linux Runtime
    "1493710", "1826330", "2348590", "2805730",  # Proton
}
STEAM_SKIP_NAME = re.compile(
    r"(proton|steam linux runtime|steamworks common|redistributable|dedicated server|\bsdk\b|soundtrack)", re.I)


def _steam_root():
    candidates = [
        _reg_value(HKCU, r"Software\Valve\Steam", "SteamPath"),
        _reg_value(HKLM, r"SOFTWARE\WOW6432Node\Valve\Steam", "InstallPath"),
        r"C:\Program Files (x86)\Steam",
        r"C:\Program Files\Steam",
    ]
    for c in candidates:
        if c and Path(c).exists():
            return Path(c)
    return None


def scan_steam():
    root = _steam_root()
    if not root:
        return []
    libraries = [root]
    vdf = root / "steamapps" / "libraryfolders.vdf"
    if vdf.exists():
        data = parse_vdf(vdf.read_text(encoding="utf-8", errors="ignore"))
        for key, val in data.get("libraryfolders", {}).items():
            if isinstance(val, dict) and val.get("path"):
                libraries.append(Path(val["path"]))
            elif isinstance(val, str) and key.isdigit():  # altes Format
                libraries.append(Path(val))

    games, seen = [], set()
    for lib in libraries:
        apps = lib / "steamapps"
        for acf in apps.glob("appmanifest_*.acf"):
            try:
                st = parse_vdf(acf.read_text(encoding="utf-8", errors="ignore")).get("appstate", {})
            except Exception:
                continue
            appid, name = st.get("appid"), st.get("name")
            if not appid or not name or appid in seen:
                continue
            if appid in STEAM_SKIP_IDS or STEAM_SKIP_NAME.search(name):
                continue
            seen.add(appid)
            games.append({
                "id": f"steam:{appid}",
                "name": name,
                "source": "steam",
                "install_dir": str(apps / "common" / st.get("installdir", "")),
                "launch": {"type": "uri", "target": f"steam://rungameid/{appid}"},
                "art": {"steam_appid": appid},
                "size": int(st.get("sizeondisk") or 0) or None,
            })
    stats = steam_playtime(root)
    for g in games:
        st = stats.get(g["art"]["steam_appid"])
        if st:
            g["playtime"], g["steam_last_played"] = st
    return games


def steam_playtime(root):
    """Spielzeit (Minuten) und zuletzt gespielt aus Steams localconfig.vdf aller Nutzer auf diesem PC."""
    result = {}
    userdata = Path(root) / "userdata"
    if not userdata.is_dir():
        return result
    for cfg in userdata.glob("*/config/localconfig.vdf"):
        try:
            data = parse_vdf(cfg.read_text(encoding="utf-8", errors="ignore"))
            apps = data.get("userlocalconfigstore", {}).get("software", {}).get("valve", {}).get("steam", {}).get("apps", {})
        except Exception:
            continue
        for appid, info in apps.items():
            if not isinstance(info, dict):
                continue
            try:
                minutes = int(info.get("playtime") or 0)
                last = int(info.get("lastplayed") or 0)
            except ValueError:
                continue
            old = result.get(appid, (0, 0))
            result[appid] = (max(old[0], minutes), max(old[1], last))
    return result


# --------------------------------------------------------------------------- Epic Games
def scan_epic():
    base = Path(os.environ.get("PROGRAMDATA", r"C:\ProgramData")) / "Epic" / "EpicGamesLauncher" / "Data" / "Manifests"
    if not base.exists():
        return []
    games = []
    for item in base.glob("*.item"):
        try:
            d = json.loads(item.read_text(encoding="utf-8", errors="ignore"))
        except Exception:
            continue
        if d.get("bIsIncompleteInstall"):
            continue
        cats = d.get("AppCategories") or []
        if cats and "games" not in cats:
            continue
        app = d.get("AppName")
        if not app or (d.get("MainGameAppName") or app) != app:  # DLCs überspringen
            continue
        ns, cid = d.get("CatalogNamespace", ""), d.get("CatalogItemId", "")
        games.append({
            "id": f"epic:{app}",
            "name": d.get("DisplayName") or app,
            "source": "epic",
            "install_dir": d.get("InstallLocation", ""),
            "launch": {"type": "uri",
                       "target": f"com.epicgames.launcher://apps/{ns}%3A{cid}%3A{app}?action=launch&silent=true"},
            "art": {},
        })
    return games


# --------------------------------------------------------------------------- GOG
def scan_gog():
    games, seen = [], set()
    for path in (r"SOFTWARE\WOW6432Node\GOG.com\Games", r"SOFTWARE\GOG.com\Games"):
        for sub in _reg_subkeys(HKLM, path):
            key = path + "\\" + sub
            name = _reg_value(HKLM, key, "gameName")
            exe = _reg_value(HKLM, key, "exe")
            if not name or not exe or _reg_value(HKLM, key, "dependsOn"):  # DLCs haben dependsOn
                continue
            gid = str(_reg_value(HKLM, key, "gameID") or sub)
            if gid in seen:
                continue
            seen.add(gid)
            games.append({
                "id": f"gog:{gid}",
                "name": name,
                "source": "gog",
                "install_dir": _reg_value(HKLM, key, "path") or str(Path(exe).parent),
                "launch": {"type": "exe", "target": exe,
                           "args": _reg_value(HKLM, key, "launchParam") or "",
                           "cwd": _reg_value(HKLM, key, "workingDir") or ""},
                "art": {"gog_id": gid},
            })
    return games


# --------------------------------------------------------------------------- Ubisoft Connect
def scan_ubisoft():
    games = []
    path = r"SOFTWARE\WOW6432Node\Ubisoft\Launcher\Installs"
    for sub in _reg_subkeys(HKLM, path):
        folder = _reg_value(HKLM, path + "\\" + sub, "InstallDir")
        if not folder or not Path(folder).exists():
            continue
        games.append({
            "id": f"ubisoft:{sub}",
            "name": Path(folder.rstrip("/\\")).name,
            "source": "ubisoft",
            "install_dir": folder,
            "launch": {"type": "uri", "target": f"uplay://launch/{sub}/0"},
            "art": {},
        })
    return games


# --------------------------------------------------------------------------- EA, Battle.net, Rockstar, Riot (über die Windows-Programmliste)
PUBLISHERS = {
    "electronic arts": "ea", "ea": "ea", "ea games": "ea", "ea sports": "ea", "respawn": "ea",
    "blizzard entertainment": "battlenet", "activision": "battlenet", "activision blizzard": "battlenet",
    "rockstar games": "rockstar",
    "riot games": "riot", "riot games, inc": "riot",
}
_SKIP_NAMES = re.compile(r"(ea app|origin|battle\.net|rockstar games launcher|social club|riot client|vanguard|redistributable|"
                         r"anti-?cheat|directx|visual c\+\+|easyanticheat|battleye|uninstall|update|launcher|"
                         r"helper|overlay|sdk|runtime|driver|service)", re.I)
_SKIP_EXE = re.compile(r"(unins|uninstall|cleanup|crash|report|setup|install|redist|vc_redist|dxsetup|launcher|helper|"
                       r"easyanticheat|battleye|eac|touchup|activation)", re.I)
BLIZZARD_CODES = {"overwatch": "Pro", "diablo iv": "Fen", "diablo iii": "D3", "diablo ii resurrected": "OSI",
                  "world of warcraft": "WoW", "hearthstone": "WTCG", "starcraft ii": "S2", "starcraft": "S1",
                  "heroes of the storm": "Hero", "warcraft iii": "W3", "diablo immortal": "ANBS",
                  "call of duty": "Auks", "warcraft rumble": "GRY", "crash bandicoot 4": "WLBY"}


def _uninstall_entries():
    if not winreg:
        return []
    out = []
    for root, path in ((HKLM, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"),
                       (HKLM, r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall"),
                       (HKCU, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall")):
        for sub in _reg_subkeys(root, path):
            key = path + "\\" + sub
            name = _reg_value(root, key, "DisplayName")
            if not name:
                continue
            out.append({"key": sub, "name": str(name).strip(), "publisher": str(_reg_value(root, key, "Publisher") or ""),
                        "location": _reg_value(root, key, "InstallLocation") or "",
                        "icon": _reg_value(root, key, "DisplayIcon") or "",
                        "uninstall": _reg_value(root, key, "UninstallString") or ""})
    return out


def _clean_path(p):
    p = str(p or "").strip().strip('"')
    return re.sub(r",\s*-?\d+$", "", p).strip('"')


def _guess_exe(name, location, icon):
    cand = _clean_path(icon)
    if cand.lower().endswith(".exe") and Path(cand).is_file() and not _SKIP_EXE.search(Path(cand).name):
        return cand
    loc = Path(_clean_path(location))
    if not loc.is_dir():
        return None
    exes = [p for p in list(loc.glob("*.exe")) + list(loc.glob("*/*.exe")) if not _SKIP_EXE.search(p.name)]
    if not exes:
        return None
    want = re.sub(r"[^a-z0-9]", "", name.lower())
    exes.sort(key=lambda p: (re.sub(r"[^a-z0-9]", "", p.stem.lower()) not in want and
                             want not in re.sub(r"[^a-z0-9]", "", p.stem.lower()), -p.stat().st_size))
    return str(exes[0])


def _battlenet_exe(entries):
    for e in entries:
        if e["name"].strip().lower() == "battle.net":
            for cand in (Path(_clean_path(e["location"])) / "Battle.net.exe", Path(_clean_path(e["icon"]))):
                if cand.name.lower() == "battle.net.exe" and cand.is_file():
                    return str(cand)
    default = Path(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")) / "Battle.net" / "Battle.net.exe"
    return str(default) if default.is_file() else None


def scan_uninstall_launchers():
    games, seen = [], set()
    entries = _uninstall_entries()
    bnet = _battlenet_exe(entries) if any(PUBLISHERS.get(e["publisher"].lower().strip(" .")) == "battlenet" for e in entries) else None
    for e in entries:
        source = PUBLISHERS.get(e["publisher"].lower().strip(" .")) or PUBLISHERS.get(e["publisher"].lower().split(",")[0].strip())
        if not source or _SKIP_NAMES.search(e["name"]):
            continue
        if e["key"].lower().startswith("steam app") or "steam://" in e["uninstall"].lower():
            continue  # über Steam installiert – kommt schon aus dem Steam-Scan
        name = re.sub(r"\s*\((x64|64-bit|32-bit)\)\s*$", "", e["name"]).strip()
        gid = f"{source}:{re.sub(r'[^a-z0-9]', '', name.lower())}"
        if gid in seen:
            continue
        launch = None
        if source == "riot":
            m = re.search(r'"?([^"]*RiotClientServices\.exe)"?.*--uninstall-product=(\S+)', e["uninstall"])
            if m:
                launch = {"type": "exe", "target": m.group(1), "args": f"--launch-product={m.group(2)} --launch-patchline=live"}
        if source == "battlenet":
            code = next((c for k, c in BLIZZARD_CODES.items() if name.lower().startswith(k)), None)
            if code and bnet:  # startet das Spiel direkt über Battle.net
                launch = {"type": "exe", "target": bnet, "args": f'--exec="launch {code}"', "cwd": str(Path(bnet).parent)}
            elif code:
                launch = {"type": "uri", "target": f"battlenet://{code}"}
        if not launch:
            exe = _guess_exe(name, e["location"], e["icon"])
            if not exe:
                continue
            launch = {"type": "exe", "target": exe, "args": "", "cwd": str(Path(exe).parent)}
        seen.add(gid)
        games.append({"id": gid, "name": name, "source": source,
                      "install_dir": _clean_path(e["location"]) or str(Path(launch["target"]).parent),
                      "launch": launch, "art": {}})
    return games


# --------------------------------------------------------------------------- Amazon Games
def scan_amazon():
    import sqlite3
    db = Path(os.environ.get("LOCALAPPDATA", "")) / "Amazon Games" / "Data" / "Games" / "Sql" / "GameInstallInfo.sqlite"
    if not db.is_file():
        return []
    games = []
    try:
        con = sqlite3.connect(f"file:{db}?mode=ro", uri=True, timeout=2)
        try:
            rows = con.execute("SELECT Id, ProductTitle, InstallDirectory, Installed FROM DbSet").fetchall()
        finally:
            con.close()
    except Exception:
        return []
    for gid, title, folder, installed in rows:
        if not title or (installed is not None and not installed):
            continue
        games.append({"id": f"amazon:{gid}", "name": title, "source": "amazon", "install_dir": folder or "",
                      "launch": {"type": "uri", "target": f"amazon-games://play/{gid}"}, "art": {}})
    return games


# --------------------------------------------------------------------------- Xbox / Microsoft Store (Game Pass)
_XBOX_PS = r"""
$ErrorActionPreference = 'SilentlyContinue'
Get-AppxPackage | Where-Object { -not $_.IsFramework -and $_.SignatureKind -eq 'Store' -and $_.InstallLocation -and
  (Test-Path (Join-Path $_.InstallLocation 'MicrosoftGame.config')) } | ForEach-Object {
  $m = Get-AppxPackageManifest $_
  $cfg = [xml](Get-Content (Join-Path $_.InstallLocation 'MicrosoftGame.config') -Raw)
  $title = $cfg.Game.ShellVisuals.DefaultDisplayName
  if (-not $title -or $title -like 'ms-resource*') { $title = $m.Package.Properties.DisplayName }
  [pscustomobject]@{ Name = $_.Name; Family = $_.PackageFamilyName; Loc = $_.InstallLocation;
    App = @($m.Package.Applications.Application)[0].Id; Title = $title }
} | ConvertTo-Json -Compress
"""


def scan_xbox():
    if os.name != "nt":
        return []
    import subprocess
    try:
        out = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", _XBOX_PS],
                             capture_output=True, text=True, timeout=40,
                             creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)).stdout
        data = json.loads(out or "[]")
    except Exception:
        return []
    if isinstance(data, dict):
        data = [data]
    games = []
    for d in data:
        title = d.get("Title") or ""
        if not title or title.startswith("ms-resource"):
            title = re.sub(r"^[A-Za-z0-9]+\.", "", d.get("Name", "")).replace("-", " ")
            title = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", title).strip()
        if not d.get("Family") or not d.get("App"):
            continue
        games.append({"id": f"xbox:{d['Family']}", "name": title, "source": "xbox", "install_dir": d.get("Loc") or "",
                      "launch": {"type": "uri", "target": f"shell:AppsFolder\\{d['Family']}!{d['App']}"}, "art": {}})
    return games


def galaxy_playtime():
    """Spielzeit aus der GOG-Galaxy-Datenbank (falls Galaxy installiert ist).
    Galaxy zählt auch Spiele anderer Stores mit, wenn sie dort verknüpft sind."""
    import sqlite3
    db = Path(os.environ.get("PROGRAMDATA", r"C:\ProgramData")) / "GOG.com" / "Galaxy" / "storage" / "galaxy-2.0.db"
    result = {}
    if not db.is_file():
        return result
    try:
        con = sqlite3.connect(f"file:{db}?mode=ro", uri=True, timeout=2)
        try:
            for key, minutes in con.execute("SELECT releaseKey, minutesInGame FROM GameTimes"):
                result[key] = [int(minutes or 0), 0]
            try:
                for key, last in con.execute("SELECT gameReleaseKey, lastPlayedDate FROM LastPlayedDates"):
                    if last:
                        import datetime
                        ts = int(datetime.datetime.fromisoformat(str(last).replace("Z", "")).timestamp())
                        result.setdefault(key, [0, 0])[1] = ts
            except sqlite3.Error:
                pass
        finally:
            con.close()
    except Exception:
        return {}
    return result


def _apply_galaxy(games):
    times = galaxy_playtime()
    if not times:
        return
    for g in games:
        key = {"gog": f"gog_{g['id'][4:]}", "epic": f"epic_{g['id'][5:]}", "steam": f"steam_{g['id'][6:]}",
               "ubisoft": f"uplay_{g['id'][8:]}"}.get(g["source"])
        t = times.get(key)
        if not t:
            continue
        if t[0] > (g.get("playtime") or 0):
            g["playtime"] = t[0]
        if t[1] > (g.get("steam_last_played") or 0):
            g["steam_last_played"] = t[1]


SCANNERS = (scan_steam, scan_epic, scan_gog, scan_ubisoft, scan_uninstall_launchers, scan_amazon, scan_xbox)


def scan_all():
    """Alle Stores gleichzeitig durchsuchen (Xbox braucht ein paar Sekunden, der Rest ist schnell)."""
    from concurrent.futures import ThreadPoolExecutor
    games = []
    with ThreadPoolExecutor(max_workers=len(SCANNERS)) as pool:
        futures = [(sc, pool.submit(sc)) for sc in SCANNERS]
        for scanner, fut in futures:
            try:
                games.extend(fut.result(timeout=60))
            except Exception as exc:  # ein kaputter Store soll nicht alles stoppen
                print(f"[Lumen] {scanner.__name__} fehlgeschlagen: {exc}")
    # Doppelte Einträge vermeiden: Store-Scans haben Vorrang vor der Windows-Programmliste
    primary = {re.sub(r"[^a-z0-9]", "", g["name"].lower()) for g in games if g["source"] in ("steam", "epic", "gog", "ubisoft")}
    games = [g for g in games if g["source"] in ("steam", "epic", "gog", "ubisoft")
             or re.sub(r"[^a-z0-9]", "", g["name"].lower()) not in primary]
    try:
        _apply_galaxy(games)
    except Exception:
        pass
    return games
