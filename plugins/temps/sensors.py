"""Temperatur- und Lüftersensoren für Lumen – ohne Admin-Rechte und ohne Zusatzpakete.

Windows gibt CPU-, Mainboard- und SSD-Temperaturen nur über einen Kernel-Treiber heraus.
Lumen liest deshalb, was andere Programme schon messen (alles optional, automatisch erkannt):

  1. LibreHardwareMonitor / OpenHardwareMonitor – Web-Server (localhost:8085) oder WMI
  2. HWiNFO – „Shared Memory Support“ (gemeinsamer Speicher)
  3. NVIDIA-Grafikkarte – nvidia-smi (immer, ganz ohne Zusatzprogramm)
  4. Notlösung: ACPI-Temperaturfühler von Windows (ungenau, aber besser als nichts)

Ergebnis: Liste von Sensoren {id, hw, kind, name, value, unit, group}
  group = cpu | gpu | board | drive | ram | other   ·   kind = temp | fan | fanpct | load | power
"""
from __future__ import annotations

import json
import re
import struct
import subprocess
import sys

IS_WIN = sys.platform == "win32"
NO_WINDOW = 0x08000000 if IS_WIN else 0
LHM_URL = "http://localhost:8085/data.json"

# --------------------------------------------------------------------------- Einordnen
_GROUP_WORDS = [
    ("cpu", ("ryzen", "core i", "core ultra", "xeon", "athlon", "threadripper", "cpu", "/amdcpu", "/intelcpu", "processor")),
    ("gpu", ("nvidia", "geforce", "radeon", "rtx", "gtx", "arc ", "gpu", "/gpu", "ati.png", "nvidia.png", "intelgpu")),
    ("drive", ("ssd", "nvme", "hdd", "samsung", "crucial", "kingston", "wd ", "western digital", "seagate", "/hdd", "/nvme",
               "/ssd", "s.m.a.r.t", "smart:", "drive", "disk", "970 evo", "980 pro", "990 pro", "sn850", "sn770", "p5 plus")),
    ("ram", ("dimm", "memory", "/ram", "ddr4", "ddr5", "spd hub")),
    ("board", ("mainboard", "motherboard", "/lpc", "/mainboard", "/motherboard", "b550", "b650", "x570", "x670", "z690", "z790",
               "it86", "it87", "nct6", "chipset", "superio", "aorus", "gigabyte", "asus", "msi", "asrock", "acpi")),
]


def group_of(hw: str, ident: str = "") -> str:
    s = f" {hw} {ident} ".lower()
    for grp, words in _GROUP_WORDS:
        if any(w in s for w in words):
            return grp
    return "other"


def num(text) -> float | None:
    if text is None:
        return None
    if isinstance(text, (int, float)):
        return float(text)
    m = re.search(r"-?\d+(?:[.,]\d+)?", str(text))
    return float(m.group(0).replace(",", ".")) if m else None


def sensor(sid, hw, kind, name, value, unit, group=None, smin=None, smax=None):
    return {"id": sid, "hw": hw, "kind": kind, "name": name, "value": None if value is None else round(float(value), 1),
            "unit": unit, "group": group or group_of(hw, sid), "min": smin, "max": smax}


# --------------------------------------------------------------------------- LibreHardwareMonitor (Web)
HW_ICONS = {"cpu", "nvidia", "ati", "amd", "intel", "gpu", "mainboard", "chip", "hdd", "ssd", "ram", "nic", "battery", "psu", "cooler", "fan"}

