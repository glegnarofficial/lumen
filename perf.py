"""Leistungs-Check: erkennt deinen PC und vergleicht ihn mit den Systemanforderungen eines Spiels.

Die Leistungswerte unten sind grobe Richtwerte (relative Spieleleistung, RTX 3060 = 100 bzw. i5-8400 = 100),
zusammengestellt aus gängigen Benchmark-Vergleichen. Das Ergebnis ist eine Einschätzung, keine Garantie.
"""
from __future__ import annotations

import json
import os
import re
import subprocess

try:
    import winreg
except ImportError:  # pragma: no cover
    winreg = None

# --------------------------------------------------------------------------- Grafikkarten (RTX 3060 = 100)
GPU_SCORES = {
    # NVIDIA RTX 50/40/30/20
    "rtx 5090": 330, "rtx 5080": 245, "rtx 5070 ti": 215, "rtx 5070": 175, "rtx 5060 ti": 140, "rtx 5060": 125, "rtx 5050": 100,
    "rtx 4090": 290, "rtx 4080 super": 232, "rtx 4080": 225, "rtx 4070 ti super": 200, "rtx 4070 ti": 185,
    "rtx 4070 super": 170, "rtx 4070": 150, "rtx 4060 ti": 125, "rtx 4060": 105, "rtx 4050": 85,
    "rtx 3090 ti": 200, "rtx 3090": 185, "rtx 3080 ti": 180, "rtx 3080": 165, "rtx 3070 ti": 140, "rtx 3070": 130,
    "rtx 3060 ti": 115, "rtx 3060": 100, "rtx 3050": 75,
    "rtx 2080 ti": 140, "rtx 2080 super": 122, "rtx 2080": 115, "rtx 2070 super": 108, "rtx 2070": 97,
    "rtx 2060 super": 90, "rtx 2060": 80,
    # NVIDIA GTX
    "gtx 1660 ti": 70, "gtx 1660 super": 68, "gtx 1660": 63, "gtx 1650 super": 55, "gtx 1650": 45, "gtx 1630": 30,
    "gtx 1080 ti": 95, "gtx 1080": 78, "gtx 1070 ti": 72, "gtx 1070": 65, "gtx 1060": 50, "gtx 1050 ti": 30,
    "gtx 1050": 25, "gt 1030": 14, "gtx titan x": 60,
    "gtx 980 ti": 60, "gtx 980": 48, "gtx 970": 40, "gtx 960": 28, "gtx 950": 22,
    "gtx 780 ti": 38, "gtx 780": 33, "gtx 770": 27, "gtx 760": 22, "gtx 750 ti": 17, "gtx 750": 14,
    "gtx 690": 30, "gtx 680": 24, "gtx 670": 21, "gtx 660 ti": 19, "gtx 660": 17, "gtx 650 ti": 12, "gtx 650": 10,
    "gtx 590": 20, "gtx 580": 18, "gtx 570": 15, "gtx 560 ti": 12, "gtx 560": 11, "gtx 550 ti": 9,
    "gtx 480": 16, "gtx 470": 13, "gtx 460": 10, "gts 450": 7, "gtx 285": 8, "gtx 280": 7, "gtx 275": 7,
    "gtx 260": 6, "gts 250": 5, "9800 gtx": 5, "9800 gt": 5, "8800 gt": 5, "8800 gtx": 5,
    "gt 730": 5, "gt 710": 3, "gt 640": 6, "gt 630": 4, "gt 440": 4, "gt 430": 3,
    # AMD Radeon RX 9000/7000/6000/5000
    "rx 9070 xt": 210, "rx 9070": 185, "rx 9060 xt": 130,
    "rx 7900 xtx": 235, "rx 7900 xt": 205, "rx 7900 gre": 175, "rx 7800 xt": 160, "rx 7700 xt": 140,
    "rx 7600 xt": 105, "rx 7600": 100,
    "rx 6950 xt": 185, "rx 6900 xt": 175, "rx 6800 xt": 165, "rx 6800": 145, "rx 6750 xt": 125, "rx 6700 xt": 120,
    "rx 6700": 112, "rx 6650 xt": 102, "rx 6600 xt": 98, "rx 6600": 88, "rx 6500 xt": 50, "rx 6400": 40,
    "rx 5700 xt": 95, "rx 5700": 85, "rx 5600 xt": 78, "rx 5500 xt": 55, "rx 5500": 50,
    "rx 590": 54, "rx 580": 50, "rx 570": 43, "rx 560": 28, "rx 550": 15, "rx 480": 48, "rx 470": 42, "rx 460": 25,
    "rx vega 64": 70, "rx vega 56": 62, "vega 64": 70, "vega 56": 62, "radeon vii": 85,
    "r9 fury x": 52, "r9 fury": 48, "r9 nano": 46, "r9 390x": 45, "r9 390": 42, "r9 290x": 40, "r9 290": 37,
    "r9 380x": 32, "r9 380": 30, "r9 280x": 30, "r9 285": 28, "r9 280": 27, "r9 270x": 24, "r9 270": 21,
    "r7 370": 20, "r7 265": 18, "r7 260x": 17, "r7 360": 15, "r7 250": 8, "r7 240": 6,
    "hd 7990": 40, "hd 7970": 28, "hd 7950": 25, "hd 7870": 19, "hd 7850": 16, "hd 7790": 13, "hd 7770": 10, "hd 7750": 8,
    "hd 6990": 25, "hd 6970": 15, "hd 6950": 13, "hd 6870": 11, "hd 6850": 10, "hd 6790": 8, "hd 6770": 7,
    "hd 5970": 18, "hd 5870": 11, "hd 5850": 9, "hd 5770": 6, "hd 4870": 6, "hd 4850": 5,
    # Intel Arc / iGPU
    "arc b580": 115, "arc b570": 100, "arc a770": 100, "arc a750": 92, "arc a580": 80, "arc a380": 40, "arc a310": 28,
    "arc 140v": 38, "arc graphics": 30, "iris xe": 15, "iris plus": 9, "uhd 770": 8, "uhd 750": 8, "uhd 730": 7,
    "uhd 630": 6, "uhd 620": 4, "uhd 610": 3, "hd 630": 6, "hd 620": 4, "hd 530": 5, "hd 520": 4, "hd 4600": 4,
    "hd 4400": 3, "hd 4000": 2, "hd 3000": 1,
    # AMD iGPU / Handhelds
    "radeon 890m": 45, "radeon 880m": 40, "radeon 780m": 38, "radeon 760m": 30, "radeon 680m": 32, "radeon 660m": 24,
    "radeon 610m": 8, "vega 11": 14, "vega 10": 13, "vega 8": 12, "vega 7": 12, "vega 6": 10, "vega 3": 6,
    "custom gpu 0405": 22, "custom gpu 0932": 24,
}

