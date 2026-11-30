"""Plugin-System für Lumen.

Ein Plugin ist ein Ordner mit
  plugin.json  – Name, Version, Beschreibung, Icon …
  plugin.py    – def create(ctx) -> Objekt mit optionalen Methoden:
                   ui()                      -> Liste von Bausteinen für die Oberfläche (siehe README)
                   action(name, payload)     -> Ergebnis (dict) für Knöpfe/Eingaben
                   on_game_start(game)       -> ein Spiel wurde gestartet
                   on_game_stop(game, still_running) -> ein Spiel wurde beendet
                   stop()                    -> Plugin wird ausgeschaltet / Lumen beendet

Installierbare Plugins kommen ausschließlich aus dem offiziellen Lumen-Repository
(Katalog plugins/index.json). Eine Kopie liegt Lumen bei, damit es auch offline geht.
"""
from __future__ import annotations

import ctypes
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import threading
import time
import traceback
import urllib.request
from pathlib import Path

import net
from version import VERSION

BUNDLED_DIR = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent)) / "plugins"
REPO = "glegnarofficial/lumen"
RAW = f"https://raw.githubusercontent.com/{REPO}/main/plugins"
IS_WIN = os.name == "nt"


def parse_version(v: str):
    out = []
    for part in str(v or "0").split("."):
        digits = "".join(ch for ch in part if ch.isdigit())
        out.append(int(digits or 0))
    return tuple(out + [0] * (3 - len(out)))


def _get(url: str, timeout=15) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": f"Lumen/{VERSION}"})
    with net.urlopen(req, timeout=timeout) as resp:
        return resp.read()


