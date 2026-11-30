"""RGB-Beleuchtung für Lumen – über OpenRGB (https://openrgb.org).

OpenRGB erkennt die Beleuchtung von Mainboard, Grafikkarte, RAM, Lüftern/ARGB-Hubs und vielen Geräten
und stellt einen kleinen Netzwerk-Server bereit (SDK-Server, Port 6742). Lumen verbindet sich damit,
berechnet Farben und Effekte selbst und schickt sie an alle Geräte – ohne Hersteller-Software.

Protokoll: OpenRGB SDK, Version 0 (wird von jeder OpenRGB-Version verstanden).
"""
from __future__ import annotations

import math
import os
import random
import socket
import struct
import threading
import time
from pathlib import Path

HOST, PORT = "127.0.0.1", 6742
PKT_COUNT, PKT_DATA, PKT_NAME, PKT_LIST_UPDATED, PKT_RESIZE, PKT_UPDATE_LEDS, PKT_CUSTOM_MODE = 0, 1, 50, 100, 1000, 1050, 1100

# id, Name, Beschreibung, Farben, Effekt, Tempo (0..1)
PRESETS = [
    ("vicecity", "Vice City", "GTA-6-Look: Sonnenuntergang über Miami", ["#ff2d95", "#ff7a3d", "#b03bff", "#2de2e6"], "wave", 0.35),
    ("neon", "Neon Nights", "Pink und Cyan wie Leuchtreklame", ["#ff00a8", "#00e5ff"], "wave", 0.5),
    ("nightcity", "Night City", "Cyberpunk-Gelb, Cyan und Rot", ["#fcee0a", "#00f0ff", "#ff003c"], "cycle", 0.45),
    ("arktis", "Arktis", "Weiß und Eisblau – passt zu hellen Setups", ["#ffffff", "#bfe9ff"], "gradient", 0.2),
    ("lumen", "Lumen", "Die Lumen-Farben Lila und Blau", ["#8b7bff", "#5ad1ff"], "wave", 0.3),
    ("matrix", "Matrix", "Grüner Code-Regen", ["#00ff41", "#003b00"], "wave", 0.8),
    ("feuer", "Lagerfeuer", "Flackerndes Rot, Orange, Gelb", ["#ff2a00", "#ff8a00", "#ffcc33"], "fire", 0.6),
    ("ozean", "Ozean", "Tiefblau bis Türkis in Wellen", ["#0033ff", "#00a2ff", "#00ffd5"], "wave", 0.3),
    ("sunset", "Sunset Drive", "Synthwave: Lila, Pink, Orange", ["#5b2cff", "#ff2e97", "#ffb03a"], "breathe", 0.35),
    ("rainbow", "Regenbogen", "Alle Farben, fließend", [], "rainbow", 0.4),
    ("weiss", "Reinweiß", "Neutral helles Weiß", ["#ffffff"], "static", 0.0),
    ("temp", "Temperatur", "Farbe folgt der Grafikkarte: grün → gelb → rot", ["#00ff6a", "#ffd000", "#ff1e1e"], "temp", 0.0),
    ("off", "Aus", "Alle Lichter aus", ["#000000"], "static", 0.0),
]
PRESET = {p[0]: p for p in PRESETS}
EFFECTS = [("static", "Statisch (eine Farbe)"), ("gradient", "Verlauf"), ("wave", "Welle"), ("cycle", "Farbwechsel"),
           ("breathe", "Atmen"), ("fire", "Flackern"), ("rainbow", "Regenbogen"), ("temp", "Temperatur (GPU)")]
ANIMATED = {"wave", "cycle", "breathe", "fire", "rainbow", "temp"}
# Spiele, die automatisch eine passende Vorlage bekommen (Option „Passend zum Spiel“)
GAME_HINTS = [("grand theft auto", "vicecity"), ("gta", "vicecity"), ("cyberpunk", "nightcity"), ("minecraft", "matrix"),
              ("forza", "sunset"), ("subnautica", "ozean"), ("sea of thieves", "ozean"), ("doom", "feuer"),
              ("diablo", "feuer"), ("elden ring", "feuer"), ("hades", "feuer"), ("frostpunk", "arktis"), ("skyrim", "arktis")]


def hex_rgb(h: str):
    h = (h or "#000000").lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    try:
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    except ValueError:
        return (0, 0, 0)