# --------------------------------------------------------------------------- Prozessoren (i5-8400 = 100)
CPU_SCORES = {
    # Intel Core Ultra / 14.–12. Gen
    "ultra 9 285k": 245, "ultra 7 265k": 235, "ultra 5 245k": 210, "ultra 7 155h": 165, "ultra 7 258v": 150, "ultra 5 125h": 145,
    "i9 14900k": 245, "i9 14900": 230, "i7 14700k": 235, "i7 14700": 220, "i5 14600k": 215, "i5 14500": 190, "i5 14400": 175, "i3 14100": 140,
    "i9 13900k": 240, "i9 13900hx": 225, "i7 13700k": 225, "i7 13700h": 190, "i7 13700": 210, "i5 13600k": 210,
    "i5 13500": 185, "i5 13400": 170, "i5 13420h": 160, "i3 13100": 135,
    "i9 12900k": 220, "i9 12900h": 195, "i7 12700k": 205, "i7 12700h": 180, "i7 12700": 195, "i5 12600k": 190,
    "i5 12500": 165, "i5 12400": 160, "i5 12450h": 150, "i3 12100": 135, "i7 1260p": 140, "i5 1240p": 130,
    # 11.–8. Gen
    "i9 11900k": 165, "i7 11800h": 150, "i7 11700k": 160, "i7 11700": 150, "i5 11600k": 150, "i5 11400": 140,
    "i5 11400h": 135, "i7 1165g7": 95, "i5 1135g7": 85,
    "i9 10900k": 150, "i9 10850k": 148, "i7 10700k": 145, "i7 10700": 140, "i7 10750h": 115, "i5 10600k": 135,
    "i5 10400": 120, "i5 10300h": 100, "i3 10100": 100, "i7 10510u": 70, "i5 10210u": 62,
    "i9 9900k": 140, "i7 9700k": 135, "i7 9700": 130, "i7 9750h": 105, "i5 9600k": 120, "i5 9400": 110, "i5 9300h": 95, "i3 9100": 90,
    "i7 8700k": 130, "i7 8700": 120, "i7 8750h": 100, "i5 8600k": 115, "i5 8500": 105, "i5 8400": 100,
    "i5 8300h": 90, "i3 8100": 80, "i7 8550u": 65, "i5 8250u": 60,
    # 7.–2. Gen
    "i7 7700k": 100, "i7 7700": 92, "i7 7700hq": 75, "i5 7600k": 88, "i5 7500": 82, "i5 7400": 75, "i5 7300hq": 65, "i3 7100": 65,
    "i7 6700k": 92, "i7 6700": 88, "i7 6700hq": 72, "i5 6600k": 80, "i5 6500": 75, "i5 6400": 68, "i5 6300hq": 60, "i3 6100": 60,
    "i7 5775c": 85, "i7 5820k": 85, "i7 6800k": 90, "i7 6850k": 92, "i7 5930k": 87,
    "i7 4790k": 85, "i7 4790": 80, "i7 4770k": 80, "i7 4770": 78, "i7 4720hq": 65, "i7 4710hq": 63, "i5 4690k": 75,
    "i5 4690": 73, "i5 4670k": 73, "i5 4670": 72, "i5 4590": 70, "i5 4570": 68, "i5 4460": 64, "i5 4440": 62,
    "i5 4430": 60, "i3 4170": 54, "i3 4160": 52, "i3 4150": 51, "i3 4130": 50,
    "i7 4930k": 75, "i7 3970x": 72, "i7 3930k": 70, "i7 3820": 62,
    "i7 3770k": 72, "i7 3770": 70, "i5 3570k": 66, "i5 3570": 64, "i5 3550": 63, "i5 3470": 62, "i5 3450": 60,
    "i5 3350p": 57, "i5 3330": 56, "i3 3240": 48, "i3 3220": 46,
    "i7 2700k": 66, "i7 2600k": 64, "i7 2600": 62, "i5 2500k": 58, "i5 2500": 56, "i5 2400": 54, "i5 2320": 52,
    "i5 2300": 50, "i3 2120": 41, "i3 2100": 40,
    "i7 990x": 50, "i7 980x": 48, "i7 970": 45, "i7 960": 42, "i7 950": 40, "i7 930": 39, "i7 920": 38, "i7 870": 42,
    "i7 860": 40, "i5 760": 37, "i5 750": 35, "i5 670": 33, "i5 661": 31, "i5 650": 30, "i3 540": 27, "i3 530": 25,
    "core 2 quad q9650": 34, "core 2 quad q9550": 32, "core 2 quad q9450": 30, "core 2 quad q9400": 28,
    "core 2 quad q8400": 26, "core 2 quad q8200": 24, "core 2 quad q6700": 26, "core 2 quad q6600": 25,
    "q9650": 34, "q9550": 32, "q9450": 30, "q9400": 28, "q8400": 26, "q8200": 24, "q6700": 26, "q6600": 25,
    "core 2 duo e8600": 24, "core 2 duo e8500": 23, "core 2 duo e8400": 22, "core 2 duo e7500": 18, "core 2 duo e6850": 18,
    "core 2 duo e6750": 17, "core 2 duo e6600": 15, "core 2 duo e6400": 13, "e8400": 22, "e6600": 15,
    "pentium g4560": 55, "pentium g5400": 60, "pentium gold g6400": 72, "pentium g3258": 40, "pentium g3220": 32,
    "pentium dual core": 12, "pentium 4": 6,
    # AMD Ryzen 9000–1000
    "ryzen 9 9950x3d": 265, "ryzen 9 9950x": 245, "ryzen 9 9900x": 240, "ryzen 7 9800x3d": 270, "ryzen 7 9700x": 225,
    "ryzen 5 9600x": 215, "ryzen 5 9600": 205,
    "ryzen 9 7950x3d": 245, "ryzen 9 7950x": 230, "ryzen 9 7900x": 225, "ryzen 9 7900": 215, "ryzen 7 7800x3d": 250,
    "ryzen 7 7700x": 215, "ryzen 7 7700": 205, "ryzen 5 7600x": 205, "ryzen 5 7600": 195, "ryzen 5 7500f": 190,
    "ryzen 7 8700g": 185, "ryzen 5 8600g": 175, "ryzen 7 8845hs": 205, "ryzen 7 7840hs": 200, "ryzen 7 7840u": 175,
    "ryzen z1 extreme": 165, "ryzen z1": 140, "ryzen ai 9 hx 370": 205, "ryzen ai 9 365": 195,
    "ryzen 9 5950x": 175, "ryzen 9 5900x": 172, "ryzen 7 5800x3d": 200, "ryzen 7 5700x3d": 190, "ryzen 7 5800x": 165,
    "ryzen 7 5700x": 160, "ryzen 7 5700g": 145, "ryzen 7 5800h": 155, "ryzen 7 5800hs": 150, "ryzen 7 5700u": 110,
    "ryzen 5 5600x": 155, "ryzen 5 5600": 150, "ryzen 5 5600g": 135, "ryzen 5 5500": 135, "ryzen 5 5600h": 145,
    "ryzen 5 5500u": 100, "ryzen 7 6800h": 170, "ryzen 7 7735hs": 172, "ryzen 5 6600h": 160, "ryzen 7 7745hx": 205,
    "ryzen 9 3950x": 140, "ryzen 9 3900x": 138, "ryzen 7 3800x": 135, "ryzen 7 3700x": 132, "ryzen 5 3600x": 125,
    "ryzen 5 3600": 120, "ryzen 5 3500x": 112, "ryzen 3 3300x": 115, "ryzen 3 3100": 100, "ryzen 5 3400g": 95,
    "ryzen 3 3200g": 85, "ryzen 7 4800h": 125, "ryzen 5 4600h": 120, "ryzen 7 4700u": 95, "ryzen 5 4500u": 85,
    "ryzen 7 2700x": 110, "ryzen 7 2700": 105, "ryzen 5 2600x": 103, "ryzen 5 2600": 100, "ryzen 5 2400g": 85,
    "ryzen 3 2200g": 78, "ryzen 5 3550h": 82, "ryzen 7 3750h": 85,
    "ryzen 7 1800x": 98, "ryzen 7 1700x": 95, "ryzen 7 1700": 92, "ryzen 5 1600x": 92, "ryzen 5 1600": 88,
    "ryzen 5 1500x": 82, "ryzen 5 1400": 75, "ryzen 3 1300x": 70, "ryzen 3 1200": 65,
    "threadripper 1950x": 100, "threadripper 2950x": 110, "threadripper 3970x": 140,
    "fx 9590": 55, "fx 9370": 52, "fx 8370": 51, "fx 8350": 50, "fx 8320": 46, "fx 8300": 45, "fx 8150": 42,
    "fx 6350": 40, "fx 6300": 38, "fx 6100": 33, "fx 4350": 30, "fx 4300": 28, "fx 4100": 24,
    "phenom ii x6 1100t": 35, "phenom ii x6 1090t": 33, "phenom ii x6 1055t": 31, "phenom ii x4 980": 32,
    "phenom ii x4 965": 30, "phenom ii x4 955": 29, "phenom ii x4 945": 27, "phenom ii x4 940": 26,
    "phenom ii x2": 15, "athlon ii x4 640": 22, "athlon ii x4 630": 21, "athlon ii x4 620": 19, "athlon ii x2": 12,
    "athlon 64 x2": 8, "athlon x4 860k": 32, "athlon x4 760k": 30, "athlon 3000g": 55, "athlon 200ge": 52,
    "a10 7850k": 35, "a10 7800": 33, "a10 6800k": 30, "a10 5800k": 28, "a8 7600": 30, "a8 6600k": 28, "a8 5600k": 25,
    "a6 7400k": 20, "a6 6400k": 18, "a4 6300": 12, "custom apu 0405": 70, "custom apu 0932": 75,
}

