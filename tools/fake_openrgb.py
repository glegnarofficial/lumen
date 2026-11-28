"""Nachgebauter OpenRGB-SDK-Server (Protokoll 0) für den Selbsttest des RGB-Plugins."""
import socket, struct, threading
def s(x): b=x.encode()+b"\0"; return struct.pack("<H",len(b))+b
def controller(name, kind, nleds, nmodes=2, zones=((3,False),(2,True))):
    d=struct.pack("<i",kind)+s(name)+s("desc")+s("1.0")+s("SN")+s("HID: x")
    d+=struct.pack("<H",nmodes)+struct.pack("<i",0)
    for m in range(nmodes):
        d+=s(f"Mode{m}")+struct.pack("<iIIIIIIII",m,0,0,0,0,0,0,0,0)
        d+=struct.pack("<H",2)+b"\x01\x02\x03\x00"*2
    d+=struct.pack("<H",len(zones))
    for zl,matrix in zones:
        d+=s("Zone")+struct.pack("<iIII",1,zl,zl,zl)
        if matrix:
            h,w=1,zl; d+=struct.pack("<H",w*h*4+8)+struct.pack("<II",h,w)+b"\0\0\0\0"*(w*h)
        else: d+=struct.pack("<H",0)
    d+=struct.pack("<H",nleds)+b"".join(s(f"LED{i}")+struct.pack("<I",i) for i in range(nleds))
    d+=struct.pack("<H",nleds)+b"\0\0\0\0"*nleds
    return struct.pack("<I",len(d)+4)+d
DEVS=[("ASUS ROG STRIX B550-F",0,5),("NVIDIA RTX 2070 SUPER",2,3),("Corsair Lighting Node",4,24)]
LOG=[]
def handle(c):
    def rx(n):
        b=b""
        while len(b)<n:
            x=c.recv(n-len(b))
            if not x: raise EOFError
            b+=x
        return b
    try:
        while True:
            h=rx(16); assert h[:4]==b"ORGB"
            dev,pid,size=struct.unpack("<III",h[4:]); body=rx(size) if size else b""
            LOG.append((dev,pid,len(body)))
            if pid==0: c.sendall(b"ORGB"+struct.pack("<III",0,0,4)+struct.pack("<I",len(DEVS)))
            elif pid==1:
                d=controller(*DEVS[dev]); c.sendall(b"ORGB"+struct.pack("<III",dev,1,len(d))+d)
            elif pid==1050:
                ds,n=struct.unpack_from("<IH",body); assert ds==len(body) and n==DEVS[dev][2], (ds,len(body),n)
    except EOFError: pass
def serve(port=6742):
    srv=socket.socket(); srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR,1); srv.bind(("127.0.0.1",port)); srv.listen()
    def loop():
        while True:
            c,_=srv.accept(); threading.Thread(target=handle,args=(c,),daemon=True).start()
    threading.Thread(target=loop,daemon=True).start()
