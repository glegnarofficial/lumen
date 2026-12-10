"""Lumen – ein schlanker, moderner Launcher für alle deine PC-Spiele."""
from __future__ import annotations

import hashlib
import datetime
import json
import mimetypes
import os
import re
import shutil
import subprocess
import sys
import threading
import time
import urllib.parse
import uuid
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import webview

import artwork
import deals
import gameinfo
import owned
import perf
import plugins
import scanners
import updater
import winutil
from version import VERSION

APP_NAME = "Lumen"
DATA_DIR = Path(os.environ.get("APPDATA") or (Path.home() / ".config")) / APP_NAME
STATE_FILE = DATA_DIR / "library.json"
STEAMINFO_FILE = DATA_DIR / "steaminfo.json"
STEAMINFO_TTL = 14 * 24 * 3600
COVER_DIR = DATA_DIR / "covers"
ART_RETRY_SECONDS = 3 * 24 * 3600
DEFAULT_UPDATE_REPO = "glegnarofficial/lumen"  # hier liegen die offiziellen Updates
ART_VERSION = 2  # erhöhen, wenn sich die Bildsuche ändert -> alter Cache wird neu aufgebaut


class ImageServer:
    """Kleiner lokaler Server, der Bilder von der Festplatte (Steam-Cache, eigene Cover) an die Oberfläche liefert."""

    def __init__(self):
        self._files: dict[str, str] = {}
        files = self._files

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                token = self.path.split("?")[0].rsplit("/", 1)[-1].split(".")[0]
                path = files.get(token)
                if not path or not os.path.isfile(path):
                    self.send_error(404)
                    return
                with open(path, "rb") as fh:
                    data = fh.read()
                self.send_response(200)
                self.send_header("Content-Type", mimetypes.guess_type(path)[0] or "image/jpeg")
                self.send_header("Content-Length", str(len(data)))
                self.send_header("Cache-Control", "max-age=86400")
                self.end_headers()
                self.wfile.write(data)

            def log_message(self, *args):
                pass

        self._server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.port = self._server.server_address[1]
        threading.Thread(target=self._server.serve_forever, daemon=True).start()

    def url(self, path) -> str:
        path = str(path)
        token = hashlib.sha1(path.encode()).hexdigest()[:20]
        self._files[token] = path
        try:
            version = int(os.path.getmtime(path))
        except OSError:
            version = 0
        return f"http://127.0.0.1:{self.port}/img/{token}{Path(path).suffix}?v={version}"


def _dialog(kind: str):
    """Kompatibel mit pywebview 5 (OPEN_DIALOG) und 6 (FileDialog.OPEN)."""
    fd = getattr(webview, "FileDialog", None)
    return getattr(fd, kind) if fd else getattr(webview, f"{kind}_DIALOG")


def _open(target: str):
    if hasattr(os, "startfile"):
        os.startfile(target)  # type: ignore[attr-defined]
    else:
        webbrowser.open(target)


def _pretty_name(stem: str) -> str:
    name = re.sub(r"[_\-.]+", " ", stem).strip()
    return name.title() if name.islower() else name


def _load_state() -> dict:
    try:
        state = json.loads(STATE_FILE.read_text("utf-8"))
    except Exception:
        state = {}
    state.setdefault("user", {})
    state.setdefault("manual", [])
    state.setdefault("art", {})
    state.setdefault("wishlist", {})
    state.setdefault("collections", [])
    state.setdefault("settings", {"itad_key": "", "country": "DE", "cheapshark": True})
    state["settings"].setdefault("sgdb_key", "")
    if not state["settings"].get("update_repo"):
        state["settings"]["update_repo"] = DEFAULT_UPDATE_REPO
    if state.get("art_version") != ART_VERSION:
        state["art"] = {}
        state["art_version"] = ART_VERSION
    return state


