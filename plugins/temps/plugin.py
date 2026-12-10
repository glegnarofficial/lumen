"""Temperaturen – alle Sensoren deines PCs auf einen Blick, mit Verlauf, Höchstwerten pro Spiel und Hitze-Warnung.

Die Messwerte kommen aus sensors.py (LibreHardwareMonitor, HWiNFO, nvidia-smi, ACPI).
Andere Plugins (z. B. die Lüftersteuerung) lesen die aktuellen Werte aus %APPDATA%\\Lumen\\sensors.json.
"""
from __future__ import annotations

import importlib.util
import json
import threading
import time
from collections import deque
from pathlib import Path

_spec = importlib.util.spec_from_file_location("lumen_temps_sensors", Path(__file__).with_name("sensors.py"))
sensors = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sensors)

HISTORY = 120  # Messpunkte pro Sensor für die Verlaufskurve
# Bereich: (Bezeichnung, Symbol, warm ab, heiß ab)
AREAS = {"cpu": ("Prozessor", "cpu", 80, 90), "gpu": ("Grafikkarte", "thermo", 75, 85),
         "board": ("Mainboard", "layers", 60, 75), "drive": ("SSD", "download", 55, 70),
         "ram": ("Arbeitsspeicher", "layers", 55, 70)}
LHM_WINGET = "LibreHardwareMonitor.LibreHardwareMonitor"


def _tone(group, value):
    _, _, warm, hot = AREAS.get(group, ("", "", 70, 85))
    return "bad" if value >= hot else "warn" if value >= warm else "ok"


def _short(hw: str) -> str:
    for cut in ("CPU [#0]: ", "GPU [#0]: ", "S.M.A.R.T.: ", "Drive: ", "NVIDIA ", "AMD ", "Intel(R) ", "(R)", "(TM)", " Processor"):
        hw = hw.replace(cut, "")
    return hw.split(":")[0].strip()[:40]