_NOISE = re.compile(r"\b(nvidia|geforce|amd|radeon\s*\(tm\)|intel|corporation|series|graphics card|graphics|processor|cpu|"
                    r"with radeon graphics|\(r\)|\(tm\)|tm|r)\b|[®™©]", re.I)


def _norm(text: str) -> str:
    t = (text or "").lower()
    t = t.replace("core™", "core ").replace("core(tm)", "core ")
    t = re.sub(r"[®™©]|\(r\)|\(tm\)", " ", t)
    t = re.sub(r"\b(nvidia|geforce|intel|corporation|series)\b", " ", t)
    t = re.sub(r"\bamd\b", " ", t)
    t = re.sub(r"\bcore\s+(?=i[3579]\b)", "", t)          # "core i5" -> "i5"
    t = re.sub(r"\b(i[3579])[\s-]+(\d{3,5}[a-z]{0,2})", r"\1 \2", t)  # i5-8400 -> i5 8400
    t = re.sub(r"\bradeon\s+(?=(rx|r[579]|hd|vii|pro)\b)", "", t)
    t = re.sub(r"\bradeon\s+(?=\d{3}m\b)", "radeon ", t)
    t = re.sub(r"(\d)(ti|xt|xtx|super)\b", r"\1 \2", t)   # 1080ti -> 1080 ti
    t = re.sub(r"\bcore\s+ultra\b", "ultra", t)
    t = re.sub(r"\b(uhd|hd|iris xe|iris plus|iris)\s+graphics\s+(\d{3,4})\b", r"\1 \2", t)
    t = re.sub(r"[-_/,;()|+]", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def _compile(table):
    keys = sorted(table, key=len, reverse=True)
    return [(k, re.compile(r"(?<![a-z0-9])" + re.escape(k).replace(r"\ ", r"\s?") + r"(?![0-9])")) for k in keys]


_GPU_RE = _compile(GPU_SCORES)
_CPU_RE = _compile(CPU_SCORES)


def find_models(text: str, kind: str):
    """Alle bekannten Modelle in einem Text, längste Namen zuerst (damit 'rtx 3060 ti' nicht als 'rtx 3060' zählt)."""
    t = _norm(text)
    table, regs = (GPU_SCORES, _GPU_RE) if kind == "gpu" else (CPU_SCORES, _CPU_RE)
    found = []
    for key, rx in regs:
        m = rx.search(t)
        if m:
            found.append((key, table[key]))
            t = t[:m.start()] + " # " + t[m.end():]
    return found


def gpu_score(name: str):
    models = find_models(name, "gpu")
    if not models:
        return None
    score = models[0][1]
    if re.search(r"laptop|mobile|max-?q|\bm\b", name or "", re.I) and score > 30:
        score = round(score * 0.8)
    return score


def cpu_score(name: str):
    models = find_models(name, "cpu")
    return models[0][1] if models else None


# --------------------------------------------------------------------------- Dein PC
def _ps_json(cmd: str):
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    out = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", cmd],
                         capture_output=True, text=True, timeout=25, creationflags=flags)
    return json.loads(out.stdout or "null")