class Api:
    """Alle öffentlichen Methoden sind aus JavaScript über window.pywebview.api erreichbar."""

    def __init__(self):
        self._window = None
        self._lock = threading.RLock()
        self._state = _load_state()
        self._games: dict[str, dict] = {}
        self._art_running = False
        self._maximized = False
        self._images = ImageServer()
        self._local_art: dict[str, dict] = {}
        self._pending_update = None
        self._news_cache: dict = {}
        self._wish_running = False
        self._steaminfo = self._load_steaminfo()
        self._info_lock = threading.Lock()
        hw = self._state.get("hardware")
        if not hw or not hw.get("detected") or time.time() - hw.get("at", 0) > 7 * 24 * 3600:
            threading.Thread(target=self._detect_hw, daemon=True).start()
        self._remote_update = None
        self._deals = deals.Deals(lambda: self._state["settings"])
        self._deals.rating_lookup = lambda appid: (self._steaminfo.get(str(appid)) or {}).get("rating")
        self._plugins = plugins.PluginManager(
            DATA_DIR / "plugins", self._state.setdefault("plugins", {}), self._save,
            lambda: list(self._games.values()), self._emit,
            lambda t, b: self._state["settings"].get("notifications", True) and winutil.toast(t, b),
            self._plugin_pick, self.open_url)

    # ------------------------------------------------------------------ intern
    def _save(self):
        with self._lock:
            DATA_DIR.mkdir(parents=True, exist_ok=True)
            for _ in range(5):  # andere Threads können gleichzeitig ändern -> kurz erneut versuchen
                try:
                    text = json.dumps(self._state, ensure_ascii=False, indent=1)
                    break
                except RuntimeError:
                    time.sleep(0.02)
            else:
                return
            tmp = STATE_FILE.with_suffix(".tmp")
            tmp.write_text(text, "utf-8")
            try:
                tmp.replace(STATE_FILE)
            except PermissionError:  # z. B. Virenscanner hält die Datei kurz fest
                time.sleep(0.2)
                tmp.replace(STATE_FILE)

    def _user(self, gid: str) -> dict:
        return self._state["user"].setdefault(gid, {})

    def _with_owned(self, games):
        """Nicht installierte, aber gekaufte Spiele ergänzen (installierte Version hat Vorrang)."""
        have = {g["id"] for g in games}
        names = {deals.norm_title(g["name"]) for g in games}
        extra = [dict(o) for o in (self._state.get("owned") or {}).get("games", [])
                 if o["id"] not in have and deals.norm_title(o["name"]) not in names]
        return games + extra

    def _refresh_owned(self, force=False):
        st = self._state.setdefault("owned", {})
        if not force and time.time() - st.get("updated", 0) < 6 * 3600:
            return st
        lookup = lambda ids: {k: v["name"] for k, v in deals.steam_items(ids).items()}  # noqa: E731
        res = owned.collect(self._state["settings"], lookup)
        st.update({"games": res["games"], "steam": res["steam"], "epic": res["epic"], "updated": time.time()})
        return st

    def _scan(self):
        found = scanners.scan_all()
        try:
            self._refresh_owned()
        except Exception:
            pass
        games = self._with_owned(found + [dict(m) for m in self._state["manual"]])
        now = time.time()
        first_seen = self._state.setdefault("first_seen", {})
        for g in games:
            first_seen.setdefault(g["id"], now)
        changed = {g["id"] for g in games} != set(self._games) or \
            any(self._games.get(g["id"], {}).get("playtime") != g.get("playtime") for g in games)
        with self._lock:
            self._games = {g["id"]: g for g in games}
            self._state["last_scan"] = found
        self._start_artwork()
        return changed

    def _background_scan(self):
        try:
            if self._scan():
                self._save()
                self._notify()
        except Exception:
            pass

    def _local_steam(self, appid) -> dict:
        if appid not in self._local_art:
            self._local_art[appid] = artwork.local_steam_art(scanners._steam_root(), appid)
        return self._local_art[appid]

    def _art(self, g: dict):
        user = self._state["user"].get(g["id"], {})
        cover, hero = [], []
        custom = user.get("custom_cover")
        if custom and Path(custom).exists():
            url = self._images.url(custom)
            cover.append(url)
            hero.append(url)
        cached = self._state["art"].get(g["id"], {})
        appid = (g.get("art") or {}).get("steam_appid") or cached.get("steam_appid")
        if appid and g["source"] == "steam":
            local = self._local_steam(appid)
            cover += [self._images.url(p) for p in local["cover"]]
            hero += [self._images.url(p) for p in local["hero"]]
        cover += [u for u in cached.get("cover", []) if u not in cover]
        hero += [u for u in cached.get("hero", []) if u not in hero]
        if appid:
            urls = artwork.steam_urls(appid)
            cover += [u for u in urls["cover"] if u not in cover]
            hero += [u for u in urls["hero"] if u not in hero]
        return cover, hero

    def _public(self, g: dict) -> dict:
        user = self._state["user"].get(g["id"], {})
        cover, hero = self._art(g)
        return {
            "id": g["id"],
            "name": user.get("name") or g["name"],
            "source": g["source"],
            "installDir": g.get("install_dir", ""),
            "installed": g.get("installed", True),
            "favorite": bool(user.get("favorite")),
            "hidden": bool(user.get("hidden")),
            "lastPlayed": max(user.get("last_played") or 0, g.get("steam_last_played") or 0) or None,
            "playtime": max(g.get("playtime") or 0, user.get("lumen_playtime") or 0),
            "collections": [c["id"] for c in self._state["collections"] if g["id"] in c["games"]],
            "launchArgs": user.get("launch_args") or "",
            "argsSupported": g["source"] == "steam" or g["launch"].get("type") == "exe",
            "size": g.get("size"),
            "added": self._state.get("first_seen", {}).get(g["id"]),
            "playCount": user.get("play_count", 0),
            "cover": cover,
            "hero": hero,
            "custom": bool(user.get("custom_cover")),
            "manual": g["source"] == "manual",
            "appid": (g.get("art") or {}).get("steam_appid") or self._state["art"].get(g["id"], {}).get("steam_appid"),
        }

    def _needs_art(self, g, now):
        cached = self._state["art"].get(g["id"])
        if not cached:
            return True
        if cached.get("cover"):
            return False
        return now - cached.get("checked", 0) > ART_RETRY_SECONDS

    def _start_artwork(self):
        if self._art_running:
            return
        now = time.time()
        todo = [g for g in list(self._games.values()) if self._needs_art(g, now)]
        if todo:
            self._art_running = True
            threading.Thread(target=self._artwork_worker, args=(todo,), daemon=True).start()

    def _artwork_worker(self, todo):
        try:
            sgdb_key = self._state["settings"].get("sgdb_key", "")
            # 1) Alle Steam-Spiele auf einmal über die Store-API
            steam_games = [g for g in todo if (g.get("art") or {}).get("steam_appid")]
            if steam_games:
                assets = artwork.steam_store_assets([g["art"]["steam_appid"] for g in steam_games])
                for g in steam_games:
                    info = dict(assets.get(str(g["art"]["steam_appid"]), {"cover": [], "hero": []}))
                    local = self._local_steam(g["art"]["steam_appid"])
                    if sgdb_key and not info.get("cover") and not local["cover"]:
                        extra = artwork.sgdb_art(sgdb_key, g["name"], g["art"]["steam_appid"])
                        info["cover"] = info.get("cover", []) + extra.get("cover", [])
                        info["hero"] = info.get("hero", []) + extra.get("hero", [])
                    if local["cover"]:
                        info.setdefault("cover", [])
                        info["local"] = True
                    info["checked"] = time.time()
                    with self._lock:
                        self._state["art"][g["id"]] = info
                self._save()
                self._notify()
            # 2) Alle anderen Spiele einzeln (Name-Suche, GOG, SteamGridDB)
            others = [g for g in todo if g not in steam_games]
            for i, g in enumerate(others):
                name = self._state["user"].get(g["id"], {}).get("name") or g["name"]
                info = artwork.lookup(g, name, sgdb_key)
                info["checked"] = time.time()
                with self._lock:
                    self._state["art"][g["id"]] = info
                if (i + 1) % 4 == 0 or i == len(others) - 1:
                    self._save()
                    self._notify()
                time.sleep(0.2)
        finally:
            self._art_running = False

    def _notify(self):
        if self._window:
            try:
                self._window.evaluate_js("window.lumen && window.lumen.refresh()")
            except Exception:
                pass

    def _emit(self, event, payload):
        if self._window:
            try:
                self._window.evaluate_js(
                    f"window.lumen && window.lumen.pluginEvent && window.lumen.pluginEvent({json.dumps(event)}, {json.dumps(payload)})")
            except Exception:
                pass

    def _plugin_pick(self, label, pattern, folder=None):
        try:
            result = self._window.create_file_dialog(_dialog("OPEN"), allow_multiple=False, directory=str(folder or ""),
                                                     file_types=(f"{label} ({pattern})",))
        except Exception:
            return None
        if not result:
            return None
        return str(result[0] if isinstance(result, (list, tuple)) else result)

    # ------------------------------------------------------------------ Plugins
    def plugins_overview(self, refresh=False):
        if refresh:
            self._plugins.catalog(refresh=True)
        return self._plugins.overview()

    def _plugin_call(self, fn, *args):
        try:
            return {"ok": True, "result": fn(*args), **self._plugins.overview()}
        except Exception as exc:  # noqa: BLE001
            return {"ok": False, "error": str(exc) or type(exc).__name__}

    def plugin_install(self, pid):
        return self._plugin_call(self._plugins.install, str(pid))

    def plugin_uninstall(self, pid):
        return self._plugin_call(self._plugins.uninstall, str(pid))

    def plugin_enable(self, pid, on):
        return self._plugin_call(self._plugins.set_enabled, str(pid), bool(on))

    def plugin_ui(self, pid):
        return self._plugins.ui(str(pid))

    def plugin_action(self, pid, name, payload=None):
        return self._plugins.action(str(pid), name, payload)

    def running_games(self):
        return list(self._plugins.watcher.running)

    def _pick_file(self, file_types):
        result = self._window.create_file_dialog(_dialog("OPEN"), allow_multiple=False, file_types=file_types)
        if not result:
            return None
        return Path(result[0] if isinstance(result, (list, tuple)) else result)

    # ------------------------------------------------------------------ Bibliothek
    def get_library(self):
        if not self._games:
            cached = self._state.get("last_scan")
            if cached:  # Sofortstart: letzte bekannte Bibliothek anzeigen, im Hintergrund neu scannen
                with self._lock:
                    self._games = {g["id"]: g for g in self._with_owned(cached + [dict(m) for m in self._state["manual"]])}
                threading.Thread(target=self._background_scan, daemon=True).start()
            else:
                self._scan()
        with self._lock:
            return {"games": [self._public(g) for g in self._games.values()]}

    def owned_status(self):
        st = self._state.get("owned") or {}
        s = self._state["settings"]
        return {"profile": s.get("steam_profile", ""), "hasKey": bool(s.get("steam_api_key")),
                "steam": st.get("steam") or {}, "epic": st.get("epic") or {}, "updated": st.get("updated"),
                "count": len([g for g in self._games.values() if not g.get("installed", True)])}

    def owned_connect(self, profile, key=None):
        """Steam-Profil (und optional API-Schlüssel) speichern und gekaufte Spiele laden."""
        s = self._state["settings"]
        s["steam_profile"] = (profile or "").strip()
        if key is not None:
            s["steam_api_key"] = (key or "").strip()
        try:
            self._refresh_owned(force=True)
        except Exception as exc:  # noqa: BLE001
            return {"ok": False, "error": str(exc), **self.owned_status()}
        self._scan()
        self._save()
        self._notify()
        st = self.owned_status()
        return {"ok": st["steam"].get("ok", not s["steam_profile"]), "error": st["steam"].get("error"), **st}

    def rescan(self):
        self._scan()
        return self.get_library()

    def launch(self, gid):
        g = self._games.get(gid)
        if not g:
            return {"ok": False, "error": "Spiel nicht gefunden"}
        if not g.get("installed", True):  # gekauft, aber nicht installiert -> Installation im Store starten
            try:
                _open(g["launch"]["target"])
            except Exception as exc:
                return {"ok": False, "error": str(exc)}
            return {"ok": True, "install": True}
        launch = dict(g["launch"])
        extra_args = (self._state["user"].get(gid, {}).get("launch_args") or "").strip()
        if extra_args:
            appid = (g.get("art") or {}).get("steam_appid")
            if g["source"] == "steam" and appid:  # Steam nimmt Startoptionen über steam://run/<id>//<args>/
                launch = {"type": "uri", "target": f"steam://run/{appid}//{urllib.parse.quote(extra_args)}/"}
            elif launch["type"] == "exe":
                launch["args"] = f'{launch.get("args") or ""} {extra_args}'.strip()
        try:
            if launch["type"] in ("uri", "file"):
                _open(launch["target"])
            else:
                exe = launch["target"]
                cwd = launch.get("cwd") or ""
                if not cwd or not Path(cwd).is_dir():
                    cwd = str(Path(exe).parent)
                args = launch.get("args") or ""
                if os.name == "nt":
                    proc = subprocess.Popen(f'"{exe}" {args}'.strip(), cwd=cwd,
                                            creationflags=getattr(subprocess, "DETACHED_PROCESS", 0))
                else:
                    proc = subprocess.Popen([exe, *args.split()], cwd=cwd)
                if g["source"] in ("manual", "gog", "ea", "rockstar"):  # Launcher-Starter beenden sich sofort
                    threading.Thread(target=self._track_session, args=(gid, proc), daemon=True).start()
        except Exception as exc:
            return {"ok": False, "error": str(exc)}
        if self._state["settings"].get("minimize_on_launch") and self._window:
            threading.Timer(1.0, self._window.minimize).start()
        user = self._user(gid)
        user["last_played"] = time.time()
        user["play_count"] = user.get("play_count", 0) + 1
        self._save()
        return {"ok": True, "lastPlayed": user["last_played"], "playCount": user["play_count"]}

    def _track_session(self, gid, proc):
        """Misst, wie lange ein über Lumen per .exe gestartetes Spiel läuft (Launcher-Starter zählen nur kurz)."""
        start = time.time()
        try:
            proc.wait()
        except Exception:
            return
        minutes = int((time.time() - start) / 60)
        if minutes >= 1:
            user = self._user(gid)
            user["lumen_playtime"] = user.get("lumen_playtime", 0) + minutes
            self._save()
            self._notify()

    def set_launch_args(self, gid, args):
        user = self._user(gid)
        args = (args or "").strip()[:300]
        if args:
            user["launch_args"] = args
        else:
            user.pop("launch_args", None)
        self._save()
        return args

    def toggle_favorite(self, gid):
        user = self._user(gid)
        user["favorite"] = not user.get("favorite")
        self._save()
        return user["favorite"]

    def set_hidden(self, gid, hidden):
        self._user(gid)["hidden"] = bool(hidden)
        self._save()
        return bool(hidden)

    def rename_game(self, gid, name):
        name = (name or "").strip()
        user = self._user(gid)
        if name:
            user["name"] = name
        else:
            user.pop("name", None)
        self._state["art"].pop(gid, None)  # mit neuem Namen nochmal nach Cover suchen
        self._save()
        self._start_artwork()
        return self._public(self._games[gid])

    def add_game(self):
        path = self._pick_file(("Spiele & Verknüpfungen (*.exe;*.lnk;*.url;*.bat)", "Alle Dateien (*.*)"))
        if not path:
            return None
        g = {
            "id": "manual:" + uuid.uuid4().hex[:10],
            "name": _pretty_name(path.stem),
            "source": "manual",
            "install_dir": str(path.parent),
            "launch": {"type": "exe" if path.suffix.lower() == ".exe" else "file",
                       "target": str(path), "cwd": str(path.parent)},
            "art": {},
        }
        with self._lock:
            self._state["manual"].append(g)
            self._games[g["id"]] = g
        self._save()
        self._start_artwork()
        return self._public(g)

    def remove_game(self, gid):
        """Eigene Spiele werden gelöscht, Store-Spiele nur ausgeblendet."""
        if gid.startswith("manual:"):
            with self._lock:
                self._state["manual"] = [m for m in self._state["manual"] if m["id"] != gid]
                self._games.pop(gid, None)
                self._state["user"].pop(gid, None)
            self._save()
            return True
        self.set_hidden(gid, True)
        return True

    def set_cover(self, gid):
        src = self._pick_file(("Bilder (*.jpg;*.jpeg;*.png;*.webp;*.gif)",))
        if not src:
            return None
        COVER_DIR.mkdir(parents=True, exist_ok=True)
        dst = COVER_DIR / (re.sub(r"\W", "_", gid) + src.suffix.lower())
        for old in COVER_DIR.glob(re.sub(r"\W", "_", gid) + ".*"):
            old.unlink(missing_ok=True)
        shutil.copyfile(src, dst)
        self._user(gid)["custom_cover"] = str(dst)
        self._save()
        return self._public(self._games[gid])

    def refind_art(self, gid):
        self._state["art"].pop(gid, None)
        g = self._games.get(gid)
        if g and (g.get("art") or {}).get("steam_appid"):
            self._local_art.pop(g["art"]["steam_appid"], None)
        self._save()
        self._start_artwork()
        return True

    def reset_cover(self, gid):
        self._user(gid).pop("custom_cover", None)
        self._save()
        return self._public(self._games[gid])

    def open_folder(self, gid):
        g = self._games.get(gid)
        folder = g and g.get("install_dir")
        if not folder or not Path(folder).exists():
            return {"ok": False, "error": "Ordner nicht gefunden"}
        _open(folder)
        return {"ok": True}

    # ------------------------------------------------------------------ Preisvergleich
    def _deal_call(self, fn, *args):
        try:
            return {"ok": True, **fn(*args)}
        except deals.DealError as exc:
            return {"ok": False, "error": str(exc)}
        except Exception as exc:
            return {"ok": False, "error": f"Unerwarteter Fehler: {exc}"}

    def deals_search(self, filters):
        return self._deal_call(self._deals.search, filters)

    def deals_free(self):
        return self._deal_call(self._deals.free)

    def deals_game(self, key):
        res = self._deal_call(self._deals.game, key)
        if res.get("ok"):
            req = res.get("requirements") or {}
            appid = res.get("appid")
            if appid:
                res["perf"] = self.perf_detail(appid).get("perf")
            elif req.get("minimum") or req.get("recommended"):
                res["perf"] = perf.evaluate(self._system(), perf.parse_requirements(req.get("minimum")),
                                            perf.parse_requirements(req.get("recommended")))
        return res

    def deals_tags(self):
        return deals.tag_list()

    def deals_sources(self):
        return self._deals.source_list()

    def deals_set_source(self, key, on):
        """Quelle im Shop an- oder ausschalten."""
        settings = self._state["settings"]
        if key == "cheapshark":
            settings["cheapshark"] = bool(on)
        elif any(key == k for k, *_ in deals.SOURCE_INFO):
            off = set(settings.get("sources_off") or [])
            (off.discard if on else off.add)(key)
            settings["sources_off"] = sorted(off)
        self._save()
        return {"sources": self._deals.source_list(), "enabled": self._deals.sources()}

    def open_url(self, url):
        if isinstance(url, str) and url.startswith(("https://", "http://")):
            webbrowser.open(url)
            return True
        return False

    # ------------------------------------------------------------------ Einstellungen
    def get_settings(self):
        s = self._state["settings"]
        return {"itadKey": s.get("itad_key", ""), "sgdbKey": s.get("sgdb_key", ""),
                "country": self._deals.country, "currency": self._deals.currency,
                "cheapshark": bool(s.get("cheapshark", True)), "sources": self._deals.sources(),
                "minimizeOnLaunch": bool(s.get("minimize_on_launch")), "autostart": winutil.autostart_enabled(),
                "notifications": bool(s.get("notifications", True)),
                "notifyFree": bool(s.get("notify_free", True)),
                "version": VERSION}

    def save_settings(self, values):
        key = (values.get("itadKey") or "").strip()
        country = (values.get("country") or "DE").upper()[:2]
        if key:
            try:
                self._deals.test_key(key)
            except deals.DealError as exc:
                return {"ok": False, "error": str(exc)}
        sgdb = (values.get("sgdbKey") or "").strip()
        if sgdb and sgdb != self._state["settings"].get("sgdb_key") and not artwork.test_sgdb_key(sgdb):
            return {"ok": False, "error": "Der SteamGridDB-Key wurde abgelehnt. Bitte prüfen."}
        sgdb_changed = sgdb != self._state["settings"].get("sgdb_key", "")
        self._state["settings"].update({"itad_key": key, "country": country, "sgdb_key": sgdb,
                                        "cheapshark": bool(values.get("cheapshark", True)),
                                        "minimize_on_launch": bool(values.get("minimizeOnLaunch")),
                                        "notifications": bool(values.get("notifications", True)),
                                        "notify_free": bool(values.get("notifyFree", True))})
        if "autostart" in values and bool(values["autostart"]) != winutil.autostart_enabled():
            winutil.set_autostart(bool(values["autostart"]))
        if sgdb_changed:  # mit neuem Key alle Spiele ohne Cover neu suchen
            self._state["art"] = {k: v for k, v in self._state["art"].items() if v.get("cover")}
            self._start_artwork()
        self._deals.clear_cache()
        self._save()
        return {"ok": True, **self.get_settings()}

    # ------------------------------------------------------------------ Sammlungen
    def collections(self):
        known = self._games or None
        return [{"id": c["id"], "name": c["name"],
                 "count": len([g for g in c["games"] if known is None or g in known])}
                for c in self._state["collections"]]

    def _collection(self, cid):
        return next((c for c in self._state["collections"] if c["id"] == cid), None)

    def collection_create(self, name, gid=None):
        name = (name or "").strip()[:40]
        if not name:
            return {"ok": False, "error": "Bitte einen Namen eingeben."}
        c = {"id": uuid.uuid4().hex[:8], "name": name, "games": [gid] if gid else []}
        self._state["collections"].append(c)
        self._save()
        return {"ok": True, "id": c["id"], "collections": self.collections()}

    def collection_toggle(self, cid, gid):
        c = self._collection(cid)
        if not c:
            return {"ok": False}
        if gid in c["games"]:
            c["games"].remove(gid)
            on = False
        else:
            c["games"].append(gid)
            on = True
        self._save()
        return {"ok": True, "on": on, "collections": self.collections()}

    def collection_rename(self, cid, name):
        c = self._collection(cid)
        name = (name or "").strip()[:40]
        if c and name:
            c["name"] = name
            self._save()
        return self.collections()

    def collection_delete(self, cid):
        self._state["collections"] = [c for c in self._state["collections"] if c["id"] != cid]
        self._save()
        return self.collections()

    # ------------------------------------------------------------------ Leistung & Bewertungen
    def _detect_hw(self):
        hw = perf.detect_hardware()
        hw["at"] = time.time()
        if hw.get("detected"):
            self._state["hardware"] = hw
            self._save()
            if self._window:
                try:
                    self._window.evaluate_js("window.lumen && window.lumen.systemUpdated && window.lumen.systemUpdated()")
                except Exception:
                    pass
        return hw

    def _system(self):
        return perf.system_profile(self._state.get("hardware") or {}, self._state["settings"].get("hw_override"))

    def system_info(self):
        hw = self._state.get("hardware") or {}
        return {"profile": self._system(), "gpus": hw.get("gpus", []), "override": self._state["settings"].get("hw_override") or {},
                "detectedCpu": hw.get("cpu"), "detectedGpu": hw.get("gpu"), "detectedRam": hw.get("ram_gb")}

    def system_redetect(self):
        self._detect_hw()
        return self.system_info()

    def system_set_override(self, values):
        values = values or {}
        self._state["settings"]["hw_override"] = {
            "cpu": (values.get("cpu") or "").strip(), "gpu": (values.get("gpu") or "").strip(),
            "ram_gb": values.get("ram_gb") or None,
        }
        self._save()
        return self.system_info()

    def _load_steaminfo(self):
        try:
            return json.loads(STEAMINFO_FILE.read_text("utf-8"))
        except Exception:
            return {}

    def _save_steaminfo(self):
        try:
            DATA_DIR.mkdir(parents=True, exist_ok=True)
            with self._info_lock:
                text = json.dumps(self._steaminfo, ensure_ascii=False)
            STEAMINFO_FILE.write_text(text, "utf-8")
        except Exception:
            pass

    def _steam_info(self, appid):
        appid = str(appid)
        hit = self._steaminfo.get(appid)
        if hit and "screenshots" in hit and time.time() - hit.get("at", 0) < STEAMINFO_TTL:
            return hit
        try:
            info = deals.steam_info(appid)
        except deals.DealError:
            return hit
        info["at"] = time.time()
        with self._info_lock:
            self._steaminfo[appid] = info
        return info

    def _perf_for(self, info):
        if not info:
            return None
        return perf.evaluate(self._system(), perf.parse_requirements(info.get("minimum")),
                             perf.parse_requirements(info.get("recommended")))

    def perf_batch(self, appids):
        out = {}
        changed = False
        for appid in (appids or [])[:12]:
            if not appid:
                continue
            had = str(appid) in self._steaminfo
            info = self._steam_info(appid)
            changed |= not had and bool(info)
            ev = self._perf_for(info)
            out[str(appid)] = {"level": ev["level"] if ev else "unknown", "title": ev["title"] if ev else "",
                               "rating": (info or {}).get("rating")}
        if changed:
            self._save_steaminfo()
        return out

    def news(self, appid):
        key = f"news:{appid}"
        hit = self._news_cache.get(key)
        if hit and time.time() - hit[0] < 3600:
            return hit[1]
        try:
            items = deals.steam_news(appid)
        except deals.DealError:
            items = []
        self._news_cache[key] = (time.time(), items)
        return items

    def perf_detail(self, appid):
        info = self._steam_info(appid)
        if info and str(appid) not in self._steaminfo:
            pass
        self._save_steaminfo()
        return {"perf": self._perf_for(info), "rating": (info or {}).get("rating"),
                "metacritic": (info or {}).get("metacritic"), "system": self._system(),
                "screenshots": (info or {}).get("screenshots") or [], "description": (info or {}).get("description")}

    # ------------------------------------------------------------------ Spielseite: Erfolge & Spieldauer
    def _steam_id64s(self):
        ids = []
        acc = ((self._state.get("owned") or {}).get("steam") or {}).get("id64")
        if acc:
            ids.append(str(acc))
        ids += [u["id"] for u in self._steam_ids() if u["id"] not in ids]
        return ids[:3]

    def achievements(self, gid):
        """Steam-Erfolge eines Spiels (10 Minuten zwischengespeichert)."""
        g = self._games.get(gid)
        appid = g and ((g.get("art") or {}).get("steam_appid") or self._state["art"].get(gid, {}).get("steam_appid"))
        if not g or g["source"] != "steam" or not appid:
            return {"ok": False, "error": "Erfolge gibt es nur für Steam-Spiele"}
        key = f"ach:{appid}"
        hit = self._news_cache.get(key)
        if hit and time.time() - hit[0] < 600:
            return hit[1]
        try:
            res = gameinfo.steam_achievements(appid, self._steam_id64s())
        except Exception as exc:  # noqa: BLE001
            res = {"ok": False, "error": str(exc)}
        self._news_cache[key] = (time.time(), res)
        return res

    def hltb(self, gid):
        """Spieldauer laut HowLongToBeat (14 Tage gespeichert, Fehlschläge 2 Tage)."""
        g = self._games.get(gid)
        if not g:
            return {"ok": False, "error": "Spiel nicht gefunden"}
        name = self._state["user"].get(gid, {}).get("name") or g["name"]
        store = self._state.setdefault("hltb", {})
        hit = store.get(gid)
        if hit and hit.get("q") == name and time.time() - hit.get("at", 0) < (14 if hit["res"].get("ok") else 2) * 86400:
            return hit["res"]
        try:
            res = gameinfo.howlongtobeat(name)
        except Exception as exc:  # noqa: BLE001
            return {"ok": False, "error": str(exc)}  # Netzwerkfehler nicht speichern
        store[gid] = {"q": name, "at": time.time(), "res": res}
        self._save()
        return res

    # ------------------------------------------------------------------ Wunschliste
    WISH_INTERVAL = 6 * 3600

    def _wish_public(self, w):
        best = w.get("best")
        hist = w.get("history") or []
        first = hist[0][1] if hist else None
        target = w.get("target")
        return {
            "key": w["key"], "title": w["title"], "images": w.get("images", []), "tags": w.get("tags", []),
            "kinds": w.get("kinds", ["store"]), "added": w.get("added"), "target": target, "best": best,
            "history": hist[-30:], "checked": w.get("checked"),
            "hit": bool(best and target is not None and best["price"] <= target),
            "change": round(best["price"] - first, 2) if best and first is not None else None,
            "lowest": min((h[1] for h in hist), default=None),
        }

    def wishlist(self):
        items = [self._wish_public(w) for w in self._state["wishlist"].values()]
        items.sort(key=lambda w: -(w["added"] or 0))
        return {"items": items, "checking": self._wish_running}

    def wishlist_keys(self):
        return list(self._state["wishlist"].keys())

    def wishlist_toggle(self, key, preview=None):
        wl = self._state["wishlist"]
        if key in wl:
            wl.pop(key)
            self._save()
            return {"ok": True, "on": False}
        e = self._deals.entry(key) or preview
        if not e:
            return {"ok": False, "error": "Spiel nicht gefunden – bitte erneut suchen."}
        best = e.get("best")
        wl[key] = {
            "key": key, "title": e["title"], "images": e.get("images", [])[:4], "tags": e.get("tags", []),
            "kinds": e.get("kinds", ["store"]), "ids": e.get("ids", {}), "added": time.time(), "target": None,
            "best": best, "checked": time.time() if best else None,
            "history": [[int(time.time()), best["price"]]] if best else [],
        }
        self._save()
        threading.Thread(target=self._wish_refresh, args=([key],), daemon=True).start()
        return {"ok": True, "on": True}

    def wishlist_set_target(self, key, target):
        w = self._state["wishlist"].get(key)
        if not w:
            return None
        try:
            w["target"] = round(float(target), 2) if target not in (None, "") else None
        except (TypeError, ValueError):
            w["target"] = None
        self._save()
        return self._wish_public(w)

    def wishlist_refresh(self):
        if self._wish_running:
            return {"ok": True, "running": True}
        threading.Thread(target=self._wish_refresh, daemon=True).start()
        return {"ok": True, "running": True}

    def _wish_refresh(self, keys=None):
        if self._wish_running and keys is None:
            return
        if keys is None:
            self._wish_running = True
        alerts = []
        try:
            for key in list(keys or self._state["wishlist"].keys()):
                w = self._state["wishlist"].get(key)
                if not w:
                    continue
                try:
                    if not self._deals.entry(key):  # nach Neustart: erst per Titel suchen
                        self._deals.search({"query": w["title"], "scope": "shops"})
                    if not self._deals.entry(key) and not (w.get("ids") or {}).get("steam"):
                        self._deals.search({"query": w["title"], "scope": "all"})
                    if self._deals.entry(key):
                        detail = self._deals.game(key)
                    elif (w.get("ids") or {}).get("steam"):  # direkt bei Steam nachsehen
                        d = deals.steam_details(w["ids"]["steam"], self._deals.country, self._deals.currency)
                        detail = {"best": d.get("offer")}
                    else:
                        continue
                except Exception:
                    continue
                best = detail.get("best")
                old = w.get("best")
                w["checked"] = time.time()
                if not best:
                    continue
                w["best"] = best
                hist = w.setdefault("history", [])
                if not hist or hist[-1][1] != best["price"] or time.time() - hist[-1][0] > 86400:
                    hist.append([int(time.time()), best["price"]])
                    del hist[:-60]
                if old and best["price"] < old["price"] - 0.009:
                    alerts.append({"key": key, "title": w["title"], "type": "drop", "price": best["price"],
                                   "old": old["price"], "currency": best.get("currency"), "shop": best["shop"]})
                if w.get("target") is not None and best["price"] <= w["target"] and \
                        not (old and old["price"] <= w["target"]):
                    alerts.append({"key": key, "title": w["title"], "type": "target", "price": best["price"],
                                   "currency": best.get("currency"), "shop": best["shop"]})
                time.sleep(0.3)
            self._state["wish_checked"] = time.time()
            self._save()
        finally:
            if keys is None:
                self._wish_running = False
        if alerts and self._state["settings"].get("notifications", True):
            for a in alerts[:3]:
                cur = {"EUR": "€", "CHF": "CHF", "GBP": "£", "USD": "$"}.get(a.get("currency"), "€")
                price = f"{a['price']:.2f}".replace(".", ",") + f" {cur}"
                if a["type"] == "target":
                    winutil.toast(f"Wunschpreis erreicht: {a['title']}", f"Jetzt {price} bei {a['shop']}")
                else:
                    old = f"{a['old']:.2f}".replace(".", ",") + f" {cur}"
                    winutil.toast(f"{a['title']} ist günstiger", f"{price} statt {old} bei {a['shop']}")
        if self._window:
            try:
                self._window.evaluate_js(f"window.lumen && window.lumen.wishlistUpdated({json.dumps(alerts)})")
            except Exception:
                pass

    def _steam_ids(self):
        root = scanners._steam_root()
        if not root:
            return []
        f = Path(root) / "config" / "loginusers.vdf"
        try:
            users = scanners.parse_vdf(f.read_text("utf-8", "ignore")).get("users", {})
        except Exception:
            return []
        ids = sorted(users.items(), key=lambda kv: (kv[1].get("mostrecent") != "1", kv[0]))
        return [{"id": k, "name": v.get("personaname") or v.get("accountname") or k} for k, v in ids if k.isdigit()]

    def wishlist_import_steam(self, steamid=None):
        """Übernimmt die öffentliche Steam-Wunschliste. Ohne Angabe wird der zuletzt angemeldete Steam-Nutzer genommen."""
        sid = (steamid or "").strip()
        m = re.search(r"(7656\d{13})", sid)
        if m:
            sid = m.group(1)
        elif sid:
            return {"ok": False, "error": "Bitte die SteamID64 (17 Ziffern) oder einen Profil-Link mit /profiles/… angeben.", "needId": True}
        else:
            users = self._steam_ids()
            if not users:
                return {"ok": False, "error": "Kein Steam-Konto auf diesem PC gefunden.", "needId": True}
            sid = users[0]["id"]
        try:
            items = deals.steam_wishlist(sid)
        except deals.DealError as exc:
            return {"ok": False, "error": f"Steam-Wunschliste nicht erreichbar ({exc}).", "needId": True}
        if not items:
            return {"ok": False, "error": "Die Wunschliste ist leer oder privat. Stell sie in Steam unter "
                                          "Profil → Privatsphäre → Spieldetails auf „Öffentlich“.", "needId": True}
        info = deals.steam_items([a for a, _ in items])
        added = 0
        wl = self._state["wishlist"]
        new_keys = []
        for appid, date_added in items:
            it = info.get(appid)
            if not it:
                continue
            key = deals.norm_title(it["name"])
            if not key or key in wl:
                continue
            wl[key] = {"key": key, "title": it["name"], "images": it["images"][:3], "tags": [], "kinds": ["store"],
                       "ids": {"steam": appid}, "added": date_added or time.time(), "target": None,
                       "best": None, "checked": None, "history": [], "source": "steam"}
            new_keys.append(key)
            added += 1
        self._save()
        if new_keys:
            threading.Thread(target=self._wish_refresh_marked, args=(new_keys,), daemon=True).start()
        return {"ok": True, "added": added, "total": len(items)}

    def _wish_refresh_marked(self, keys):
        self._wish_running = True
        try:
            self._wish_refresh(keys)
        finally:
            self._wish_running = False
            if self._window:
                try:
                    self._window.evaluate_js("window.lumen && window.lumen.wishlistUpdated([])")
                except Exception:
                    pass

    def _free_check(self):
        """Meldet neue Gratis-Spiele (Epic, GamerPower) – höchstens alle 6 Stunden."""
        s = self._state
        if not s["settings"].get("notify_free", True) or time.time() - s.get("free_checked", 0) < 3 * 3600:
            return
        try:
            res = self._deals.free()
        except Exception:
            return
        now = [r for r in res.get("results", []) if (r.get("free") or {}).get("status") == "now"]
        seen = set(s.get("free_seen", []))
        first_run = not s.get("free_checked")
        new = [r for r in now if r["key"] not in seen]
        s["free_seen"] = (list(seen) + [r["key"] for r in new])[-400:]
        s["free_checked"] = time.time()
        self._save()
        owned_keys = {deals.norm_title(g["name"]) for g in self._games.values()}
        new = [] if first_run else [r for r in new if r["key"] not in owned_keys]
        if new and s["settings"].get("notifications", True):
            names = ", ".join(r["title"] for r in new[:3]) + (" …" if len(new) > 3 else "")
            winutil.toast("Neue Gratis-Spiele", names)
        # Erinnerung: läuft in weniger als 24 Stunden ab und gehört dir noch nicht
        reminded = set(s.get("free_reminded", []))
        soon = []
        for r in now:
            until = (r.get("free") or {}).get("until")
            if not until or r["key"] in owned_keys or r["key"] in reminded:
                continue
            try:
                left = datetime.datetime.fromisoformat(until.replace("Z", "+00:00")).timestamp() - time.time()
            except ValueError:
                continue
            if 0 < left < 24 * 3600:
                soon.append(r)
        if soon:
            s["free_reminded"] = (list(reminded) + [r["key"] for r in soon])[-200:]
            self._save()
            if s["settings"].get("notifications", True):
                winutil.toast("Nur noch kurz gratis", ", ".join(r["title"] for r in soon[:3]) + " – jetzt sichern!")
        if new and self._window:
            try:
                self._window.evaluate_js(f"window.lumen && window.lumen.freeUpdated && window.lumen.freeUpdated({json.dumps([r['title'] for r in new])})")
            except Exception:
                pass

    def _wish_scheduler(self):
        time.sleep(8)
        while True:
            if self._state["wishlist"] and time.time() - self._state.get("wish_checked", 0) > self.WISH_INTERVAL:
                self._wish_refresh()
            self._free_check()
            time.sleep(600)

    # ------------------------------------------------------------------ Updates
    def update_info(self):
        return {"version": VERSION, "repo": self._state["settings"].get("update_repo", ""),
                "frozen": updater.is_frozen(), "installed": updater.is_installed()}

    def whats_new(self):
        """Nach einem Update einmalig zeigen, was neu ist."""
        seen = self._state.get("seen_version")
        self._state["seen_version"] = VERSION
        self._save()
        if not seen:
            return {"show": False, "first": True, "version": VERSION}
        if seen == VERSION:
            return {"show": False, "version": VERSION}
        return {"show": True, "version": VERSION, "changes": updater.parse_changelog(updater.local_changelog(), seen)}

    def update_set_repo(self, repo):
        self._state["settings"]["update_repo"] = (repo or "").strip()
        self._save()
        return True

    def _prepare(self, zip_path):
        info = updater.inspect_zip(zip_path)
        self._pending_update = info
        newer = updater.parse_version(info["version"]) > updater.parse_version(VERSION)
        return {"ok": True, "version": info["version"], "current": VERSION, "newer": newer}

    def update_pick_zip(self):
        installed = updater.is_installed()
        path = self._pick_file(("Lumen-Setup (*.exe)",) if installed else ("Lumen-Update (*.zip)",))
        if not path:
            return None
        try:
            if installed:
                self._pending_update = updater.inspect_setup(str(path))
                return {"ok": True, "version": "aus Datei", "current": VERSION, "newer": True}
            return self._prepare(str(path))
        except updater.UpdateError as exc:
            return {"ok": False, "error": str(exc)}

    def update_check(self):
        repo = self._state["settings"].get("update_repo", "")
        if not repo:
            return {"ok": False, "error": "Kein GitHub-Repo eingetragen."}
        try:
            info = updater.check_release(repo) if updater.is_installed() else updater.check_github(repo)
        except updater.UpdateError as exc:
            try:
                url = updater.zip_url(repo)
            except updater.UpdateError:
                url = None
            return {"ok": False, "error": str(exc), "browserUrl": url}
        self._remote_update = info
        newer = updater.parse_version(info["version"]) > updater.parse_version(VERSION)
        return {"ok": True, "version": info["version"], "current": VERSION, "newer": newer, "notes": info["notes"],
                "changes": info.get("changes") or [], "browserUrl": info.get("browser_url")}

    def update_download(self):
        if not self._remote_update:
            return {"ok": False, "error": "Bitte zuerst nach Updates suchen."}
        try:
            path = updater.download(self._remote_update["url"])
            if self._remote_update.get("setup"):
                self._pending_update = updater.inspect_setup(path, self._remote_update["version"])
                return {"ok": True, "version": self._remote_update["version"], "current": VERSION, "newer": True}
            return self._prepare(path)
        except updater.UpdateError as exc:
            return {"ok": False, "error": str(exc), "browserUrl": self._remote_update.get("browser_url")}
        except Exception as exc:  # noqa: BLE001
            return {"ok": False, "error": f"Download fehlgeschlagen ({exc})", "browserUrl": self._remote_update.get("browser_url")}

    def update_install(self):
        if not self._pending_update:
            return {"ok": False, "error": "Kein Update ausgewählt."}
        try:
            self._save()
            result = updater.install(self._pending_update, DATA_DIR / "backups")
        except updater.UpdateError as exc:
            return {"ok": False, "error": str(exc)}
        self._pending_update = None
        if result.get("setup"):  # Installer übernimmt Schließen, Ersetzen und Neustart
            threading.Timer(1.0, self._window.destroy).start()
            return {"ok": True, **result}

        def relaunch():
            updater.restart()
            time.sleep(0.4)
            self._window.destroy()
        threading.Timer(1.2, relaunch).start()
        return {"ok": True, **result}

    # ------------------------------------------------------------------ Fenster
    def win_minimize(self):
        self._window.minimize()

    def win_toggle_maximize(self):
        if self._maximized:
            self._window.restore()
        else:
            self._window.maximize()
        self._maximized = not self._maximized

    def win_fullscreen(self):
        self._window.toggle_fullscreen()
        return True

    # ------------------------------------------------------------------ Sicherung
    def data_export(self):
        try:
            result = self._window.create_file_dialog(_dialog("SAVE"), save_filename=f"lumen-sicherung-{time.strftime('%Y-%m-%d')}.json",
                                                     file_types=("Lumen-Sicherung (*.json)",))
        except Exception as exc:  # noqa: BLE001
            return {"ok": False, "error": str(exc)}
        if not result:
            return None
        path = Path(result[0] if isinstance(result, (list, tuple)) else result)
        data = {k: v for k, v in self._state.items() if k not in ("art", "last_scan")}
        data["_lumen_backup"] = {"version": VERSION, "date": time.time()}
        path.write_text(json.dumps(data, ensure_ascii=False, indent=1), "utf-8")
        return {"ok": True, "path": str(path)}

    def data_import(self):
        path = self._pick_file(("Lumen-Sicherung (*.json)",))
        if not path:
            return None
        try:
            data = json.loads(path.read_text("utf-8"))
        except Exception:
            return {"ok": False, "error": "Die Datei ist keine gültige Lumen-Sicherung."}
        if not isinstance(data, dict) or "_lumen_backup" not in data:
            return {"ok": False, "error": "Die Datei ist keine Lumen-Sicherung."}
        try:  # aktuellen Stand vorher sichern
            (DATA_DIR / f"library_vor_import_{time.strftime('%Y%m%d_%H%M%S')}.json").write_text(
                json.dumps(self._state, ensure_ascii=False), "utf-8")
        except Exception:
            pass
        data.pop("_lumen_backup", None)
        with self._lock:
            keep = {k: self._state[k] for k in ("art", "last_scan", "hardware") if k in self._state}
            self._state.clear()
            self._state.update(data)
            self._state.update(keep)
            for key, default in (("user", {}), ("manual", []), ("art", {}), ("wishlist", {}), ("collections", []), ("settings", {})):
                self._state.setdefault(key, default)
        self._save()
        self._scan()
        return {"ok": True}

    def win_close(self):
        self._window.destroy()


