import importlib.util
import os
import struct

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("lumen_sensors", os.path.join(ROOT, "plugins", "temps", "sensors.py"))
S = importlib.util.module_from_spec(spec)
spec.loader.exec_module(S)


def leaf(text, val, sid, mn="", mx=""):
    return {"Text": text, "Value": val, "Min": mn, "Max": mx, "SensorId": sid, "Children": [], "ImageURL": ""}


def grp(text, kids):
    return {"Text": text, "ImageURL": f"images/{text.lower()}.png", "Children": kids, "Value": ""}


LHM = {"Text": "Sensor", "Children": [{"Text": "GLEGNAR-PC", "ImageURL": "images_icon/computer.png", "Children": [
    {"Text": "Gigabyte B550 GAMING X V2", "ImageURL": "images_icon/mainboard.png", "Children": [
        {"Text": "ITE IT8688E", "ImageURL": "images_icon/chip.png", "Children": [
            grp("Temperatures", [leaf("System #1", "38,0 °C", "/lpc/it8688e/0/temperature/0"),
                                 leaf("Chipset", "51.0 °C", "/lpc/it8688e/0/temperature/2"),
                                 leaf("CPU", "61.0 °C", "/lpc/it8688e/0/temperature/1")]),
            grp("Fans", [leaf("CPU Fan", "1012 RPM", "/lpc/it8688e/0/fan/0"), leaf("System Fan #1", "0 RPM", "/lpc/it8688e/0/fan/1")]),
            grp("Controls", [leaf("CPU Fan", "42.0 %", "/lpc/it8688e/0/control/0")])]}]},
    {"Text": "AMD Ryzen 7 5800X", "ImageURL": "images_icon/cpu.png", "Children": [
        grp("Temperatures", [leaf("Core (Tctl/Tdie)", "64.5 °C", "/amdcpu/0/temperature/2", "35.0 °C", "88.1 °C"),
                             leaf("CCD1 (Tdie)", "60.0 °C", "/amdcpu/0/temperature/3")]),
        grp("Load", [leaf("CPU Total", "23.0 %", "/amdcpu/0/load/0")]),
        grp("Powers", [leaf("Package", "61.2 W", "/amdcpu/0/power/0")])]},
    {"Text": "NVIDIA GeForce RTX 2070", "ImageURL": "images_icon/nvidia.png", "Children": [
        grp("Temperatures", [leaf("GPU Core", "55.0 °C", "/gpu-nvidia/0/temperature/0"), leaf("GPU Hot Spot", "67.0 °C", "/gpu-nvidia/0/temperature/2")]),
        grp("Fans", [leaf("GPU Fan 1", "1500 RPM", "/gpu-nvidia/0/fan/1")])]},
    {"Text": "Samsung SSD 970 EVO Plus 1TB", "ImageURL": "images_icon/hdd.png", "Children": [
        grp("Temperatures", [leaf("Composite Temperature", "44.0 °C", "/nvme/0/temperature/0")])]},
]}]}


def test_lhm_and_summary():
    s = S.parse_lhm_json(LHM)
    by = {x["id"]: x for x in s}
    assert by["/amdcpu/0/temperature/2"]["group"] == "cpu" and by["/amdcpu/0/temperature/2"]["max"] == 88.1
    assert by["/lpc/it8688e/0/temperature/0"]["group"] == "board" and by["/lpc/it8688e/0/temperature/0"]["value"] == 38.0
    assert by["/gpu-nvidia/0/temperature/0"]["hw"] == "NVIDIA GeForce RTX 2070" and by["/gpu-nvidia/0/temperature/0"]["group"] == "gpu"
    assert by["/nvme/0/temperature/0"]["group"] == "drive"
    assert by["/lpc/it8688e/0/fan/0"]["kind"] == "fan" and by["/lpc/it8688e/0/control/0"]["kind"] == "fanpct"
    assert by["/amdcpu/0/load/0"]["kind"] == "load" and by["/amdcpu/0/power/0"]["kind"] == "power"
    sm = S.summary(s)
    assert sm["cpu"]["name"] == "Core (Tctl/Tdie)" and sm["gpu"]["name"] == "GPU Core"
    assert sm["board"]["name"] in ("System #1", "Chipset") and sm["drive"]["value"] == 44.0
    assert sm["gpu_hotspot"]["value"] == 67.0