def _vram_from_registry():
    """Win32_VideoController.AdapterRAM ist auf 4 GB begrenzt – die Registry kennt den echten Wert."""
    result = {}
    if not winreg:
        return result
    base = r"SYSTEM\ControlSet001\Control\Class\{4d36e968-e325-11ce-bfc1-08002be10318}"
    try:
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, base) as root:
            i = 0
            while True:
                try:
                    sub = winreg.EnumKey(root, i)
                    i += 1
                except OSError:
                    break
                try:
                    with winreg.OpenKey(root, sub) as k:
                        desc = winreg.QueryValueEx(k, "DriverDesc")[0]
                        val = winreg.QueryValueEx(k, "HardwareInformation.qwMemorySize")[0]
                        if isinstance(val, bytes):
                            val = int.from_bytes(val[:8], "little")
                        result[desc] = int(val)
                except OSError:
                    continue
    except OSError:
        pass
    return result


def detect_hardware() -> dict:
    hw = {"cpu": None, "gpu": None, "ram_gb": None, "vram_gb": None, "os": None, "gpus": [], "detected": False}
    if os.name != "nt":
        return hw
    try:
        data = _ps_json(
            "$c=Get-CimInstance Win32_Processor|Select-Object -First 1 Name,NumberOfCores,NumberOfLogicalProcessors;"
            "$g=@(Get-CimInstance Win32_VideoController|Select-Object Name,AdapterRAM);"
            "$m=(Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory;"
            "$o=(Get-CimInstance Win32_OperatingSystem).Caption;"
            "@{cpu=$c;gpu=$g;ram=$m;os=$o}|ConvertTo-Json -Depth 3 -Compress")
    except Exception:
        return hw
    if not data:
        return hw
    cpu = data.get("cpu") or {}
    hw["cpu"] = re.sub(r"\s+", " ", (cpu.get("Name") or "")).strip() or None
    hw["cores"] = cpu.get("NumberOfCores")
    hw["threads"] = cpu.get("NumberOfLogicalProcessors")
    if data.get("ram"):
        hw["ram_gb"] = round(int(data["ram"]) / 1024 ** 3)
    hw["os"] = data.get("os")
    vram = _vram_from_registry()
    gpus = []
    for g in data.get("gpu") or []:
        name = (g.get("Name") or "").strip()
        if not name or re.search(r"basic display|remote|virtual|parsec|meta", name, re.I):
            continue
        mem = vram.get(name) or g.get("AdapterRAM") or 0
        gpus.append({"name": name, "vram_gb": round(int(mem) / 1024 ** 3, 1) if mem else None, "score": gpu_score(name)})
    gpus.sort(key=lambda g: g["score"] or 0, reverse=True)  # stärkste (meist dedizierte) Karte zuerst
    hw["gpus"] = gpus
    if gpus:
        hw["gpu"] = gpus[0]["name"]
        hw["vram_gb"] = gpus[0]["vram_gb"]
    hw["detected"] = True
    return hw