def hsv(h, s=1.0, v=1.0):
    i = int(h * 6) % 6
    f = h * 6 - int(h * 6)
    p, q, t = v * (1 - s), v * (1 - f * s), v * (1 - (1 - f) * s)
    return [(v, t, p), (q, v, p), (p, v, t), (p, q, v), (t, p, v), (v, p, q)][i]


def mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def palette_at(cols, x):
    """Farbe an Position x (0..1, zyklisch) eines geschlossenen Verlaufs."""
    if not cols:
        return (0, 0, 0)
    if len(cols) == 1:
        return cols[0]
    x = (x % 1.0) * len(cols)
    i = int(x)
    return mix(cols[i % len(cols)], cols[(i + 1) % len(cols)], x - i)


def palette_linear(cols, x):
    if len(cols) <= 1:
        return cols[0] if cols else (0, 0, 0)
    x = min(max(x, 0.0), 1.0) * (len(cols) - 1)
    i = min(int(x), len(cols) - 2)
    return mix(cols[i], cols[i + 1], x - i)


# --------------------------------------------------------------------------- OpenRGB-Client (nur Standardbibliothek)
class OpenRGBError(Exception):
    pass


class Device:
    def __init__(self, idx, name, kind, leds, zones=None):
        self.idx, self.name, self.kind, self.leds = idx, name, kind, leds
        self.zones = zones or []  # [{"idx", "name", "min", "max", "count"}]

    @property
    def resizable(self):
        return [z for z in self.zones if z["max"] > z["min"]]


DEVICE_TYPES = {0: "Mainboard", 1: "RAM", 2: "Grafikkarte", 3: "Kühler", 4: "LED-Streifen", 5: "Tastatur", 6: "Maus",
                7: "Mauspad", 8: "Headset", 9: "Headset-Ständer", 10: "Gamepad", 11: "Licht", 12: "Lautsprecher",
                13: "Virtuell", 14: "Speicher", 15: "Gehäuse", 16: "Mikrofon", 17: "Zubehör", 18: "Tastenfeld"}


class OpenRGB:
    def __init__(self, host=HOST, port=PORT):
        self.host, self.port = host, port
        self.sock: socket.socket | None = None
        self.lock = threading.Lock()
        self.list_changed = False

    def connect(self):
        self.close()
        s = socket.create_connection((self.host, self.port), timeout=1.5)
        s.settimeout(3)
        self.sock = s
        name = b"Lumen\x00"
        self._send(0, PKT_NAME, name)

    def close(self):
        if self.sock:
            try:
                self.sock.close()
            except OSError:
                pass
        self.sock = None

    def _send(self, dev, pid, data=b""):
        if not self.sock:
            raise OpenRGBError("nicht verbunden")
        self.sock.sendall(b"ORGB" + struct.pack("<III", dev, pid, len(data)) + data)

    def _recv_exact(self, n):
        buf = b""
        while len(buf) < n:
            chunk = self.sock.recv(n - len(buf))
            if not chunk:
                raise OpenRGBError("Verbindung getrennt")
            buf += chunk
        return buf

    def _request(self, dev, pid, data=b""):
        with self.lock:
            self._send(dev, pid, data)
            while True:
                head = self._recv_exact(16)
                if head[:4] != b"ORGB":
                    raise OpenRGBError("unerwartete Antwort")
                rdev, rpid, size = struct.unpack("<III", head[4:])
                body = self._recv_exact(size) if size else b""
                if rpid == pid:
                    return body
                if rpid == PKT_LIST_UPDATED:
                    self.list_changed = True
                # andere Meldungen (z. B. „Geräteliste geändert“) überspringen

    def devices(self) -> list[Device]:
        count = struct.unpack("<I", self._request(0, PKT_COUNT)[:4])[0]
        out = []
        for i in range(count):
            data = self._request(i, PKT_DATA)
            name, kind, leds, zones = parse_controller(data)
            out.append(Device(i, name, DEVICE_TYPES.get(kind, "Gerät"), leds, zones))
        return out

    def count(self):
        return struct.unpack("<I", self._request(0, PKT_COUNT)[:4])[0]

    def resize_zone(self, dev, zone, size):
        with self.lock:
            self._send(dev, PKT_RESIZE, struct.pack("<ii", int(zone), int(size)))

    def custom_mode(self, dev):
        with self.lock:
            self._send(dev, PKT_CUSTOM_MODE)

    def set_leds(self, dev, colors):
        n = len(colors)
        body = struct.pack("<H", n) + b"".join(struct.pack("BBBB", int(r), int(g), int(b), 0) for r, g, b in colors)
        with self.lock:
            self._send(dev, PKT_UPDATE_LEDS, struct.pack("<I", len(body) + 4) + body)