SINGLE_PORT = 47811  # lokaler Port: nur eine Lumen-Instanz gleichzeitig


def _single_instance(wait_seconds: float = 0.0):
    """Gibt einen Server-Socket zurück, wenn wir die einzige Instanz sind – sonst None
    (und das laufende Lumen wird gebeten, sein Fenster zu zeigen)."""
    import socket
    deadline = time.time() + wait_seconds
    while True:
        srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            if os.name == "nt":  # exklusiv, damit kein zweites Programm denselben Port belegt
                srv.setsockopt(socket.SOL_SOCKET, getattr(socket, "SO_EXCLUSIVEADDRUSE", -5), 1)
            else:
                srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            srv.bind(("127.0.0.1", SINGLE_PORT))
            srv.listen(2)
            return srv
        except OSError:
            srv.close()
            if time.time() < deadline:  # nach einem Update: warten, bis die alte Version beendet ist
                time.sleep(0.3)
                continue
            try:
                with socket.create_connection(("127.0.0.1", SINGLE_PORT), timeout=2) as c:
                    c.sendall(b"show")
            except OSError:
                pass
            return None


def _listen_for_show(srv, api):
    def loop():
        while True:
            try:
                conn, _ = srv.accept()
                with conn:
                    if conn.recv(16) == b"show" and api._window:
                        try:
                            api._window.restore()
                            api._window.show()
                            api._window.on_top = True
                            time.sleep(0.2)
                            api._window.on_top = False
                        except Exception:
                            pass
            except OSError:
                return
    threading.Thread(target=loop, daemon=True).start()