# --------------------------------------------------------------------------- Prozesse (für Spiel-Erkennung)
def process_paths() -> list[str]:
    """Pfade aller laufenden Programme (ohne Admin-Rechte, ohne Zusatzpakete)."""
    if not IS_WIN:
        return []
    psapi, k32 = ctypes.windll.psapi, ctypes.windll.kernel32
    arr = (ctypes.c_ulong * 4096)()
    needed = ctypes.c_ulong()
    if not psapi.EnumProcesses(ctypes.byref(arr), ctypes.sizeof(arr), ctypes.byref(needed)):
        return []
    out = []
    buf = ctypes.create_unicode_buffer(1024)
    for pid in arr[: needed.value // ctypes.sizeof(ctypes.c_ulong)]:
        if not pid:
            continue
        h = k32.OpenProcess(0x1000, False, pid)  # PROCESS_QUERY_LIMITED_INFORMATION
        if not h:
            continue
        try:
            size = ctypes.c_ulong(len(buf))
            if k32.QueryFullProcessImageNameW(h, 0, buf, ctypes.byref(size)):
                out.append(buf.value)
        finally:
            k32.CloseHandle(h)
    return out


def _norm_dir(p: str) -> str | None:
    """Nur ausreichend genaue Spielordner verwenden (nicht C:\\ oder C:\\Program Files)."""
    if not p:
        return None
    try:
        path = Path(p)
    except (TypeError, ValueError):
        return None
    if len(path.parts) < 3:
        return None
    s = str(path).lower().rstrip("\\/")
    generic = ("program files", "program files (x86)", "programdata", "windows", "users")
    if path.name.lower() in generic:
        return None
    return s + os.sep


class GameWatcher:
    """Erkennt, welche Spiele gerade laufen – über die Prozesse in ihren Installationsordnern."""

    def __init__(self, games_getter, on_start, on_stop, interval=4.0):
        self._games = games_getter
        self._on_start, self._on_stop = on_start, on_stop
        self.interval = interval
        self.running: dict[str, dict] = {}
        self._stop = threading.Event()
        self._thread = None

    def start(self):
        if self._thread and self._thread.is_alive():
            return
        self._stop.clear()
        self._thread = threading.Thread(target=self._loop, daemon=True, name="lumen-gamewatch")
        self._thread.start()

    def stop(self):
        self._stop.set()

    def scan(self):
        dirs = []
        for g in self._games():
            d = _norm_dir(g.get("install_dir") or "")
            if d:
                dirs.append((d, g))
        dirs.sort(key=lambda x: -len(x[0]))  # genauester Ordner gewinnt
        now = {}
        own = str(Path(sys.executable).resolve()).lower()
        for p in process_paths():
            pl = p.lower()
            if pl == own:
                continue
            for d, g in dirs:
                if pl.startswith(d):
                    now.setdefault(g["id"], g)
                    break
        for gid in [k for k in self.running if k not in now]:
            g = self.running.pop(gid)
            self._on_stop(g, dict(self.running))
        for gid, g in now.items():
            if gid not in self.running:
                self.running[gid] = g
                self._on_start(g)
        return now

    def _loop(self):
        while not self._stop.wait(self.interval):
            try:
                self.scan()
            except Exception:  # noqa: BLE001
                traceback.print_exc()


# --------------------------------------------------------------------------- Kontext für Plugins
class Context:
    """Was ein Plugin von Lumen benutzen darf."""

    def __init__(self, manager: "PluginManager", pid: str):
        self._m, self.id = manager, pid
        self.lumen_version = VERSION
        self.data_dir = manager.root / pid / "_data"
        self.is_windows = IS_WIN

    # Einstellungen des Plugins (werden mit Lumen gespeichert)
    def get(self, key, default=None):
        return self._m.plugin_state(self.id).setdefault("settings", {}).get(key, default)

    def set(self, key, value):
        self._m.plugin_state(self.id).setdefault("settings", {})[key] = value
        self._m.save()

    def toast(self, text: str, icon: str = "gear"):
        self._m.emit("toast", {"text": str(text)[:200], "icon": icon, "plugin": self.id})

    def notify(self, title: str, text: str):
        self._m.notify(title, text)

    def refresh(self):
        """Oberfläche des Plugins neu zeichnen."""
        self._m.emit("plugin", {"id": self.id})

    def pick_file(self, label="Datei", pattern="*.*", folder=None):
        return self._m.pick_file(label, pattern, folder)

    def running_games(self) -> list[dict]:
        return [{"id": g["id"], "name": g.get("name")} for g in self._m.watcher.running.values()]

    def games(self) -> list[dict]:
        """Alle Spiele der Bibliothek (id, name, store)."""
        return sorted(({"id": g["id"], "name": g.get("name") or g["id"], "source": g.get("source")}
                       for g in self._m.watcher._games()), key=lambda g: g["name"].lower())

    def processes(self) -> list[str]:
        return process_paths()

    def open_url(self, url: str):
        self._m.open_url(url)

    @staticmethod
    def run(cmd: list[str], timeout=10, hidden=True) -> subprocess.CompletedProcess:
        flags = 0x08000000 if (IS_WIN and hidden) else 0  # CREATE_NO_WINDOW
        return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, creationflags=flags)

    @staticmethod
    def spawn(cmd: list[str] | str, console=False):
        flags = 0
        if IS_WIN:
            flags = 0x00000010 if console else (0x00000008 | 0x00000200)  # NEW_CONSOLE | DETACHED+NEW_GROUP
        return subprocess.Popen(cmd, creationflags=flags, close_fds=True, shell=isinstance(cmd, str))

    @staticmethod
    def http_json(url: str, timeout=3):
        return json.loads(_get(url, timeout))

    def log(self, *parts):
        print(f"[plugin {self.id}]", *parts)


