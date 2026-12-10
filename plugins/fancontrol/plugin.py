"""Lüftersteuerung für Lumen.

Lumen steuert die Lüfter nicht selbst (dafür bräuchte es einen Kernel-Treiber und Admin-Rechte),
sondern arbeitet mit dem kostenlosen „Fan Control“ (https://getfancontrol.com) zusammen:

* Profile: Beim Spielen schaltet Lumen auf dein Spiel-Profil, danach zurück auf Normal
  (Fan Control:  FanControl.exe -c <profil.json>). Pro Spiel ist ein eigenes Profil möglich.
* Sensor-Datei: Lumen schreibt zusätzlich eine kleine Datei (0 = normal, sonst dein Boost-Wert),
  die Fan Control als „File“-Sensor lesen kann – ganz ohne Profilwechsel.
* Temperaturen: Grafikkarte über nvidia-smi (NVIDIA), optional alles über LibreHardwareMonitor.
"""
from __future__ import annotations

import json
import os
import threading
import time
from pathlib import Path

LHM_URL = "http://localhost:8085/data.json"


def _shell_open(exe: str, params: str, cwd: str) -> bool:
    """Startet ein Programm über die Windows-Shell – fragt bei Bedarf selbst nach Admin-Rechten."""
    try:
        import ctypes
        r = ctypes.windll.shell32.ShellExecuteW(None, "open", exe, params, cwd, 7)  # 7 = minimiert, ohne Fokus
        return r > 32
    except Exception:  # noqa: BLE001
        return False