def _leds_from_tail(data):
    """Rückfall: Die Farbliste steht immer am Ende (num_colors + 4 Byte je LED)."""
    for n in range(1, min(4096, (len(data) - 6) // 4) + 1):
        pos = len(data) - 4 * n - 2
        if pos >= 4 and struct.unpack_from("<H", data, pos)[0] == n:
            return n
    return 0


def parse_controller(data: bytes):
    """Liest Name, Typ und LED-Anzahl aus einem Controller-Datenblock (Protokoll 0)."""
    o = 4  # data_size
    kind = struct.unpack_from("<i", data, o)[0]
    o += 4

    def string():
        nonlocal o
        n = struct.unpack_from("<H", data, o)[0]
        o += 2
        s = data[o:o + n].split(b"\x00", 1)[0].decode("utf-8", "replace")
        o += n
        return s
    try:
        name = string()
        for _ in range(4):  # description, version, serial, location
            string()
        modes = struct.unpack_from("<H", data, o)[0]
        o += 2 + 4  # num_modes, active_mode
        for _ in range(modes):
            string()
            o += 4 * 9  # value, flags, speed_min/max, colors_min/max, speed, direction, color_mode
            nc = struct.unpack_from("<H", data, o)[0]
            o += 2 + 4 * nc
        zones = struct.unpack_from("<H", data, o)[0]
        o += 2
        zone_list = []
        for zi in range(zones):
            zname = string()
            _ztype, zmin, zmax, zcount = struct.unpack_from("<iIII", data, o)
            o += 4 * 4  # type, leds_min, leds_max, leds_count
            ml = struct.unpack_from("<H", data, o)[0]
            o += 2 + ml
            zone_list.append({"idx": zi, "name": zname, "min": zmin, "max": zmax, "count": zcount})
        leds = struct.unpack_from("<H", data, o)[0]
        o += 2
        for _ in range(leds):
            string()
            o += 4
        colors = struct.unpack_from("<H", data, o)[0]
        if colors != leds or o + 2 + 4 * colors != len(data):  # bei Protokoll 0 stehen die Farben ganz am Ende
            raise ValueError
        return name, kind, colors, zone_list
    except (struct.error, ValueError):
        return (locals().get("name") or "Gerät"), kind, _leds_from_tail(data), []


# --------------------------------------------------------------------------- Plugin
def _shell_open(exe, params, cwd):
    try:
        import ctypes
        return ctypes.windll.shell32.ShellExecuteW(None, "open", exe, params, cwd, 7) > 32
    except Exception:  # noqa: BLE001
        return False


class RGBPlugin:
    def __init__(self, ctx):
        self.ctx = ctx
        self.client = OpenRGB(HOST, int(ctx.get("port", PORT) or PORT))
        self.devices: list[Device] = []
        self.connected = False
        self.error = ""
        self.game_preset = None      # aktive Vorlage durch ein laufendes Spiel
        self._stop = threading.Event()
        self._dirty = threading.Event()
        self._paused = threading.Event()   # gesetzt = Effekte kurz anhalten (z. B. beim Ändern der LED-Zahl)
        self._gpu = (0.0, None)
        self._thread = threading.Thread(target=self._loop, daemon=True, name="lumen-rgb")
        self._thread.start()

    # ---- Zustand
    def current(self):
        """(Name, Farben, Effekt, Tempo, Helligkeit) der gerade aktiven Beleuchtung."""
        pid = self.game_preset or self.ctx.get("preset", "lumen")
        if pid == "custom":
            cols = self.ctx.get("colors") or ["#8b7bff", "#5ad1ff"]
            return "Eigene Farben", cols, self.ctx.get("effect", "wave"), float(self.ctx.get("speed", 40)) / 100
        p = PRESET.get(pid) or PRESET["lumen"]
        speed = self.ctx.get("speed_override")
        return p[1], p[3], p[4], (float(speed) / 100 if speed not in (None, "") else p[5])

    def brightness(self):
        return max(0, min(100, int(self.ctx.get("brightness", 100)))) / 100

    def enabled_devices(self):
        off = set(self.ctx.get("devices_off") or [])
        return [d for d in self.devices if d.name not in off and d.leds > 0]

    # ---- Verbindung + Effekt-Schleife
    def _connect(self):
        try:
            self.client.port = int(self.ctx.get("port", PORT) or PORT)
            self.client.connect()
            self.devices = self.client.devices()
            for d in self.enabled_devices():
                self.client.custom_mode(d.idx)
            self.connected, self.error = True, ""
            self.ctx.refresh()
            return True
        except (OSError, OpenRGBError, struct.error) as exc:
            self.client.close()
            was = self.connected
            self.connected, self.devices = False, []
            self.error = "OpenRGB-Server nicht erreichbar" if isinstance(exc, (ConnectionRefusedError, socket.timeout, TimeoutError)) else str(exc)
            if was:
                self.ctx.refresh()
            return False

    def reload_devices(self):
        self.devices = self.client.devices()
        for d in self.enabled_devices():
            self.client.custom_mode(d.idx)
        self._dirty.set()
        self.ctx.refresh()

    def empty_zones(self):
        """Anschlüsse (z. B. ARGB am Mainboard), deren LED-Zahl noch nicht eingestellt ist."""
        return [(d, z) for d in self.devices for z in d.resizable if z["count"] == 0]

    def _gpu_temp(self):
        t, v = self._gpu
        if time.time() - t < 2:
            return v
        val = None
        try:
            r = self.ctx.run(["nvidia-smi", "--query-gpu=temperature.gpu", "--format=csv,noheader,nounits"], timeout=3)
            if r.returncode == 0:
                val = float(r.stdout.strip().splitlines()[0])
        except Exception:  # noqa: BLE001
            val = None
        self._gpu = (time.time(), val)
        return val

    def frame(self, n_total, t):
        """Farben für alle LEDs (über alle Geräte hinweg) zum Zeitpunkt t."""
        _, hexes, effect, speed = self.current()
        cols = [hex_rgb(h) for h in hexes] or [(255, 255, 255)]
        br = self.brightness()
        out = []
        n = max(1, n_total)
        if effect == "static":
            out = [cols[0]] * n_total
        elif effect == "gradient":
            out = [palette_linear(cols, i / max(1, n - 1)) for i in range(n_total)]
        elif effect == "wave":
            shift = t * (0.03 + speed * 0.35)
            out = [palette_at(cols, i / n + shift) for i in range(n_total)]
        elif effect == "cycle":
            c = palette_at(cols, t * (0.02 + speed * 0.25))
            out = [c] * n_total
        elif effect == "breathe":
            period = 6.5 - speed * 5
            phase = t / period
            c = cols[int(phase) % len(cols)]
            k = 0.12 + 0.88 * (0.5 - 0.5 * math.cos(2 * math.pi * (phase % 1)))
            out = [tuple(x * k for x in c)] * n_total
        elif effect == "fire":
            base = cols
            out = []
            for i in range(n_total):
                flick = random.random() ** (2.2 - speed)
                c = palette_linear(base, flick)
                k = 0.55 + 0.45 * random.random()
                out.append(tuple(x * k for x in c))
        elif effect == "rainbow":
            shift = t * (0.03 + speed * 0.3)
            out = [tuple(255 * v for v in hsv((i / n + shift) % 1)) for i in range(n_total)]
        elif effect == "temp":
            temp = self._gpu_temp()
            x = 0.0 if temp is None else (temp - 45) / 40  # 45 °C grün … 85 °C rot
            c = palette_linear(cols, x)
            out = [c] * n_total
        return [tuple(max(0, min(255, round(v * br))) for v in c) for c in out]

    def _loop(self):
        last_try, last_static = 0.0, 0.0
        t0 = time.time()
        while not self._stop.is_set():
            if not self.connected:
                if time.time() - last_try > 5:
                    last_try = time.time()
                    if self._connect():
                        self._dirty.set()
                if not self.connected:
                    self._stop.wait(1)
                    continue
            if self._paused.is_set():
                self._stop.wait(0.1)
                continue
            now = time.time()
            if self.client.list_changed or now - getattr(self, "_last_check", 0) > 20:
                self._last_check = now
                try:
                    if self.client.list_changed or self.client.count() != len(self.devices):
                        self.client.list_changed = False
                        self.reload_devices()
                except (OSError, OpenRGBError, struct.error):
                    self.connected = False
                    self.client.close()
                    continue
            effect = self.current()[2]
            animated = effect in ANIMATED
            if animated or self._dirty.is_set() or now - last_static > 5:
                self._dirty.clear()
                last_static = now
                try:
                    devs = self.enabled_devices()
                    colors = self.frame(sum(d.leds for d in devs), now - t0)
                    pos = 0
                    for d in devs:
                        self.client.set_leds(d.idx, colors[pos:pos + d.leds])
                        pos += d.leds
                except (OSError, OpenRGBError):
                    self.connected = False
                    self.client.close()
                    self.ctx.refresh()
                    continue
            if animated:
                self._stop.wait(1 / 24 if effect not in ("temp",) else 0.5)
            else:
                self._dirty.wait(1.0)

    def lights_off(self):
        """Alle gesteuerten LEDs schwarz schalten (z. B. vor dem Herunterfahren)."""
        if not self.connected:
            return False
        self._paused.set()
        time.sleep(0.12)
        ok = True
        for d in self.enabled_devices():
            try:
                self.client.set_leds(d.idx, [(0, 0, 0)] * d.leds)
            except (OSError, OpenRGBError):
                ok = False
        time.sleep(0.15)  # Controller Zeit zum Übernehmen geben
        return ok

    def on_shutdown(self):
        if self.ctx.get("off_on_shutdown", True):
            self.lights_off()
        self._stop.set()

    def stop(self):
        if self.ctx.get("off_on_exit", False):
            self.lights_off()
        self._stop.set()
        self._dirty.set()
        self.client.close()

    # ---- Spiele
    def _preset_for_game(self, game):
        per = self.ctx.get("per_game") or {}
        if game["id"] in per:
            return per[game["id"]]
        if self.ctx.get("match_game", True):
            name = (game.get("name") or "").lower()
            for key, pid in GAME_HINTS:
                if key in name:
                    return pid
        return self.ctx.get("game_preset") or None

    def on_game_start(self, game):
        pid = self._preset_for_game(game)
        if pid:
            self.game_preset = pid
            self._dirty.set()
            label = "Eigene Farben" if pid == "custom" else PRESET.get(pid, ("", pid))[1]
            self.ctx.toast(f"Beleuchtung: {label} für {game.get('name')}", "bulb")

    def on_game_stop(self, game, still_running):
        if still_running:
            self.on_game_start(next(iter(still_running.values())))
            return
        self.game_preset = None
        self._dirty.set()

    # ---- OpenRGB finden / starten
    def openrgb_exe(self):
        for p in self.ctx.processes():
            if p.lower().endswith("\\openrgb.exe"):
                return p
        saved = self.ctx.get("exe")
        if saved and Path(saved).is_file():
            return saved
        env = os.environ.get
        cands = [Path(env("ProgramFiles", r"C:\Program Files")) / "OpenRGB" / "OpenRGB.exe",
                 Path(env("LOCALAPPDATA", "")) / "Programs" / "OpenRGB" / "OpenRGB.exe",
                 Path.home() / "scoop" / "apps" / "openrgb" / "current" / "OpenRGB.exe",
                 Path(r"C:\OpenRGB\OpenRGB.exe")]
        wg = Path(env("LOCALAPPDATA", "")) / "Microsoft" / "WinGet" / "Packages"
        if wg.is_dir():
            cands += list(wg.glob("*OpenRGB*/**/OpenRGB.exe"))
        for c in cands:
            if c.is_file():
                self.ctx.set("exe", str(c))
                return str(c)
        return None

    # ---- Oberfläche
    def ui(self):
        name, hexes, effect, speed = self.current()
        devs = self.enabled_devices()
        games = self.ctx.running_games()
        blocks = [{"type": "status", "items": [
            {"label": "OpenRGB", "value": "verbunden" if self.connected else "nicht verbunden",
             "sub": f"{len(self.devices)} Geräte · {sum(d.leds for d in devs)} LEDs" if self.connected else (self.error or "wartet …"),
             "tone": "ok" if self.connected else "bad", "icon": "bulb"},
            {"label": "Aktive Beleuchtung", "value": name, "sub": dict(EFFECTS).get(effect, effect), "icon": "palette",
             "swatch": hexes if effect != "rainbow" else ["#ff0000", "#ffee00", "#00ff66", "#00aaff", "#aa00ff"]},
            {"label": "Gerade im Spiel", "value": games[0]["name"] if games else "–",
             "sub": "eigene Vorlage aktiv" if self.game_preset else ("" if games else "Lumen erkennt das automatisch"),
             "tone": "ok" if games else "muted", "icon": "gamepad"},
        ]}]

        if not self.connected:
            exe = self.openrgb_exe()
            if exe:
                blocks.append({"type": "notice", "tone": "warn", "title": "OpenRGB läuft, aber der SDK-Server ist aus" if any(
                    p.lower().endswith("\\openrgb.exe") for p in self.ctx.processes()) else "OpenRGB ist installiert, läuft aber nicht",
                    "text": "Lumen braucht den SDK-Server von OpenRGB. Am einfachsten: unten „OpenRGB mit Server starten“. Dauerhaft: in OpenRGB unter "
                            "Einstellungen „Start at Login“, „Start Server“ und „Start minimized“ anhaken. Beim ersten Start mit Admin-Rechten "
                            "erkennt OpenRGB auch Mainboard, RAM und Grafikkarte.",
                    "actions": [{"label": "OpenRGB mit Server starten", "action": "start_openrgb", "primary": True, "icon": "play"},
                                {"label": "Erneut verbinden", "action": "reconnect", "icon": "refresh"}]})
            else:
                blocks.append({"type": "notice", "tone": "warn", "title": "OpenRGB fehlt noch",
                               "text": "Die Beleuchtung steuert das kostenlose Open-Source-Programm OpenRGB – es unterstützt Mainboards, Grafikkarten, "
                                       "RAM, Lüfter, LED-Streifen, Tastaturen, Mäuse und mehr, ganz ohne Hersteller-Software. Einmal installieren, Lumen erledigt den Rest.",
                               "actions": [{"label": "Jetzt installieren", "action": "install", "primary": True, "icon": "download"},
                                           {"label": "Webseite", "action": "website", "icon": "external"},
                                           {"label": "OpenRGB.exe auswählen …", "action": "pick_exe", "icon": "folder"}]})

        empty = self.empty_zones() if self.connected else []
        if empty:
            blocks.append({"type": "notice", "tone": "warn", "title": "Anschluss ohne LED-Anzahl gefunden",
                           "text": "An " + ", ".join(f"{z['name']} ({d.name})" for d, z in empty) +
                                   " ist noch keine LED-Zahl eingestellt – dort hängen meist die RGB-Lüfter oder LED-Streifen. "
                                   "Unter „Geräte & Anschlüsse“ die Anzahl eintragen (z. B. 3 Lüfter × 8 LEDs = 24). Lieber etwas zu viel als zu wenig."})

        active = self.ctx.get("preset", "lumen")
        blocks.append({"type": "presets", "action": "preset", "items": [
            {"id": p[0], "name": p[1], "sub": p[2], "colors": p[3] or ["#ff0000", "#ffee00", "#00ff66", "#00aaff", "#aa00ff"],
             "effect": dict(EFFECTS).get(p[4], p[4]), "active": active == p[0], "animated": p[4] in ANIMATED}
            for p in PRESETS] + [{"id": "custom", "name": "Eigene Farben", "sub": "Unter „Eigene Farben“ zusammenstellen",
                                  "colors": self.ctx.get("colors") or ["#8b7bff", "#5ad1ff"], "effect": dict(EFFECTS).get(self.ctx.get("effect", "wave")),
                                  "active": active == "custom", "animated": self.ctx.get("effect", "wave") in ANIMATED}]})
        blocks.append({"type": "slider", "key": "brightness", "label": "Helligkeit", "value": int(self.ctx.get("brightness", 100)), "min": 0, "max": 100, "unit": "%"})

        blocks.append({"type": "group", "id": "custom", "title": "Eigene Farben & Tempo", "icon": "palette", "collapsed": active != "custom",
                       "sub": "Bis zu 6 Farben, Effekt und Geschwindigkeit", "blocks": [
            {"type": "colors", "key": "colors", "value": self.ctx.get("colors") or ["#8b7bff", "#5ad1ff"], "max": 6, "label": "Farben (1–6)"},
            {"type": "select", "key": "effect", "label": "Effekt", "value": self.ctx.get("effect", "wave"),
             "options": [{"value": k, "label": v} for k, v in EFFECTS]},
            {"type": "slider", "key": "speed_override" if active != "custom" else "speed", "label": "Tempo",
             "value": int(speed * 100), "min": 0, "max": 100, "unit": "%", "hint": "Für Welle, Farbwechsel, Atmen, Flackern und Regenbogen."}]})

        opts = [{"value": "", "label": "– nicht ändern –"}] + [{"value": p[0], "label": p[1]} for p in PRESETS] + [{"value": "custom", "label": "Eigene Farben"}]
        per = self.ctx.get("per_game") or {}
        names = {g["id"]: g["name"] for g in self.ctx.games()}
        game_blocks = [
            {"type": "toggle", "key": "match_game", "label": "Passende Vorlage zum Spiel", "value": bool(self.ctx.get("match_game", True)),
             "hint": "Z. B. GTA → Vice City, Cyberpunk → Night City, Minecraft → Matrix, Doom → Lagerfeuer."},
            {"type": "select", "key": "game_preset", "label": "Sonst beim Spielen", "value": self.ctx.get("game_preset") or "", "options": opts}]
        if per:
            game_blocks.append({"type": "list", "items": [
                {"title": names.get(gid, gid), "sub": "Eigene Farben" if pid == "custom" else PRESET.get(pid, ("", pid))[1],
                 "action": "remove_game", "payload": gid, "actionLabel": "Entfernen"} for gid, pid in per.items()]})
        game_blocks.append({"type": "pair", "action": "add_game", "label": "Vorlage für Spiel",
                            "fields": [{"key": "game", "placeholder": "Spiel wählen …",
                                        "options": [{"value": g["id"], "label": g["name"]} for g in self.ctx.games() if g["id"] not in per]},
                                       {"key": "preset", "placeholder": "Vorlage …", "options": opts[1:]}]})
        blocks.append({"type": "group", "id": "games", "title": "Beim Spielen", "icon": "gamepad", "collapsed": True,
                       "sub": ("automatisch passend" if self.ctx.get("match_game", True) else "aus") + (f" · {len(per)} eigene" if per else ""),
                       "blocks": game_blocks})

        if self.devices:
            off = set(self.ctx.get("devices_off") or [])
            dev_blocks = [{"type": "list", "items": [
                {"title": d.name, "sub": f"{d.kind} · {d.leds} LEDs", "switch": d.name not in off, "action": "device", "payload": d.name}
                for d in self.devices]}]
            for d in self.devices:
                for z in d.resizable:
                    dev_blocks.append({"type": "number", "key": f"zone:{d.idx}:{z['idx']}", "action": "zone",
                                       "label": f"{z['name']} – {d.name}", "value": z["count"], "min": z["min"], "max": z["max"], "step": 1, "unit": "LEDs",
                                       "hint": "Anschluss für RGB-Lüfter/LED-Streifen. Anzahl aller LEDs an diesem Anschluss (Lüfter × LEDs pro Lüfter)."})
            dev_blocks.append({"type": "buttons", "items": [{"label": "Geräte neu einlesen", "action": "rescan", "icon": "refresh"}]})
            dev_blocks.insert(0, {"type": "toggle", "key": "off_on_shutdown", "label": "Licht aus beim Herunterfahren",
                                  "value": bool(self.ctx.get("off_on_shutdown", True)),
                                  "hint": "Schaltet alle LEDs aus, kurz bevor Windows herunterfährt oder neu startet – sonst bleibt auf manchen Mainboards die letzte Farbe an."})
            dev_blocks.insert(1, {"type": "toggle", "key": "off_on_exit", "label": "Licht aus, wenn Lumen beendet wird",
                                  "value": bool(self.ctx.get("off_on_exit", False))})
            blocks.append({"type": "group", "id": "devices", "title": "Geräte & Anschlüsse", "icon": "bulb", "collapsed": not empty,
                           "sub": f"{len(self.devices)} Geräte · {sum(d.leds for d in self.devices)} LEDs", "blocks": dev_blocks})
        return blocks

    # ---- Aktionen
    def action(self, name, payload):
        if name == "preset" and isinstance(payload, str) and (payload in PRESET or payload == "custom"):
            self.ctx.set("preset", payload)
            self.ctx.set("speed_override", None)
            self.game_preset = None
            self._dirty.set()
            return {}
        if name == "set" and isinstance(payload, dict):
            key, value = payload.get("key"), payload.get("value")
            if key in ("brightness", "speed", "speed_override"):
                self.ctx.set(key, max(0, min(100, int(float(value or 0)))))
            elif key == "colors" and isinstance(value, list):
                cols = [v for v in value if isinstance(v, str) and v.startswith("#") and len(v) in (4, 7)][:6]
                self.ctx.set("colors", cols or ["#ffffff"])
                self.ctx.set("preset", "custom")
            elif key == "effect" and value in dict(EFFECTS):
                self.ctx.set("effect", value)
                self.ctx.set("preset", "custom")
            elif key in ("match_game", "off_on_shutdown", "off_on_exit"):
                self.ctx.set(key, bool(value))
            elif key == "game_preset":
                self.ctx.set(key, value or None)
            self._dirty.set()
            return {}
        if name == "device":
            off = set(self.ctx.get("devices_off") or [])
            off.symmetric_difference_update({str(payload)})
            self.ctx.set("devices_off", sorted(off))
            if self.connected:
                for d in self.enabled_devices():
                    try:
                        self.client.custom_mode(d.idx)
                    except OSError:
                        pass
            self._dirty.set()
            return {}
        if name == "zone" and isinstance(payload, dict):
            try:
                _, dev, zone = str(payload.get("key")).split(":")
                size = int(float(payload.get("value") or 0))
                d = next(x for x in self.devices if x.idx == int(dev))
                z = d.zones[int(zone)]
                size = max(z["min"], min(z["max"], size))
                self._paused.set()
                time.sleep(0.15)  # laufendes Bild zu Ende senden lassen
                try:
                    self.client.resize_zone(d.idx, z["idx"], size)
                    time.sleep(0.3)
                    self.reload_devices()
                finally:
                    self._paused.clear()
                return {"toast": f"{z['name']}: {size} LEDs"}
            except (ValueError, StopIteration, IndexError, OSError, OpenRGBError) as exc:
                return {"error": f"Konnte die LED-Zahl nicht setzen ({exc})"}
        if name == "rescan":
            try:
                self.reload_devices()
                return {"toast": f"{len(self.devices)} Geräte gefunden"}
            except (OSError, OpenRGBError) as exc:
                return {"error": str(exc)}
        if name == "add_game" and isinstance(payload, dict) and payload.get("game") and payload.get("preset"):
            per = dict(self.ctx.get("per_game") or {})
            per[str(payload["game"])] = str(payload["preset"])
            self.ctx.set("per_game", per)
            return {}
        if name == "remove_game":
            per = dict(self.ctx.get("per_game") or {})
            per.pop(str(payload), None)
            self.ctx.set("per_game", per)
            return {}
        if name == "reconnect":
            self.connected = False
            self.client.close()
            ok = self._connect()
            return {"toast": "Verbunden" if ok else "OpenRGB antwortet nicht"}
        if name == "start_openrgb":
            exe = self.openrgb_exe()
            if not exe:
                return {"error": "OpenRGB nicht gefunden"}
            _shell_open(exe, "--server --startminimized", str(Path(exe).parent))
            return {"toast": "OpenRGB startet – das kann ein paar Sekunden dauern"}
        if name == "install":
            self.ctx.spawn('start "OpenRGB wird installiert" cmd /k "winget install -e --id CalcProgrammer1.OpenRGB '
                           '--accept-source-agreements --accept-package-agreements && echo. && echo Fertig - zurueck zu Lumen und OpenRGB starten. '
                           '|| echo Das hat nicht geklappt - bitte ueber openrgb.org installieren."')
            return {"toast": "Installation gestartet – folge dem Fenster"}
        if name == "website":
            self.ctx.open_url("https://openrgb.org")
            return {}
        if name == "pick_exe":
            p = self.ctx.pick_file("OpenRGB.exe", "OpenRGB.exe")
            if p:
                self.ctx.set("exe", p)
            return {}
        return {"error": f"Unbekannte Aktion: {name}"}


def create(ctx):
    return RGBPlugin(ctx)