# --------------------------------------------------------------------------- Manager
class PluginManager:
    def __init__(self, root: Path, state: dict, save, games_getter, emit, notify, pick_file, open_url):
        self.root = root
        self._state = state          # Api._state["plugins"]
        self.save = save
        self.emit = emit             # (event, payload) -> Oberfläche
        self.notify = notify
        self.pick_file = pick_file
        self.open_url = open_url
        self.loaded: dict[str, object] = {}
        self.errors: dict[str, str] = {}
        self._lock = threading.RLock()
        self._catalog_cache: tuple[float, list] | None = None
        self.watcher = GameWatcher(games_getter, self._game_started, self._game_stopped)

    # ---- Zustand
    def plugin_state(self, pid):
        return self._state.setdefault(pid, {"enabled": True, "settings": {}})

    def installed_ids(self):
        if not self.root.is_dir():
            return []
        return sorted(p.name for p in self.root.iterdir() if (p / "plugin.json").is_file())

    def manifest(self, pid, base: Path | None = None):
        try:
            return json.loads(((base or self.root) / pid / "plugin.json").read_text("utf-8"))
        except (OSError, ValueError):
            return None

    # ---- Katalog
    def catalog(self, refresh=False):
        if self._catalog_cache and not refresh and time.time() - self._catalog_cache[0] < 1800:
            return self._catalog_cache[1]
        items, online = [], False
        try:
            items = json.loads(_get(f"{RAW}/index.json"))["plugins"]
            online = True
        except Exception:  # noqa: BLE001 – offline: beigelegter Katalog
            try:
                items = json.loads((BUNDLED_DIR / "index.json").read_text("utf-8"))["plugins"]
            except (OSError, ValueError, KeyError):
                items = []
        for it in items:
            it["online"] = online
        self._catalog_cache = (time.time(), items)
        return items

    def overview(self):
        cat = {c["id"]: c for c in self.catalog()}
        out = []
        for pid in self.installed_ids():
            m = self.manifest(pid) or {}
            c = cat.get(pid, {})
            st = self.plugin_state(pid)
            out.append({**m, "id": pid, "installed": True, "enabled": st.get("enabled", True),
                        "loaded": pid in self.loaded, "error": self.errors.get(pid),
                        "update": c.get("version") if c and parse_version(c.get("version")) > parse_version(m.get("version")) else None})
        have = {o["id"] for o in out}
        available = [{**c, "installed": False} for c in cat.values() if c["id"] not in have]
        return {"installed": out, "available": available}

    # ---- Installieren / Entfernen
    def install(self, pid):
        entry = next((c for c in self.catalog() if c["id"] == pid), None)
        if not entry:  # z. B. Online-Katalog noch nicht aktualisiert -> beigelegter Katalog
            try:
                local = json.loads((BUNDLED_DIR / "index.json").read_text("utf-8"))["plugins"]
                entry = next(({**c, "online": False} for c in local if c["id"] == pid), None)
            except (OSError, ValueError, KeyError):
                entry = None
        if not entry:
            raise ValueError("Plugin nicht im Katalog gefunden.")
        if parse_version(entry.get("min_lumen", "0")) > parse_version(VERSION):
            raise ValueError(f"Dieses Plugin braucht Lumen {entry['min_lumen']} oder neuer – bitte zuerst Lumen aktualisieren.")
        tmp = self.root / f".{pid}.tmp"
        shutil.rmtree(tmp, ignore_errors=True)
        tmp.mkdir(parents=True)
        try:
            files = entry.get("files") or ["plugin.json", "plugin.py"]
            for name in files:
                if ".." in Path(name).parts or Path(name).is_absolute() or name.startswith(("/", "\\")):
                    raise ValueError("Ungültiger Dateiname im Katalog.")
                data = None
                if entry.get("online"):
                    try:
                        data = _get(f"{RAW}/{pid}/{name}", timeout=30)
                    except Exception:  # noqa: BLE001
                        data = None
                if data is None:
                    src = BUNDLED_DIR / pid / name
                    if not src.is_file():
                        raise ValueError(f"{name} konnte nicht geladen werden (offline?).")
                    data = src.read_bytes()
                dst = tmp / name
                dst.parent.mkdir(parents=True, exist_ok=True)
                dst.write_bytes(data)
            self.unload(pid)
            target = self.root / pid
            keep = target / "_data"
            if keep.is_dir():  # eigene Daten des Plugins bei Updates behalten
                shutil.move(str(keep), str(tmp / "_data"))
            shutil.rmtree(target, ignore_errors=True)
            tmp.rename(target)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        st = self.plugin_state(pid)
        st["enabled"] = True
        self.save()
        self.load(pid)
        return True

    def uninstall(self, pid):
        self.unload(pid)
        shutil.rmtree(self.root / pid, ignore_errors=True)
        self._state.pop(pid, None)
        self.save()
        self._update_watcher()
        return True

    def set_enabled(self, pid, on):
        self.plugin_state(pid)["enabled"] = bool(on)
        self.save()
        if on:
            self.load(pid)
        else:
            self.unload(pid)
        return True

    # ---- Laden
    def _update_from_bundle(self, pid):
        """Nach einem Lumen-Update: beigelegte neuere Plugin-Version übernehmen (eigene Daten bleiben)."""
        mine, bundled = self.manifest(pid), self.manifest(pid, BUNDLED_DIR)
        if not (mine and bundled) or parse_version(bundled.get("version")) <= parse_version(mine.get("version")):
            return
        try:
            for f in (BUNDLED_DIR / pid).iterdir():
                if f.is_file():
                    shutil.copy2(f, self.root / pid / f.name)
        except OSError:
            traceback.print_exc()

    def load_all(self):
        self.root.mkdir(parents=True, exist_ok=True)
        for pid in self.installed_ids():
            self._update_from_bundle(pid)
        for pid in self.installed_ids():
            if self.plugin_state(pid).get("enabled", True):
                self.load(pid)

    def load(self, pid):
        with self._lock:
            if pid in self.loaded:
                return
            m = self.manifest(pid)
            if not m:
                self.errors[pid] = "plugin.json fehlt oder ist kaputt"
                return
            try:
                spec = importlib.util.spec_from_file_location(f"lumen_plugin_{pid}", self.root / pid / m.get("entry", "plugin.py"))
                mod = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(mod)
                ctx = Context(self, pid)
                ctx.data_dir.mkdir(parents=True, exist_ok=True)
                self.loaded[pid] = mod.create(ctx)
                self.errors.pop(pid, None)
            except Exception as exc:  # noqa: BLE001
                self.errors[pid] = f"{type(exc).__name__}: {exc}"
                traceback.print_exc()
        self._update_watcher()

    def unload(self, pid):
        with self._lock:
            inst = self.loaded.pop(pid, None)
        if inst and hasattr(inst, "stop"):
            try:
                inst.stop()
            except Exception:  # noqa: BLE001
                traceback.print_exc()
        self._update_watcher()

    def shutdown(self):
        """Windows fährt herunter: Plugins dürfen noch schnell aufräumen (z. B. Licht aus)."""
        for pid, inst in list(self.loaded.items()):
            fn = getattr(inst, "on_shutdown", None)
            if fn:
                try:
                    fn()
                except Exception:  # noqa: BLE001
                    traceback.print_exc()

    def stop_all(self):
        for pid in list(self.loaded):
            self.unload(pid)
        self.watcher.stop()

    def _update_watcher(self):
        wants = any(hasattr(p, "on_game_start") or hasattr(p, "on_game_stop") for p in self.loaded.values())
        if wants:
            self.watcher.start()
        else:
            self.watcher.stop()

    # ---- Aufrufe aus der Oberfläche
    def ui(self, pid):
        inst = self.loaded.get(pid)
        if not inst:
            return {"ok": False, "error": self.errors.get(pid) or "Plugin ist ausgeschaltet."}
        try:
            return {"ok": True, "blocks": inst.ui() if hasattr(inst, "ui") else []}
        except Exception as exc:  # noqa: BLE001
            traceback.print_exc()
            return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}

    def action(self, pid, name, payload=None):
        inst = self.loaded.get(pid)
        if not inst or not hasattr(inst, "action"):
            return {"ok": False, "error": "Plugin ist ausgeschaltet."}
        try:
            res = inst.action(str(name), payload)
            return {"ok": True, **(res if isinstance(res, dict) else {})}
        except Exception as exc:  # noqa: BLE001
            traceback.print_exc()
            return {"ok": False, "error": str(exc) or type(exc).__name__}

    # ---- Spiel-Ereignisse
    def _each(self, method, *args):
        for pid, inst in list(self.loaded.items()):
            fn = getattr(inst, method, None)
            if fn:
                try:
                    fn(*args)
                except Exception:  # noqa: BLE001
                    traceback.print_exc()
                self.emit("plugin", {"id": pid})

    def _game_started(self, game):
        self._each("on_game_start", game)
        self.emit("games-running", {"ids": list(self.watcher.running)})

    def _game_stopped(self, game, still_running):
        self._each("on_game_stop", game, still_running)
        self.emit("games-running", {"ids": list(self.watcher.running)})