def _hwinfo_buf():
    hdr = struct.Struct("<4sII q IIIIII")
    sens = []
    for name in ("CPU [#0]: AMD Ryzen 7 5800X: Enhanced", "GPU [#0]: NVIDIA GeForce RTX 2070", "S.M.A.R.T.: Samsung SSD 970 EVO"):
        b = name.encode()
        sens.append(struct.pack("<II", 0, 0) + b.ljust(128, b"\0") + b"".ljust(128, b"\0"))
    rd = struct.Struct("<III128s128s16sdddd")
    rows = [(1, 0, 1, b"CPU (Tctl/Tdie)", 63.25), (1, 1, 2, b"GPU Temperature", 51.0), (3, 1, 3, b"GPU Fan1", 1450.0),
            (7, 0, 4, b"Total CPU Usage", 12.0), (2, 0, 5, b"Vcore", 1.2), (1, 2, 6, b"Drive Temperature", 40.0)]
    reads = [rd.pack(t, si, rid, lab, b"", b"", v, v - 5, v + 5, v) for t, si, rid, lab, v in rows]
    s_off = hdr.size
    s_size = len(sens[0])
    r_off = s_off + s_size * len(sens)
    return hdr.pack(b"SiWH", 2, 0, 0, s_off, s_size, len(sens), r_off, rd.size, len(reads)) + b"".join(sens) + b"".join(reads)


def test_hwinfo():
    s = S.parse_hwinfo(_hwinfo_buf())
    names = {x["name"]: x for x in s}
    assert names["CPU (Tctl/Tdie)"]["group"] == "cpu" and names["CPU (Tctl/Tdie)"]["value"] == 63.2
    assert names["GPU Temperature"]["group"] == "gpu" and names["GPU Fan1"]["kind"] == "fan"
    assert names["Drive Temperature"]["group"] == "drive"
    assert "Vcore" not in names
    assert S.summary(s)["cpu"]["name"] == "CPU (Tctl/Tdie)"
    assert S.parse_hwinfo(b"DEAD" + b"\0" * 60) == []


def test_nvidia_acpi_wmi():
    n = S.parse_nvidia("NVIDIA GeForce RTX 2070, 58, 41, 97, 175.30\n")
    assert [x["kind"] for x in n] == ["temp", "fanpct", "load", "power"] and n[0]["group"] == "gpu"
    assert S.parse_nvidia("NVIDIA GeForce RTX 2070, 58, [N/A], 3, [N/A]")[0]["value"] == 58
    a = S.parse_acpi([{"Name": r"\_TZ.TZ00", "HighPrecisionTemperature": 3132, "Temperature": 313}])
    assert a and abs(a[0]["value"] - 40.0) < 0.2 and a[0]["group"] == "board"
    w = S.parse_lhm_wmi([{"Identifier": "/amdcpu/0/temperature/2", "Name": "Core (Tctl/Tdie)", "SensorType": "Temperature",
                          "Value": 61.5, "Min": 40, "Max": 80, "Hw": "AMD Ryzen 7 5800X"},
                         {"Identifier": "/lpc/it8688e/0/fan/0", "Name": "CPU Fan", "SensorType": "Fan", "Value": 900, "Hw": "ITE IT8688E"},
                         {"Identifier": "/amdcpu/0/voltage/0", "Name": "Core", "SensorType": "Voltage", "Value": 1.2, "Hw": "AMD"}])
    assert len(w) == 2 and w[0]["group"] == "cpu" and w[1]["group"] == "board"


def test_reader_fallbacks():
    class R:
        def __init__(self, out, code=0):
            self.stdout, self.returncode = out, code

    def run(cmd, timeout=8):
        if cmd[0] == "nvidia-smi":
            return R("NVIDIA GeForce RTX 2070, 50, 30, 5, 20")
        raise FileNotFoundError(cmd[0])

    def http(url, timeout=2):
        raise OSError("refused")

    rd = S.Reader(run=run, http_json=http)
    out = rd.read()
    assert rd.source == "nvidia-smi" and S.summary(out)["gpu"]["value"] == 50
    rd2 = S.Reader(run=run, http_json=lambda url, timeout=2: LHM, processes=lambda: [r"C:\\LHM\\LibreHardwareMonitor.exe"])
    out2 = rd2.read()
    assert rd2.sources == ["LibreHardwareMonitor"] and "cpu" in S.summary(out2)