def system_profile(hw: dict, overrides: dict | None = None) -> dict:
    o = overrides or {}
    cpu = (o.get("cpu") or "").strip() or hw.get("cpu")
    gpu = (o.get("gpu") or "").strip() or hw.get("gpu")
    ram = o.get("ram_gb") or hw.get("ram_gb")
    try:
        ram = float(ram) if ram else None
    except (TypeError, ValueError):
        ram = None
    return {"cpu": cpu, "gpu": gpu, "ram_gb": ram, "vram_gb": hw.get("vram_gb"),
            "cpu_score": cpu_score(cpu or ""), "gpu_score": gpu_score(gpu or ""),
            "os": hw.get("os"), "detected": hw.get("detected", False)}


# --------------------------------------------------------------------------- Anforderungen lesen
_LABELS = {
    "cpu": r"(processor|prozessor|cpu)",
    "gpu": r"(graphics|grafik|grafikkarte|video card|gpu)",
    "ram": r"(memory|arbeitsspeicher|ram)",
    "storage": r"(storage|speicherplatz|hard drive|festplatte)",
    "os": r"(os|betriebssystem)",
}


def _fields(req_html: str) -> dict:
    text = re.sub(r"<br\s*/?>|</li>", "\n", req_html or "", flags=re.I)
    text = re.sub(r"<[^>]+>", "", text)
    out = {}
    for line in text.splitlines():
        m = re.match(r"\s*([^:]{2,30}):\s*(.+)", line)
        if not m:
            continue
        label, value = m.group(1).strip().lower(), m.group(2).strip()
        for key, rx in _LABELS.items():
            if key not in out and re.fullmatch(rx + r"( \(.*\))?", label):
                out[key] = value
    return out


