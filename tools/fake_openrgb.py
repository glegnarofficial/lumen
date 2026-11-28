"""Nachgebauter OpenRGB-SDK-Server (Protokoll 0) für den Selbsttest des RGB-Plugins."""
import socket
import struct
import threading


def s(x):
    b = x.encode() + b"\0"
    return struct.pack("<H", len(b)) + b


# Gerät: Name, Typ, Zonen [(Name, min, max, count, matrix)]
DEVS = [
    ["B550 GAMING X V2", 0, [["JRGB", 3, 3, 3, False], ["D_LED1", 0, 240, 0, False], ["D_LED2", 0, 240, 0, False]]],
    ["MSI GeForce RTX 2070 Gaming Z", 2, [["GPU", 3, 3, 3, True]]],
    ["Corsair Lighting Node", 4, [["Kanal 1", 24, 24, 24, False]]],
]
LOG = []


def controller(name, kind, zones, nmodes=2):
    nleds = sum(z[3] for z in zones)
    d = struct.pack("<i", kind) + s(name) + s("desc") + s("1.0") + s("SN") + s("HID: x")
    d += struct.pack("<H", nmodes) + struct.pack("<i", 0)
    for m in range(nmodes):
        d += s(f"Mode{m}") + struct.pack("<iIIIIIIII", m, 0, 0, 0, 0, 0, 0, 0, 0)
        d += struct.pack("<H", 2) + b"\x01\x02\x03\x00" * 2
    d += struct.pack("<H", len(zones))
    for zname, zmin, zmax, zcount, matrix in zones:
        d += s(zname) + struct.pack("<iIII", 1, zmin, zmax, zcount)
        if matrix and zcount:
            h, w = 1, zcount
            d += struct.pack("<H", w * h * 4 + 8) + struct.pack("<II", h, w) + b"\0\0\0\0" * (w * h)
        else:
            d += struct.pack("<H", 0)
    d += struct.pack("<H", nleds) + b"".join(s(f"LED{i}") + struct.pack("<I", i) for i in range(nleds))
    d += struct.pack("<H", nleds) + b"\0\0\0\0" * nleds
    return struct.pack("<I", len(d) + 4) + d


def handle(c):
    def rx(n):
        b = b""
        while len(b) < n:
            x = c.recv(n - len(b))
            if not x:
                raise EOFError
            b += x
        return b
    try:
        while True:
            h = rx(16)
            assert h[:4] == b"ORGB"
            dev, pid, size = struct.unpack("<III", h[4:])
            body = rx(size) if size else b""
            LOG.append((dev, pid, len(body)))
            if pid == 0:
                c.sendall(b"ORGB" + struct.pack("<III", 0, 0, 4) + struct.pack("<I", len(DEVS)))
            elif pid == 1:
                d = controller(*DEVS[dev])
                c.sendall(b"ORGB" + struct.pack("<III", dev, 1, len(d)) + d)
            elif pid == 1000:
                zone, new = struct.unpack("<ii", body)
                DEVS[dev][2][zone][3] = new
            elif pid == 1050:
                ds, n = struct.unpack_from("<IH", body)
                expected = sum(z[3] for z in DEVS[dev][2])
                LOG.append((dev, "leds_ok" if ds == len(body) and n == expected else "leds_bad", n))
    except (EOFError, OSError):
        pass


def serve(port=6742):
    srv = socket.socket()
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind(("127.0.0.1", port))
    srv.listen()

    def loop():
        while True:
            c, _ = srv.accept()
            threading.Thread(target=handle, args=(c,), daemon=True).start()
    threading.Thread(target=loop, daemon=True).start()