def parse_lhm_json(tree: dict) -> list[dict]:
    """data.json des LibreHardwareMonitor-Web-Servers → Sensoren."""
    out = []

    def walk(node, hw, hw_img, path):
        text = str(node.get("Text") or "")
        kids = node.get("Children") or []
        img = str(node.get("ImageURL") or "")
        icon_name = img.rsplit("/", 1)[-1].lower()
        if kids and icon_name.split(".")[0] in HW_ICONS:
            hw, hw_img = text, img  # Gerät: CPU, Grafikkarte, Mainboard-Chip, Laufwerk …
        if not kids:
            val = str(node.get("Value") or "")
            grp = path[-1].lower() if path else ""
            sid = str(node.get("SensorId") or f"{hw}/{grp}/{text}")
            ident = f"{sid} {hw_img}"
            if grp == "temperatures" and "°" in val:
                out.append(sensor(sid, hw, "temp", text, num(val), "°C", group_of(hw, ident), num(node.get("Min")), num(node.get("Max"))))
            elif grp == "fans" and "rpm" in val.lower():
                out.append(sensor(sid, hw, "fan", text, num(val), "RPM", group_of(hw, ident), num(node.get("Min")), num(node.get("Max"))))
            elif grp == "controls" and "%" in val:
                out.append(sensor(sid, hw, "fanpct", text, num(val), "%", group_of(hw, ident)))
            elif grp == "load" and "%" in val and text.lower() in ("cpu total", "gpu core", "gpu", "d3d 3d"):
                out.append(sensor(sid, hw, "load", text, num(val), "%", group_of(hw, ident)))
            elif grp == "powers" and "w" in val.lower() and text.lower() in ("cpu package", "package", "gpu package", "gpu power"):
                out.append(sensor(sid, hw, "power", text, num(val), "W", group_of(hw, ident)))
            return
        for k in kids:
            walk(k, hw, hw_img, path + [text])

    walk(tree, "", "", [])
    return [s for s in out if s["value"] is not None]


def read_lhm_web(http_json, url=LHM_URL) -> list[dict]:
    return parse_lhm_json(http_json(url, timeout=2))


# --------------------------------------------------------------------------- LibreHardwareMonitor (WMI)
_WMI_PS = (
    "$ErrorActionPreference='Stop';"
    "foreach($ns in 'root/LibreHardwareMonitor','root/OpenHardwareMonitor'){try{"
    "$h=@{};Get-CimInstance -Namespace $ns -ClassName Hardware|%{$h[$_.Identifier]=$_.Name};"
    "$s=Get-CimInstance -Namespace $ns -ClassName Sensor|?{$_.SensorType -in 'Temperature','Fan','Control','Load','Power'}|"
    "select Identifier,Name,SensorType,Value,Min,Max,@{n='Hw';e={$h[$_.Parent]}};"
    "if($s){$s|ConvertTo-Json -Compress;break}}catch{}}"
)


def parse_lhm_wmi(rows) -> list[dict]:
    if isinstance(rows, dict):
        rows = [rows]
    out = []
    kinds = {"Temperature": ("temp", "°C"), "Fan": ("fan", "RPM"), "Control": ("fanpct", "%"), "Load": ("load", "%"), "Power": ("power", "W")}
    for r in rows or []:
        kind, unit = kinds.get(r.get("SensorType"), (None, None))
        if not kind:
            continue
        name = str(r.get("Name") or "")
        if kind == "load" and name.lower() not in ("cpu total", "gpu core"):
            continue
        if kind == "power" and name.lower() not in ("cpu package", "gpu package", "gpu power"):
            continue
        sid = str(r.get("Identifier") or name)
        out.append(sensor(sid, str(r.get("Hw") or ""), kind, name, num(r.get("Value")), unit,
                          group_of(str(r.get("Hw") or ""), sid), num(r.get("Min")), num(r.get("Max"))))
    return [s for s in out if s["value"] is not None]


def read_lhm_wmi(run) -> list[dict]:
    r = run(["powershell", "-NoProfile", "-NonInteractive", "-Command", _WMI_PS], timeout=8)
    text = (r.stdout or "").strip()
    return parse_lhm_wmi(json.loads(text)) if text else []