def _window_geometry(state: dict):
    """Letzte Fenstergröße/-position – nur übernehmen, wenn sie noch auf einem Bildschirm liegt."""
    g = state.get("window") or {}
    w = max(720, min(int(g.get("width") or 1380), 7680))
    h = max(520, min(int(g.get("height") or 860), 4320))
    x, y = g.get("x"), g.get("y")
    if x is None or y is None or not winutil.point_visible(x + 80, y + 20):
        x = y = None  # zentriert öffnen
    return {"width": w, "height": h, "x": x, "y": y, "maximized": bool(g.get("maximized"))}


def _smoketest(out: str):
    """Für den Installer-Test auf GitHub: prüft das gebaute Programm ohne Fenster."""
    import json as _json
    import traceback
    res = {"version": VERSION, "frozen": updater.is_frozen(), "installed": updater.is_installed()}
    try:
        res["ui"] = (winutil.APP_DIR / "ui" / "index.html").is_file()
        res["icon"] = winutil.ICON.is_file()
        res["changelog"] = bool(updater.parse_changelog(updater.local_changelog()))
        if sys.platform == "win32":
            import importlib
            importlib.import_module("webview.platforms.edgechromium")  # lädt .NET + WebView2
            res["webview2"] = True
        res["system"] = bool(perf.detect_hardware().get("cpu"))
        res["plugins"] = (plugins.BUNDLED_DIR / "index.json").is_file()
        import importlib.util as _ilu
        for _pid in ("fancontrol", "rgb"):  # beigelegte Plugins müssen in der EXE ladbar sein (alle Module vorhanden)
            _spec = _ilu.spec_from_file_location(f"smoke_{_pid}", plugins.BUNDLED_DIR / _pid / "plugin.py")
            _spec.loader.exec_module(_ilu.module_from_spec(_spec))
            res[f"plugin_{_pid}"] = True
        res["ok"] = all(res.get(k) for k in ("ui", "icon", "changelog", "plugins"))
    except Exception:  # noqa: BLE001
        res["ok"] = False
        res["error"] = traceback.format_exc()
    Path(out).write_text(_json.dumps(res, indent=1, default=str), "utf-8")