class TempsPlugin:
    def __init__(self, ctx):
        self.ctx = ctx
        self.reader = sensors.Reader(run=ctx.run, http_json=ctx.http_json, processes=ctx.processes)
        self.current: list[dict] = []
        self.summary: dict = {}
        self.hist: dict[str, deque] = {}
        self.peak: dict[str, float] = {}
        self.low: dict[str, float] = {}
        self.games: dict[str, dict] = {}   # laufende Spiele → Höchstwerte
        self._alerted: dict[str, float] = {}
        self._viewed = 0.0
        self._stop = threading.Event()
        self._lock = threading.Lock()
        try:
            self.shared = Path(ctx.data_dir).parents[2] / "sensors.json"   # …\Lumen\plugins\temps\_data → …\Lumen
        except IndexError:
            self.shared = Path(ctx.data_dir) / "sensors.json"
        self._thread = threading.Thread(target=self._loop, daemon=True, name="lumen-temps")
        self._thread.start()

    # ------------------------------------------------------------------ Messen
    def _interval(self):
        busy = time.time() - self._viewed < 20 or self.games
        return 2.0 if busy else float(self.ctx.get("idle_interval", 10))

    def _loop(self):
        while not self._stop.is_set():
            try:
                self.poll()
            except Exception as exc:  # noqa: BLE001
                self.ctx.log("Messfehler", exc)
            self._stop.wait(self._interval())

    def poll(self):
        found = self.reader.read(self.ctx.get("mode", "auto"), now=time.time())
        summ = sensors.summary(found)
        with self._lock:
            self.current, self.summary = found, summ
            for s in found:
                if s["value"] is None:
                    continue
                self.hist.setdefault(s["id"], deque(maxlen=HISTORY)).append(s["value"])
                self.peak[s["id"]] = max(self.peak.get(s["id"], s["value"]), s["value"])
                self.low[s["id"]] = min(self.low.get(s["id"], s["value"]), s["value"])
            for g in self.games.values():
                for area in ("cpu", "gpu"):
                    if area in summ:
                        g[area] = max(g.get(area) or 0, summ[area]["value"])
        self._write_shared(found, summ)
        self._check_alerts(summ)

    def _write_shared(self, found, summ):
        data = {"at": time.time(), "source": self.reader.source, "sources": self.reader.sources,
                "summary": {k: {"value": v["value"], "name": v["name"], "hw": v["hw"], "id": v["id"],
                                "max": self.peak.get(v["id"]), "spark": list(self.hist.get(v["id"], []))[-60:]}
                            for k, v in summ.items()},
                "sensors": found}
        try:
            tmp = self.shared.with_suffix(".tmp")
            tmp.write_text(json.dumps(data, ensure_ascii=False), "utf-8")
            tmp.replace(self.shared)
        except OSError:
            pass

    def _check_alerts(self, summ):
        if not self.ctx.get("alerts", True):
            return
        if self.ctx.get("alert_when", "game") == "game" and not self.games:
            return
        now = time.time()
        for area, key, default in (("cpu", "cpu_limit", 90), ("gpu", "gpu_limit", 85)):
            limit = float(self.ctx.get(key, default) or 0)
            s = summ.get(area)
            if not limit or not s or s["value"] < limit or now - self._alerted.get(area, 0) < 600:
                continue
            self._alerted[area] = now
            game = next(iter(self.games.values()), None)
            where = f" während {game['name']}" if game else ""
            self.ctx.notify(f"{AREAS[area][0]} wird heiß", f"{s['value']:.0f} °C{where} – Grenze {limit:.0f} °C")

    # ------------------------------------------------------------------ Spiele
    def on_game_start(self, game):
        self.games[game["id"]] = {"name": game.get("name") or "Spiel", "start": time.time(), "cpu": None, "gpu": None}

    def on_game_stop(self, game, still_running):
        g = self.games.pop(game["id"], None)
        if not g:
            return
        minutes = round((time.time() - g["start"]) / 60)
        if minutes < 1 or not (g["cpu"] or g["gpu"]):
            return
        log = [x for x in (self.ctx.get("game_log") or []) if x.get("id") != game["id"]]
        log.insert(0, {"id": game["id"], "name": g["name"], "cpu": g["cpu"], "gpu": g["gpu"], "minutes": minutes, "at": time.time()})
        self.ctx.set("game_log", log[:8])

    def stop(self):
        self._stop.set()

    # ------------------------------------------------------------------ Oberfläche
    def _row(self, s, scale=None):
        lo, hi = scale or ((20, 100) if s["kind"] == "temp" else (0, 100))
        return {"name": s["name"], "value": s["value"], "unit": s["unit"], "min": self.low.get(s["id"]), "max": self.peak.get(s["id"]),
                "lo": lo, "hi": hi, "tone": _tone(s["group"], s["value"]) if s["kind"] == "temp" else "",
                "spark": list(self.hist.get(s["id"], []))[-60:]}

    def ui(self):
        self._viewed = time.time()
        with self._lock:
            found, summ = list(self.current), dict(self.summary)
        blocks = []

        tiles = []
        for area, (label, ico, warm, hot) in AREAS.items():
            s = summ.get(area)
            if not s:
                continue
            sub = _short(s["hw"]) if s["hw"] else s["name"]
            if area == "gpu" and summ.get("gpu_hotspot"):
                sub += f" · Hotspot {summ['gpu_hotspot']['value']:.0f} °C"
            pk = self.peak.get(s["id"])
            tiles.append({"label": label, "value": f"{s['value']:.0f} °C", "icon": ico, "tone": _tone(area, s["value"]),
                          "sub": f"{sub} · max {pk:.0f} °C" if pk and area != "gpu" else sub,
                          "meter": max(0, min(100, (s["value"] - 20) / (hot + 5 - 20) * 100)),
                          "spark": list(self.hist.get(s["id"], []))[-60:]})
        if tiles:
            blocks.append({"type": "status", "items": tiles})

        if "cpu" not in summ:
            has_lhm = any("librehardwaremonitor" in p.lower() for p in self.ctx.processes())
            if has_lhm:
                text = ("LibreHardwareMonitor läuft, liefert aber noch keine Werte. Starte es einmal als Administrator "
                        "(Rechtsklick → Als Administrator ausführen) und schalte unter Options → Remote Web Server → Run ein.")
                actions = [{"label": "Nochmal prüfen", "action": "rescan", "icon": "refresh", "primary": True}]
            else:
                text = ("Windows gibt die Temperatur von Prozessor, Mainboard und SSD nur an Programme mit Treiber heraus. "
                        "Installiere das kostenlose LibreHardwareMonitor – Lumen liest dann alle Sensoren mit. "
                        "Danach in LibreHardwareMonitor einschalten: Options → Start Minimized, Minimize To Tray, Run On Windows Startup "
                        "und Options → Remote Web Server → Run. Läuft bei dir HWiNFO? Dann reicht dort Settings → Shared Memory Support.")
                actions = [{"label": "LibreHardwareMonitor installieren", "action": "install_lhm", "icon": "download", "primary": True},
                           {"label": "Webseite", "action": "lhm_site", "icon": "external"},
                           {"label": "Nochmal prüfen", "action": "rescan", "icon": "refresh"}]
            blocks.append({"type": "notice", "tone": "info" if tiles else "warn",
                           "title": "Prozessor-Temperatur fehlt noch" if tiles else "Noch keine Temperaturen gefunden",
                           "text": text, "actions": actions})

        # Alle Temperaturen, nach Gerät
        temps = [s for s in found if s["kind"] == "temp"]
        by_hw: dict[str, list] = {}
        for s in temps:
            by_hw.setdefault(s["hw"] or "Sonstiges", []).append(s)
        order = {"cpu": 0, "gpu": 1, "board": 2, "ram": 3, "drive": 4, "other": 5}
        inner = []
        for hw, items in sorted(by_hw.items(), key=lambda kv: (order.get(kv[1][0]["group"], 9), kv[0])):
            grp = items[0]["group"]
            inner.append({"type": "sensors", "title": _short(hw) or hw, "icon": AREAS.get(grp, ("", "thermo"))[1],
                          "items": [self._row(s) for s in items]})
        if inner:
            blocks.append({"type": "group", "id": "all", "title": "Alle Temperaturen", "icon": "thermo", "collapsed": False,
                           "sub": f"{len(temps)} Sensoren · Quelle: {', '.join(self.reader.sources) or '–'}", "blocks": inner})

        # Lüfter
        fans = [s for s in found if s["kind"] == "fan" and s["value"] is not None]
        pcts = [s for s in found if s["kind"] == "fanpct" and s["value"] is not None]
        if fans or pcts:
            top = max([s["value"] for s in fans] + [self.peak.get(s["id"], 0) for s in fans] + [2000])
            fb = []
            if fans:
                fb.append({"type": "sensors", "title": "Drehzahl", "icon": "fan",
                           "items": [self._row(s, (0, top)) for s in fans]})
            if pcts:
                fb.append({"type": "sensors", "title": "Leistung", "icon": "gauge", "items": [self._row(s) for s in pcts]})
            spinning = sum(1 for s in fans if s["value"] > 0)
            blocks.append({"type": "group", "id": "fans", "title": "Lüfter", "icon": "fan", "collapsed": True,
                           "sub": f"{spinning} von {len(fans)} drehen" if fans else "Grafikkarte", "blocks": fb})

        # Höchstwerte beim Spielen
        log = self.ctx.get("game_log") or []
        running = [{"title": g["name"], "sub": "läuft gerade",
                    "right": " · ".join(x for x in (f"CPU max {g['cpu']:.0f} °C" if g.get("cpu") else "",
                                                    f"GPU max {g['gpu']:.0f} °C" if g.get("gpu") else "") if x) or "misst …"}
                   for g in self.games.values()]
        past = [{"title": x["name"], "sub": f"{x['minutes']} Min. gespielt",
                 "right": " · ".join(y for y in (f"CPU max {x['cpu']:.0f} °C" if x.get("cpu") else "",
                                                 f"GPU max {x['gpu']:.0f} °C" if x.get("gpu") else "") if y)} for x in log]
        blocks.append({"type": "group", "id": "games", "title": "Höchstwerte beim Spielen", "icon": "gamepad", "collapsed": not (running or past),
                       "sub": "Lumen merkt sich, wie heiß es in deinen letzten Spielen wurde",
                       "blocks": [{"type": "list", "items": running + past}] if running or past else
                       [{"type": "text", "text": "Starte ein Spiel – danach steht hier, wie heiß Prozessor und Grafikkarte wurden."}]})

        # Warnungen & Einstellungen
        st = [{"type": "toggle", "key": "alerts", "label": "Bei Hitze warnen", "value": bool(self.ctx.get("alerts", True)),
               "hint": "Windows-Benachrichtigung, höchstens alle 10 Minuten."},
              {"type": "select", "key": "alert_when", "label": "Wann warnen", "value": self.ctx.get("alert_when", "game"),
               "options": [{"value": "game", "label": "Nur beim Spielen"}, {"value": "always", "label": "Immer"}]},
              {"type": "number", "key": "cpu_limit", "label": "Prozessor heißer als", "value": self.ctx.get("cpu_limit", 90), "min": 50, "max": 110, "unit": "°C"},
              {"type": "number", "key": "gpu_limit", "label": "Grafikkarte heißer als", "value": self.ctx.get("gpu_limit", 85), "min": 50, "max": 110, "unit": "°C"},
              {"type": "select", "key": "mode", "label": "Quelle", "value": self.ctx.get("mode", "auto"),
               "options": [{"value": "auto", "label": "Automatisch"}, {"value": "lhm", "label": "LibreHardwareMonitor"},
                           {"value": "hwinfo", "label": "HWiNFO"}, {"value": "gpu", "label": "Nur Grafikkarte"}]},
              {"type": "select", "key": "idle_interval", "label": "Messen im Hintergrund alle", "value": str(self.ctx.get("idle_interval", 10)),
               "hint": "Solange diese Seite offen ist oder ein Spiel läuft, misst Lumen alle 2 Sekunden.",
               "options": [{"value": "5", "label": "5 Sekunden"}, {"value": "10", "label": "10 Sekunden"}, {"value": "30", "label": "30 Sekunden"}]}]
        if self.reader.errors and not found:
            st.append({"type": "text", "tone": "muted", "text": "Letzte Fehler: " + " · ".join(f"{k}: {v}" for k, v in self.reader.errors.items())})
        blocks.append({"type": "group", "id": "settings", "title": "Warnungen & Einstellungen", "icon": "gear", "collapsed": True,
                       "sub": f"Warnung ab CPU {self.ctx.get('cpu_limit', 90)} °C / GPU {self.ctx.get('gpu_limit', 85)} °C"
                              if self.ctx.get("alerts", True) else "Warnungen aus", "blocks": st})
        return blocks

    # ------------------------------------------------------------------ Aktionen
    def action(self, name, payload):
        if name == "set" and isinstance(payload, dict):
            key, value = payload.get("key"), payload.get("value")
            if key == "alerts":
                self.ctx.set(key, bool(value))
            elif key in ("alert_when", "mode") and isinstance(value, str):
                self.ctx.set(key, value)
                if key == "mode":
                    threading.Thread(target=self.poll, daemon=True).start()
            elif key in ("cpu_limit", "gpu_limit", "idle_interval"):
                try:
                    self.ctx.set(key, max(2, min(120, int(float(value)))))
                except (TypeError, ValueError):
                    pass
            return {}
        if name == "rescan":
            self.reader._nvidia_ok = True
            self.poll()
            return {"toast": f"Quelle: {', '.join(self.reader.sources) or 'nichts gefunden'}"}
        if name == "install_lhm":
            self.ctx.spawn(f'start "LibreHardwareMonitor wird installiert" cmd /k "winget install -e --id {LHM_WINGET} '
                           '--accept-source-agreements --accept-package-agreements && echo. && echo Fertig - LibreHardwareMonitor im Startmenue '
                           'starten, dann Options - Remote Web Server - Run einschalten. || echo Das hat nicht geklappt - bitte ueber die Webseite installieren."')
            return {"toast": "Installation gestartet – folge dem Fenster"}
        if name == "lhm_site":
            self.ctx.open_url("https://github.com/LibreHardwareMonitor/LibreHardwareMonitor/releases")
            return {}
        return {"error": f"Unbekannte Aktion: {name}"}


def create(ctx):
    return TempsPlugin(ctx)