def _gb(text: str):
    m = re.search(r"(\d+(?:[.,]\d+)?)\s*(gb|mb|tb)", text or "", re.I)
    if not m:
        return None
    v = float(m.group(1).replace(",", "."))
    unit = m.group(2).lower()
    return v / 1024 if unit == "mb" else v * 1024 if unit == "tb" else v


def parse_requirements(req_html: str) -> dict | None:
    if not req_html:
        return None
    f = _fields(req_html)
    if not f:
        return None
    gpus = find_models(f.get("gpu", ""), "gpu")
    cpus = find_models(f.get("cpu", ""), "cpu")
    vram = None
    vm = re.search(r"(\d+(?:[.,]\d+)?)\s*(gb|mb)\s*(vram|video|of vram|grafikspeicher|dedicated)", f.get("gpu", ""), re.I)
    if vm:
        vram = _gb(vm.group(0))
    return {
        "cpu_text": f.get("cpu"), "gpu_text": f.get("gpu"), "ram_text": f.get("ram"), "storage_text": f.get("storage"),
        # Wenn mehrere Modelle genannt werden ("GTX 1060 oder RX 580"), reicht das schwächere
        "cpu_score": min((s for _, s in cpus), default=None),
        "gpu_score": min((s for _, s in gpus), default=None),
        "ram_gb": _gb(f.get("ram", "")),
        "vram_gb": vram,
        "storage_gb": _gb(f.get("storage", "")),
    }