def main():
    if "--smoketest" in sys.argv:
        _smoketest(sys.argv[sys.argv.index("--smoketest") + 1])
        return
    srv = _single_instance(wait_seconds=12 if "--after-update" in sys.argv else 0)
    if srv is None:
        return  # Lumen läuft schon – das vorhandene Fenster wurde nach vorne geholt
    winutil.set_app_id()
    api = Api()
    _listen_for_show(srv, api)
    geo = _window_geometry(api._state)
    start_minimized = "--minimized" in sys.argv
    window = webview.create_window(
        APP_NAME,
        url=str(winutil.APP_DIR / "ui" / "index.html"),  # absolut: egal, von wo Lumen gestartet wird
        js_api=api,
        width=geo["width"],
        height=geo["height"],
        x=geo["x"],
        y=geo["y"],
        min_size=(720, 520),
        maximized=geo["maximized"] and not start_minimized,
        minimized=start_minimized,
        background_color="#0a0b10",
        text_select=False,
    )
    api._window = window
    win = api._state.setdefault("window", {})
    win.update({k: v for k, v in geo.items() if v is not None})

    def on_shown():
        hwnd = winutil.find_hwnd(window, APP_NAME)
        winutil.style_titlebar(hwnd)
        winutil.set_icon(hwnd)

    def on_resized(width, height):
        if not win.get("maximized"):
            win["width"], win["height"] = int(width), int(height)

    def on_moved(x, y):
        if not win.get("maximized") and x > -10000 and y > -10000:  # minimiert = -32000
            win["x"], win["y"] = int(x), int(y)

    def on_maximized():
        win["maximized"] = True

    def on_restored():
        win["maximized"] = False

    def on_closing():
        try:
            api._plugins.stop_all()
        except Exception:
            pass
        try:
            api._save()
        except Exception:
            pass

    window.events.shown += on_shown
    window.events.resized += on_resized
    window.events.moved += on_moved
    window.events.maximized += on_maximized
    window.events.restored += on_restored
    window.events.closing += on_closing
    threading.Thread(target=api._wish_scheduler, daemon=True).start()
    threading.Thread(target=api._plugins.load_all, daemon=True).start()
    winutil.watch_shutdown(api._plugins.shutdown)
    start_args = {"http_server": True, "debug": os.environ.get("LUMEN_DEBUG") == "1"}
    try:
        import inspect
        if "icon" in inspect.signature(webview.start).parameters and winutil.ICON.is_file():
            start_args["icon"] = str(winutil.ICON)
    except (TypeError, ValueError):
        pass
    webview.start(**start_args)


def _report_crash(exc: BaseException):
    """Schreibt den Fehler in eine Logdatei und zeigt ihn in einem Fenster an – statt still abzustürzen."""
    import traceback
    text = "".join(traceback.format_exception(type(exc), exc, exc.__traceback__))
    log = DATA_DIR / "lumen_fehler.log"
    try:
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        log.write_text(f"Lumen {VERSION} – {time.strftime('%Y-%m-%d %H:%M:%S')}\n\n{text}", "utf-8")
    except Exception:
        pass
    msg = (f"Lumen konnte nicht starten.\n\n{type(exc).__name__}: {exc}\n\n"
           f"Details stehen in:\n{log}\n\nSchick diese Datei oder einen Screenshot an Claude.")
    try:
        import ctypes
        ctypes.windll.user32.MessageBoxW(None, msg, "Lumen – Fehler", 0x10)
    except Exception:
        print(msg, file=sys.stderr)


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # noqa: BLE001
        _report_crash(exc)
        raise SystemExit(1)