# --------------------------------------------------------------------------- HWiNFO (Shared Memory)
HWINFO_MAP = "Global\\HWiNFO_SENS_SM2"
_HDR = struct.Struct("<4sII q IIIIII")          # Signatur, Version, Revision, Zeit, Sensor-Offset/-Größe/-Anzahl, Werte-Offset/-Größe/-Anzahl
_READ = struct.Struct("<III128s128s16sdddd")   # Typ, Sensor-Index, ID, Name, Name (Nutzer), Einheit, Wert, Min, Max, Mittel
HW_TYPES = {1: ("temp", "°C"), 3: ("fan", "RPM"), 5: ("power", "W"), 7: ("load", "%")}


def _cstr(b: bytes) -> str:
    return b.split(b"\0", 1)[0].decode("utf-8", "replace").strip() or b.split(b"\0", 1)[0].decode("latin-1", "replace").strip()


def parse_hwinfo(buf: bytes) -> list[dict]:
    if len(buf) < _HDR.size:
        return []
    sig, _ver, _rev, _t, s_off, s_size, s_num, r_off, r_size, r_num = _HDR.unpack_from(buf, 0)
    if sig not in (b"SiWH", b"HWiS"):
        return []
    names = []
    for i in range(s_num):
        o = s_off + i * s_size
        if o + 8 + 256 > len(buf):
            break
        orig, user = _cstr(buf[o + 8:o + 136]), _cstr(buf[o + 136:o + 264])
        names.append(user or orig)
    out = []
    for i in range(r_num):
        o = r_off + i * r_size
        if o + _READ.size > len(buf):
            break
        typ, s_idx, rid, lab, lab_user, unit, val, vmin, vmax, _avg = _READ.unpack_from(buf, o)
        kind = HW_TYPES.get(typ)
        if not kind:
            continue
        label = _cstr(lab_user) or _cstr(lab)
        low = label.lower()
        if kind[0] == "load" and low not in ("total cpu usage", "gpu core load", "gpu utilization"):
            continue
        if kind[0] == "power" and low not in ("cpu package power", "gpu power", "total gpu power", "gpu rail powers (avg)"):
            continue
        if kind[0] == "temp" and (val <= 0 or val > 150):
            continue
        hw = names[s_idx] if s_idx < len(names) else ""
        out.append(sensor(f"hwinfo/{s_idx}/{rid}", hw, kind[0], label, val, kind[1], group_of(hw, label), vmin, vmax))
    return out


def _map_read(name: str, size: int) -> bytes | None:
    """Benannten gemeinsamen Speicher nur lesend öffnen (klappt ohne Admin-Rechte)."""
    import ctypes
    from ctypes import wintypes
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    k32.OpenFileMappingW.restype = wintypes.HANDLE
    k32.OpenFileMappingW.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.LPCWSTR]
    k32.MapViewOfFile.restype = ctypes.c_void_p
    k32.MapViewOfFile.argtypes = [wintypes.HANDLE, wintypes.DWORD, wintypes.DWORD, wintypes.DWORD, ctypes.c_size_t]
    k32.UnmapViewOfFile.argtypes = [ctypes.c_void_p]
    k32.CloseHandle.argtypes = [wintypes.HANDLE]
    h = k32.OpenFileMappingW(0x0004, False, name)  # FILE_MAP_READ
    if not h:
        return None
    try:
        view = k32.MapViewOfFile(h, 0x0004, 0, 0, size)
        if not view:
            return None
        try:
            return ctypes.string_at(view, size)
        finally:
            k32.UnmapViewOfFile(view)
    finally:
        k32.CloseHandle(h)


def read_hwinfo() -> list[dict]:
    if not IS_WIN:
        return []
    head = _map_read(HWINFO_MAP, _HDR.size)
    if not head:
        return []
    hdr = _HDR.unpack_from(head, 0)
    if hdr[0] not in (b"SiWH", b"HWiS"):
        return []  # HWiNFO beendet ("DEAD") oder anderes Format
    size = max(hdr[4] + hdr[5] * hdr[6], hdr[7] + hdr[8] * hdr[9])
    if not 0 < size < 64 * 1024 * 1024:
        return []
    buf = _map_read(HWINFO_MAP, size)
    return parse_hwinfo(buf) if buf else []