# --------------------------------------------------------------------------- Einschätzung
VERDICTS = {
    "great": ("Läuft hervorragend", "Hohe bis maximale Details, 60+ FPS in 1080p"),
    "good": ("Läuft flüssig", "Empfohlene Anforderungen erfüllt – hohe Details, ~60 FPS in 1080p"),
    "ok": ("Spielbar", "Mindestanforderungen erfüllt – mittlere bis niedrige Details, ~30–60 FPS"),
    "low": ("Knapp", "Etwas unter dem Minimum – niedrige Details, kann ruckeln"),
    "no": ("Läuft wahrscheinlich nicht", "Deutlich unter den Mindestanforderungen"),
    "unknown": ("Keine Einschätzung", "Für dieses Spiel oder deinen PC fehlen Angaben"),
}


def _ratio(mine, need):
    if mine is None or not need:
        return None
    return mine / need


def evaluate(system: dict, minimum: dict | None, recommended: dict | None) -> dict:
    parts = []
    levels = []
    for comp, label in (("gpu", "Grafikkarte"), ("cpu", "Prozessor"), ("ram", "Arbeitsspeicher")):
        key = "ram_gb" if comp == "ram" else f"{comp}_score"
        mine = system.get(key)
        need_min = (minimum or {}).get(key)
        need_rec = (recommended or {}).get(key)
        r_min, r_rec = _ratio(mine, need_min), _ratio(mine, need_rec)
        if r_rec is not None and r_rec >= 1:
            lvl = "great" if (comp == "gpu" and r_rec >= 1.5) else "good"
        elif r_min is not None and r_min >= 1:
            lvl = "ok"
        elif r_min is not None:
            lvl = "low" if r_min >= (0.75 if comp != "ram" else 0.99) else "no"
        elif r_rec is not None:
            lvl = "ok" if r_rec >= 0.7 else "low"
        else:
            lvl = None
        if lvl:
            levels.append((comp, lvl))
        parts.append({"key": comp, "label": label, "mine": mine, "min": need_min, "rec": need_rec, "level": lvl,
                      "min_text": (minimum or {}).get(f"{comp}_text"), "rec_text": (recommended or {}).get(f"{comp}_text")})
    order = ["no", "low", "ok", "good", "great"]
    gpu_known = any(c == "gpu" for c, _ in levels)
    if not levels or (not gpu_known and system.get("gpu_score") is None):
        overall = "unknown"
    else:
        overall = min((lvl for _, lvl in levels), key=order.index)
        if overall == "great" and not gpu_known:
            overall = "good"
    title, text = VERDICTS[overall]
    return {"level": overall, "title": title, "text": text, "parts": parts,
            "storage": (recommended or minimum or {}).get("storage_text")}