class FanPlugin:
    def __init__(self, ctx):
        self.ctx = ctx
        self._timer: threading.Timer | None = None
        self._gpu_cache = (0.0, None)
        self._lhm_cache = (0.0, None)
        self._exe_cache = (0.0, None)
        self._alerted: set[str] = set()
        self.active = None  # zuletzt von Lumen gesetztes Profil (Dateiname)
        self.reason = ""
        self._write_sensor(0)

    # ------------------------------------------------------------------ Fan Control finden
    def _candidates(self):
        env = os.environ.get
        roots = [env("ProgramFiles", r"C:\Program Files"), env("ProgramFiles(x86)", r"C:\Program Files (x86)"),
                 os.path.join(env("LOCALAPPDATA", ""), "Programs")]
        for r in roots:
            for name in ("FanControl", "Fan Control"):
                yield Path(r) / name / "FanControl.exe"
        yield Path.home() / "scoop" / "apps" / "fancontrol" / "current" / "FanControl.exe"
        yield Path(r"C:\FanControl\FanControl.exe")
        yield Path(r"C:\Tools\FanControl\FanControl.exe")
        winget = Path(env("LOCALAPPDATA", "")) / "Microsoft" / "WinGet" / "Packages"
        if winget.is_dir():
            yield from winget.glob("Rem0o.FanControl*/**/FanControl.exe")
        try:
            import winreg
            for hive, base in ((winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"),
                               (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Uninstall"),
                               (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall")):
                try:
                    with winreg.OpenKey(hive, base) as k:
                        for i in range(winreg.QueryInfoKey(k)[0]):
                            try:
                                with winreg.OpenKey(k, winreg.EnumKey(k, i)) as sub:
                                    name = winreg.QueryValueEx(sub, "DisplayName")[0]
                                    if "fan control" in str(name).lower() or "fancontrol" in str(name).lower():
                                        loc = winreg.QueryValueEx(sub, "InstallLocation")[0]
                                        if loc:
                                            yield Path(loc) / "FanControl.exe"
                            except OSError:
                                continue
                except OSError:
                    continue
        except ImportError:
            pass

    def running_exe(self):
        for p in self.ctx.processes():
            if p.lower().endswith("\\fancontrol.exe"):
                return p
        return None

    def exe(self):
        t, cached = self._exe_cache
        if cached and time.time() - t < 20 and Path(cached).is_file():
            return cached
        found = self.running_exe() or self.ctx.get("exe")
        if not (found and Path(found).is_file()):
            found = next((str(c) for c in self._candidates() if c.is_file()), None)
        if found:
            self.ctx.set("exe", found)
        self._exe_cache = (time.time(), found)
        return found

    def config_dir(self):
        exe = self.exe()
        return Path(exe).parent / "Configurations" if exe else None

    def configs(self):
        d = self.config_dir()
        out = {}
        if d and d.is_dir():
            for f in sorted(d.glob("*.json"), key=lambda p: p.name.lower()):
                low = f.name.lower()
                if low.startswith(("cache", "~")) or "backup" in low:
                    continue
                out[str(f)] = "Standard (deine aktuelle Konfiguration)" if low == "userconfig.json" else f.stem
        for extra in (self.ctx.get("normal"), self.ctx.get("game")):
            if extra and Path(extra).is_file():
                out.setdefault(extra, Path(extra).stem)
        return out

    # ------------------------------------------------------------------ Umschalten
    def apply(self, cfg: str | None, reason: str = "") -> bool:
        if not cfg:
            return False
        exe = self.exe()
        if not exe:
            self.ctx.toast("Fan Control wurde nicht gefunden", "alert")
            return False
        if not Path(cfg).is_file():
            self.ctx.toast(f"Profil fehlt: {Path(cfg).name}", "alert")
            return False
        running = bool(self.running_exe())
        params = f'-c "{cfg}"' + ("" if running else " -m")
        ok = _shell_open(exe, params, str(Path(exe).parent))
        if ok:
            self.active, self.reason = Path(cfg).stem, reason
            self.ctx.set("last_profile", cfg)
        else:
            self.ctx.toast("Fan Control konnte nicht umgeschaltet werden", "alert")
        return ok

    def _write_sensor(self, value):
        try:
            path = Path(os.environ.get("APPDATA") or Path.home()) / "Lumen" / "fancontrol_sensor.txt"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(str(int(value)), "utf-8")
            self.sensor_path = str(path)
        except OSError:
            self.sensor_path = ""

    def _profile_for(self, game) -> str | None:
        per_game = self.ctx.get("per_game") or {}
        return per_game.get(game["id"]) or self.ctx.get("game")

    # ------------------------------------------------------------------ Lumen-Ereignisse
    def on_game_start(self, game):
        if self._timer:
            self._timer.cancel()
            self._timer = None
        self._alerted.discard(game["id"])
        if self.ctx.get("sensor", False):
            self._write_sensor(self.ctx.get("boost", 100))
        if self.ctx.get("auto", True):
            cfg = self._profile_for(game)
            if cfg and self.apply(cfg, game.get("name") or ""):
                self.ctx.toast(f"Lüfter: {Path(cfg).stem} für {game.get('name')}", "gauge")

    def on_game_stop(self, game, still_running):
        if still_running:
            first = next(iter(still_running.values()))
            if self.ctx.get("auto", True):
                self.apply(self._profile_for(first), first.get("name") or "")
            return
        delay = max(0, int(self.ctx.get("delay", 30) or 0))

        def back():
            self._timer = None
            if self.ctx.running_games():
                return
            self._write_sensor(0)
            if self.ctx.get("auto", True) and self.ctx.get("normal"):
                self.apply(self.ctx.get("normal"), "")
            self.ctx.refresh()
        self._timer = threading.Timer(delay, back)
        self._timer.daemon = True
        self._timer.start()

    def stop(self):
        if self._timer:
            self._timer.cancel()
        self._write_sensor(0)

    # ------------------------------------------------------------------ Sensoren
    def gpu(self):
        t, cached = self._gpu_cache
        if time.time() - t < 2.5:
            return cached
        data = None
        try:
            r = self.ctx.run(["nvidia-smi", "--query-gpu=name,temperature.gpu,fan.speed,utilization.gpu,power.draw",
                              "--format=csv,noheader,nounits"], timeout=4)
            if r.returncode == 0 and r.stdout.strip():
                parts = [x.strip() for x in r.stdout.strip().splitlines()[0].split(",")]
                num = lambda x: float(x) if x.replace(".", "", 1).isdigit() else None  # noqa: E731
                data = {"name": parts[0], "temp": num(parts[1]), "fan": num(parts[2]),
                        "load": num(parts[3]), "power": num(parts[4]) if len(parts) > 4 else None}
        except Exception:  # noqa: BLE001  (keine NVIDIA-Karte / Treiber ohne nvidia-smi)
            data = None
        self._gpu_cache = (time.time(), data)
        return data

    def lhm(self):
        if not self.ctx.get("lhm", False):
            return None
        t, cached = self._lhm_cache
        if time.time() - t < 2.5:
            return cached
        result = None
        try:
            tree = self.ctx.http_json(self.ctx.get("lhm_url") or LHM_URL, timeout=2)
            temps, fans = [], []

            def walk(node, path):
                text = str(node.get("Text") or "")
                val = str(node.get("Value") or "")
                kids = node.get("Children") or []
                if not kids and val:
                    group = path[-1] if path else ""
                    if group == "Temperatures" and "°C" in val:
                        temps.append((path[-2] if len(path) > 1 else "", text, val))
                    elif group == "Fans" and "RPM" in val:
                        fans.append((text, val))
                for k in kids:
                    walk(k, path + [text])
            walk(tree, [])
            cpu = next((v for hw, t, v in temps if any(k in t for k in ("CPU Package", "Tctl", "Tdie", "Core Average"))), None)
            result = {"cpu": cpu, "fans": fans[:8]}
        except Exception:  # noqa: BLE001
            result = {"error": True}
        self._lhm_cache = (time.time(), result)
        return result

    def shared(self):
        """Messwerte des Plugins „Temperaturen“ (falls installiert): …\\Lumen\\sensors.json, höchstens 20 s alt."""
        try:
            f = Path(self.ctx.data_dir).parents[2] / "sensors.json"
            data = json.loads(f.read_text("utf-8"))
        except (OSError, ValueError, IndexError):
            return None
        return data if time.time() - float(data.get("at") or 0) < 20 else None

    def _check_alert(self, gpu):
        limit = self.ctx.get("alert")
        if not limit or not gpu or gpu.get("temp") is None:
            return
        for g in self.ctx.running_games():
            if gpu["temp"] >= float(limit) and g["id"] not in self._alerted:
                self._alerted.add(g["id"])
                self.ctx.notify("Grafikkarte wird heiß", f"{gpu['temp']:.0f} °C während {g['name']}")

    # ------------------------------------------------------------------ Oberfläche
    def ui(self):
        exe = self.exe()
        running = self.running_exe()
        games = self.ctx.running_games()
        gpu = self.gpu()
        self._check_alert(gpu)
        lhm = self.lhm()
        blocks = []

        stats = [{"label": "Fan Control", "value": "läuft" if running else ("bereit" if exe else "nicht gefunden"),
                  "tone": "ok" if running else ("muted" if exe else "bad"), "icon": "fan"},
                 {"label": "Aktives Profil", "value": self.active or "–", "sub": f"für {self.reason}" if self.reason else
                  ("von Lumen gesetzt" if self.active else "noch nicht umgeschaltet"), "icon": "layers"},
                 {"label": "Gerade im Spiel", "value": games[0]["name"] if games else "–",
                  "sub": f"+{len(games) - 1} weitere" if len(games) > 1 else ("Lumen erkennt das automatisch" if not games else ""),
                  "tone": "ok" if games else "muted", "icon": "gamepad"}]
        if gpu:
            t = gpu.get("temp")
            stats.append({"label": "Grafikkarte", "value": f"{t:.0f} °C" if t is not None else "–",
                          "sub": " · ".join(x for x in (f"Lüfter {gpu['fan']:.0f} %" if gpu.get("fan") is not None else "",
                                                       f"Last {gpu['load']:.0f} %" if gpu.get("load") is not None else "") if x),
                          "tone": "bad" if (t or 0) >= 83 else "warn" if (t or 0) >= 75 else "ok", "icon": "thermo",
                          "meter": min(100, max(0, ((t or 0) - 30) / 60 * 100))})
        shared = self.shared()
        summ = (shared or {}).get("summary") or {}
        if not gpu and summ.get("gpu"):
            t = summ["gpu"]["value"]
            stats.append({"label": "Grafikkarte", "value": f"{t:.0f} °C", "icon": "thermo", "spark": summ["gpu"].get("spark"),
                          "tone": "bad" if t >= 83 else "warn" if t >= 75 else "ok", "meter": min(100, max(0, (t - 30) / 60 * 100))})
        elif gpu and summ.get("gpu"):
            stats[-1]["spark"] = summ["gpu"].get("spark")
        if summ.get("cpu"):
            t = summ["cpu"]["value"]
            stats.append({"label": "Prozessor", "value": f"{t:.0f} °C", "icon": "cpu", "spark": summ["cpu"].get("spark"),
                          "sub": f"max {summ['cpu']['max']:.0f} °C" if summ["cpu"].get("max") else "",
                          "tone": "bad" if t >= 90 else "warn" if t >= 80 else "ok", "meter": min(100, max(0, (t - 30) / 65 * 100))})
        elif lhm and lhm.get("cpu"):
            stats.append({"label": "Prozessor", "value": lhm["cpu"].replace(" ", " "), "icon": "cpu"})
        blocks.append({"type": "status", "items": stats})

        if not exe:
            blocks.append({"type": "notice", "tone": "warn", "title": "Fan Control fehlt noch",
                           "text": "Die Lüfter steuert das kostenlose Programm „Fan Control“. Einmal installieren und dort deine Lüfterkurven einrichten "
                                   "(z. B. ein Profil „Leise“ und eines „Spielen“) – Lumen schaltet dann automatisch um.",
                           "actions": [{"label": "Jetzt installieren", "action": "install", "primary": True, "icon": "download"},
                                       {"label": "Webseite", "action": "website", "icon": "external"},
                                       {"label": "FanControl.exe auswählen …", "action": "pick_exe", "icon": "folder"}]})
            return blocks

        cfgs = self.configs()
        options = [{"value": "", "label": "– nicht umschalten –"}] + [{"value": k, "label": v} for k, v in cfgs.items()]
        if len(cfgs) == 1:
            blocks.append({"type": "notice", "tone": "info", "title": "Du hast erst eine Konfiguration",
                           "text": "Für das automatische Umschalten brauchst du in Fan Control ein zweites Profil: Lüfterkurven fürs Spielen "
                                   "einstellen und über das Menü (☰) → „Konfiguration speichern unter …“ z. B. als „Spielen“ speichern. "
                                   "Danach unten „Profil beim Spielen“ wählen. Alternativ ohne zweites Profil: „Erweitert → Sensor-Datei“.",
                           "actions": [{"label": "Fan Control öffnen", "action": "open_fc", "icon": "external", "primary": True}]})
        if not cfgs:
            blocks.append({"type": "notice", "tone": "info", "title": "Noch keine Profile",
                           "text": "Lege in Fan Control zwei Konfigurationen an (Menü → Konfiguration speichern unter …), z. B. „Leise“ und „Spielen“. "
                                   "Danach tauchen sie hier auf.",
                           "actions": [{"label": "Fan Control öffnen", "action": "open_fc", "icon": "external", "primary": True},
                                       {"label": "Profil-Datei auswählen …", "action": "pick_cfg", "icon": "folder"}]})

        blocks.append({"type": "toggle", "key": "auto", "label": "Beim Spielen automatisch umschalten", "value": bool(self.ctx.get("auto", True)),
                       "hint": "Lumen erkennt laufende Spiele aus deiner Bibliothek – egal ob über Lumen oder direkt gestartet."})
        blocks.append({"type": "select", "key": "normal", "label": "Profil normal", "value": self.ctx.get("normal") or "", "options": options})
        blocks.append({"type": "select", "key": "game", "label": "Profil beim Spielen", "value": self.ctx.get("game") or "", "options": options})
        blocks.append({"type": "buttons", "items": [
            {"label": "Normal jetzt", "action": "apply", "payload": "normal", "icon": "moon"},
            {"label": "Spielen jetzt", "action": "apply", "payload": "game", "icon": "bolt", "primary": True}]})

        # Temperaturen & Lüfter (aus dem Plugin „Temperaturen“)
        if shared:
            sens = shared.get("sensors") or []
            names = {"cpu": "Prozessor", "gpu": "Grafikkarte", "board": "Mainboard", "drive": "SSD"}
            tones = {"cpu": (80, 90), "gpu": (75, 85), "board": (60, 75), "drive": (55, 70)}
            rows = []
            for key, label in names.items():
                x = summ.get(key)
                if x:
                    warm, hot = tones[key]
                    rows.append({"name": label, "value": x["value"], "unit": "°C", "max": x.get("max"), "lo": 20, "hi": 100,
                                 "tone": "bad" if x["value"] >= hot else "warn" if x["value"] >= warm else "ok", "spark": x.get("spark") or []})
            fans = [x for x in sens if x.get("kind") == "fan" and x.get("value") is not None]
            pcts = [x for x in sens if x.get("kind") == "fanpct" and x.get("value") is not None]
            top = max([x["value"] for x in fans] + [2000])
            inner = [{"type": "sensors", "title": "Temperaturen", "icon": "thermo", "items": rows}] if rows else []
            if fans:
                inner.append({"type": "sensors", "title": "Lüfter-Drehzahl", "icon": "fan",
                              "items": [{"name": x["name"], "value": x["value"], "unit": "RPM", "lo": 0, "hi": top, "max": x.get("max")} for x in fans]})
            if pcts:
                inner.append({"type": "sensors", "title": "Lüfter-Leistung", "icon": "gauge",
                              "items": [{"name": x["name"], "value": x["value"], "unit": "%", "lo": 0, "hi": 100} for x in pcts]})
            if not summ.get("cpu"):
                inner.append({"type": "text", "tone": "muted", "text": "Für Prozessor- und Mainboard-Temperaturen im Plugin „Temperaturen“ LibreHardwareMonitor einrichten."})
            spinning = sum(1 for x in fans if x["value"] > 0)
            blocks.append({"type": "group", "id": "temps", "title": "Temperaturen & Lüfter", "icon": "thermo", "collapsed": False,
                           "sub": " · ".join(x for x in (f"CPU {summ['cpu']['value']:.0f} °C" if summ.get("cpu") else "",
                                                       f"GPU {summ['gpu']['value']:.0f} °C" if summ.get("gpu") else "",
                                                       f"{spinning}/{len(fans)} Lüfter drehen" if fans else "") if x),
                           "blocks": inner})
        else:
            blocks.append({"type": "notice", "tone": "info", "title": "Tipp: Alle Temperaturen hier sehen",
                           "text": "Installiere unter Plugins zusätzlich „Temperaturen“. Dann zeigt die Lüftersteuerung hier Prozessor, Mainboard, "
                                   "SSD und alle Lüfterdrehzahlen live mit Verlauf an."})

        # Profile pro Spiel
        per_game = self.ctx.get("per_game") or {}
        names = {g["id"]: g["name"] for g in self.ctx.games()}
        inner = []
        if per_game:
            inner.append({"type": "list", "items": [
                {"title": names.get(gid, gid), "sub": Path(cfg).stem, "action": "remove_game", "payload": gid, "actionLabel": "Entfernen"}
                for gid, cfg in per_game.items()]})
        inner.append({"type": "pair", "action": "add_game", "label": "Hinzufügen",
                      "fields": [{"key": "game", "placeholder": "Spiel wählen …",
                                  "options": [{"value": g["id"], "label": g["name"]} for g in self.ctx.games() if g["id"] not in per_game]},
                                 {"key": "cfg", "placeholder": "Profil …", "options": options[1:]}]})
        blocks.append({"type": "group", "id": "pergame", "title": "Eigenes Profil pro Spiel", "icon": "gamepad", "collapsed": True,
                       "sub": f"{len(per_game)} Spiel{'e' if len(per_game) != 1 else ''} eingerichtet" if per_game else "z. B. Vollgas für Cyberpunk, leise für Stardew Valley",
                       "blocks": inner})

        # Erweitert
        adv = [{"type": "number", "key": "delay", "label": "Zurückschalten nach", "value": int(self.ctx.get("delay", 30)),
                "min": 0, "max": 600, "step": 10, "unit": "Sek.", "hint": "Hält die Lüfter nach dem Spiel noch kurz oben, bis alles abgekühlt ist."},
               {"type": "number", "key": "alert", "label": "Warnen, wenn die Grafikkarte heißer wird als", "value": self.ctx.get("alert") or 0,
                "min": 0, "max": 100, "step": 1, "unit": "°C", "hint": "0 = aus. Windows-Benachrichtigung einmal pro Spiel." if gpu else
                "Braucht eine NVIDIA-Grafikkarte (nvidia-smi) – bei dir nicht gefunden."},
               {"type": "toggle", "key": "sensor", "label": "Sensor-Datei für Fan Control schreiben", "value": bool(self.ctx.get("sensor", False)),
                "hint": f"Ohne Profilwechsel: In Fan Control unter „+ → File“ diese Datei als Sensor wählen: {getattr(self, 'sensor_path', '')} "
                        "(0 = normal, beim Spielen dein Boost-Wert). Mit „Mix → Max“ mit deiner Kurve kombinieren."}]
        if self.ctx.get("sensor", False):
            adv.append({"type": "number", "key": "boost", "label": "Boost-Wert beim Spielen", "value": int(self.ctx.get("boost", 100)),
                        "min": 1, "max": 100, "step": 5, "unit": ""})
        adv.append({"type": "toggle", "key": "lhm", "label": "Temperaturen aus LibreHardwareMonitor", "value": bool(self.ctx.get("lhm", False)),
                    "hint": "Zeigt CPU-Temperatur und alle Lüfter. In LibreHardwareMonitor „Options → Remote Web Server → Run“ einschalten."})
        if lhm and lhm.get("error"):
            adv.append({"type": "text", "tone": "bad", "text": "LibreHardwareMonitor antwortet nicht auf localhost:8085 – läuft der Web-Server?"})
        elif lhm and lhm.get("fans"):
            adv.append({"type": "list", "items": [{"title": n, "right": v} for n, v in lhm["fans"]]})
        adv.append({"type": "buttons", "items": [{"label": "Fan Control öffnen", "action": "open_fc", "icon": "external"},
                                                 {"label": "Profil-Ordner", "action": "open_dir", "icon": "folder"}]})
        blocks.append({"type": "group", "id": "advanced", "title": "Erweitert", "icon": "gear", "collapsed": True,
                       "sub": "Verzögerung, Hitze-Warnung, Sensor-Datei, LibreHardwareMonitor", "blocks": adv})
        return blocks

    # ------------------------------------------------------------------ Aktionen
    def action(self, name, payload):
        payload = payload if isinstance(payload, (dict, str, int, float)) or payload is None else None
        if name == "set" and isinstance(payload, dict):
            key, value = payload.get("key"), payload.get("value")
            if key in ("auto", "sensor", "lhm"):
                self.ctx.set(key, bool(value))
                if key == "sensor":
                    self._write_sensor(self.ctx.get("boost", 100) if value and self.ctx.running_games() else 0)
            elif key in ("normal", "game"):
                self.ctx.set(key, str(value or "") or None)
            elif key in ("delay", "alert", "boost"):
                try:
                    self.ctx.set(key, max(0, min(600, int(float(value or 0)))))
                except ValueError:
                    pass
            return {}
        if name == "apply":
            which = payload if payload in ("normal", "game") else "normal"
            cfg = self.ctx.get(which)
            if not cfg:
                return {"error": "Bitte zuerst ein Profil auswählen."}
            self.apply(cfg, "manuell")
            return {"toast": f"Profil „{Path(cfg).stem}“ aktiv"}
        if name == "add_game" and isinstance(payload, dict) and payload.get("game") and payload.get("cfg"):
            per_game = dict(self.ctx.get("per_game") or {})
            per_game[str(payload["game"])] = str(payload["cfg"])
            self.ctx.set("per_game", per_game)
            return {}
        if name == "remove_game":
            per_game = dict(self.ctx.get("per_game") or {})
            per_game.pop(str(payload), None)
            self.ctx.set("per_game", per_game)
            return {}
        if name == "install":
            self.ctx.spawn('start "Fan Control wird installiert" cmd /k "winget install -e --id Rem0o.FanControl '
                           '--accept-source-agreements --accept-package-agreements && echo. && echo Fertig - Fan Control starten und Lumen neu oeffnen. '
                           '|| echo Das hat nicht geklappt - bitte ueber die Webseite installieren."')
            self._exe_cache = (0.0, None)
            return {"toast": "Installation gestartet – folge dem Fenster"}
        if name == "website":
            self.ctx.open_url("https://getfancontrol.com")
            return {}
        if name == "pick_exe":
            p = self.ctx.pick_file("FanControl.exe", "FanControl.exe")
            if p:
                self.ctx.set("exe", p)
                self._exe_cache = (0.0, None)
            return {}
        if name == "pick_cfg":
            p = self.ctx.pick_file("Fan-Control-Profil", "*.json", self.config_dir())
            if p:
                key = "normal" if not self.ctx.get("normal") else "game"
                self.ctx.set(key, p)
            return {}
        if name == "open_fc":
            exe = self.exe()
            if exe:
                _shell_open(exe, "", str(Path(exe).parent))
            return {}
        if name == "open_dir":
            d = self.config_dir()
            if d:
                d.mkdir(exist_ok=True)
                os.startfile(str(d))  # noqa: S606
            return {}
        return {"error": f"Unbekannte Aktion: {name}"}


def create(ctx):
    return FanPlugin(ctx)