# --------------------------------------------------------------------------- NVIDIA
def parse_nvidia(text: str) -> list[dict]:
    out = []
    for i, line in enumerate(l for l in (text or "").splitlines() if l.strip()):
        p = [x.strip() for x in line.split(",")]
        if len(p) < 3:
            continue
        name = p[0]
        vals = {"temp": num(p[1]), "fanpct": num(p[2]) if len(p) > 2 else None,
                "load": num(p[3]) if len(p) > 3 else None, "power": num(p[4]) if len(p) > 4 else None}
        base = f"/nvidia/{i}"
        if vals["temp"] is not None:
            out.append(sensor(f"{base}/temperature/0", name, "temp", "GPU Core", vals["temp"], "°C", "gpu"))
        if vals["fanpct"] is not None:
            out.append(sensor(f"{base}/control/0", name, "fanpct", "GPU Lüfter", vals["fanpct"], "%", "gpu"))
        if vals["load"] is not None:
            out.append(sensor(f"{base}/load/0", name, "load", "GPU Core", vals["load"], "%", "gpu"))
        if vals["power"] is not None:
            out.append(sensor(f"{base}/power/0", name, "power", "GPU Power", vals["power"], "W", "gpu"))
    return out


def read_nvidia(run) -> list[dict]:
    r = run(["nvidia-smi", "--query-gpu=name,temperature.gpu,fan.speed,utilization.gpu,power.draw",
             "--format=csv,noheader,nounits"], timeout=4)
    return parse_nvidia(r.stdout) if r.returncode == 0 else []


# --------------------------------------------------------------------------- ACPI (Notlösung)
_ACPI_PS = ("Get-CimInstance Win32_PerfFormattedData_Counters_ThermalZoneInformation -ErrorAction Stop|"
            "select Name,HighPrecisionTemperature,Temperature|ConvertTo-Json -Compress")


def parse_acpi(rows) -> list[dict]:
    if isinstance(rows, dict):
        rows = [rows]
    out = []
    for i, r in enumerate(rows or []):
        hp = num(r.get("HighPrecisionTemperature"))
        k = hp / 10 if hp else num(r.get("Temperature"))
        if not k:
            continue
        c = k - 273.15
        if 5 < c < 120:
            zone = str(r.get("Name") or "").split(".")[-1] or f"Zone {i + 1}"
            out.append(sensor(f"/acpi/{i}", "Windows (ACPI)", "temp", f"Mainboard-Fühler {zone}", c, "°C", "board"))
    return out


def read_acpi(run) -> list[dict]:
    r = run(["powershell", "-NoProfile", "-NonInteractive", "-Command", _ACPI_PS], timeout=8)
    text = (r.stdout or "").strip()
    return parse_acpi(json.loads(text)) if text else []


# --------------------------------------------------------------------------- Zusammenfassung
_CPU_MAIN = ("cpu package", "core (tctl/tdie)", "cpu (tctl/tdie)", "tctl/tdie", "tctl", "tdie", "package", "cpu die (average)",
             "core max", "core average", "cpu")
_GPU_MAIN = ("gpu core", "gpu temperature", "gpu", "gpu edge")
_BOARD_MAIN = ("motherboard", "system", "system 1", "mainboard", "chipset", "pch", "temperature #1", "system temp")


def _pick(temps, prefer):
    by = {}
    for s in temps:
        by.setdefault(s["name"].lower(), s)
    for p in prefer:
        if p in by:
            return by[p]
    for p in prefer:
        for name, s in by.items():
            if p in name:
                return s
    return max(temps, key=lambda s: s["value"]) if temps else None


def summary(sensors: list[dict]) -> dict:
    """Ein Hauptwert pro Bereich: cpu, gpu, board, drive (heißestes Laufwerk), ram."""
    temps = [s for s in sensors if s["kind"] == "temp" and s["value"] is not None]
    out = {}
    for grp, prefer in (("cpu", _CPU_MAIN), ("gpu", _GPU_MAIN), ("board", _BOARD_MAIN), ("ram", ())):
        cand = [s for s in temps if s["group"] == grp and "hot spot" not in s["name"].lower() and "memory junction" not in s["name"].lower()]
        if grp == "board":  # echte Mainboard-Fühler vor der ACPI-Notlösung
            real = [s for s in cand if not s["id"].startswith("/acpi/")]
            cand = real or cand
        pick = _pick(cand, prefer) if prefer else (max(cand, key=lambda s: s["value"]) if cand else None)
        if pick:
            out[grp] = pick
    drives = [s for s in temps if s["group"] == "drive"]
    if drives:
        out["drive"] = max(drives, key=lambda s: s["value"])
    hot = next((s for s in temps if s["group"] == "gpu" and "hot spot" in s["name"].lower()), None)
    if hot:
        out["gpu_hotspot"] = hot
    return out


class Reader:
    """Liest alle erreichbaren Quellen; teure Quellen werden nur bei Bedarf und seltener abgefragt."""

    def __init__(self, run=None, http_json=None, processes=None):
        self.run = run or (lambda cmd, timeout=8: subprocess.run(cmd, capture_output=True, text=True, timeout=timeout,
                                                                 creationflags=NO_WINDOW))
        self.http_json = http_json
        self.processes = processes or (lambda: [])
        self.source = ""
        self.sources: list[str] = []
        self.errors: dict[str, str] = {}
        self._acpi = (0.0, [])
        self._nvidia_ok = True

    def _try(self, name, fn):
        try:
            res = fn()
            self.errors.pop(name, None)
            return res
        except Exception as exc:  # noqa: BLE001
            self.errors[name] = f"{type(exc).__name__}: {exc}"[:200]
            return []

    def read(self, mode="auto", lhm_url=LHM_URL, now=0.0) -> list[dict]:
        procs = " ".join(p.lower() for p in self.processes())
        found, used = [], []
        if mode in ("auto", "lhm"):
            lhm_running = "librehardwaremonitor" in procs or "openhardwaremonitor" in procs
            if self.http_json and (lhm_running or not IS_WIN or mode == "lhm"):  # sonst wartet Windows 2 s auf localhost
                got = self._try("lhm_web", lambda: read_lhm_web(self.http_json, lhm_url))
                if got:
                    found, used = got, ["LibreHardwareMonitor"]
            if not found and IS_WIN and (lhm_running or mode == "lhm"):
                got = self._try("lhm_wmi", lambda: read_lhm_wmi(self.run))
                if got:
                    found, used = got, ["LibreHardwareMonitor (WMI)"]
        if not found and mode in ("auto", "hwinfo"):
            got = self._try("hwinfo", read_hwinfo)
            if got:
                found, used = got, ["HWiNFO"]
        if self._nvidia_ok and not any(s["group"] == "gpu" and s["kind"] == "temp" for s in found):
            got = self._try("nvidia", lambda: read_nvidia(self.run))
            if got:
                found += got
                used.append("nvidia-smi")
            elif "nvidia" in self.errors and "FileNotFound" in self.errors["nvidia"]:
                self._nvidia_ok = False  # keine NVIDIA-Karte – nicht weiter versuchen
        if IS_WIN and not any(s["group"] in ("cpu", "board") and s["kind"] == "temp" for s in found):
            t, cached = self._acpi
            if now - t > 60 or not t:
                cached = self._try("acpi", lambda: read_acpi(self.run))
                self._acpi = (now, cached)
            if cached:
                found += cached
                used.append("Windows (ACPI)")
        self.sources = used
        self.source = used[0] if used else ""
        return found
