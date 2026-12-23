"""Pone un server VISIBLE y primero en servers.dat (NBT sin comprimir) sin tocar los demas.
uso: lista_servers.py <servers.dat> <nombre> <ip:puerto>     (deja copia .antes-lista la primera vez)
     lista_servers.py --ver <servers.dat>"""
import os, shutil, struct, sys


def leer(b):
    i = 0

    def u(f):
        nonlocal i
        n = struct.calcsize(f)
        v = struct.unpack(f, b[i:i + n])[0]
        i += n
        return v

    def texto():
        nonlocal i
        n = u(">H")
        s = b[i:i + n]
        i += n
        return s

    def carga(t):
        nonlocal i
        if t in (1, 2, 3, 4, 5, 6):
            return u({1: ">b", 2: ">h", 3: ">i", 4: ">q", 5: ">f", 6: ">d"}[t])
        if t == 7:
            n = u(">i"); v = b[i:i + n]; i += n
            return v
        if t == 8:
            return texto()
        if t == 9:
            s = u(">b"); n = u(">i")
            return (s, [carga(s) for _ in range(n)])
        if t == 10:
            c = []
            while True:
                s = u(">b")
                if s == 0:
                    return c
                k = texto()
                c.append((s, k, carga(s)))
        raise ValueError(f"tipo NBT {t}")
    t = u(">b"); k = texto(); v = carga(t)
    assert (t, k, i) == (10, b"", len(b)), "no es un servers.dat entendible"
    return v


def escribir(v):
    def texto(s):
        return struct.pack(">H", len(s)) + s

    def carga(t, v):
        if t in (1, 2, 3, 4, 5, 6):
            return struct.pack({1: ">b", 2: ">h", 3: ">i", 4: ">q", 5: ">f", 6: ">d"}[t], v)
        if t == 7:
            return struct.pack(">i", len(v)) + v
        if t == 8:
            return texto(v)
        if t == 9:
            return struct.pack(">bi", v[0], len(v[1])) + b"".join(carga(v[0], x) for x in v[1])
        return b"".join(struct.pack(">b", s) + texto(k) + carga(s, x) for s, k, x in v) + b"\0"
    return b"\x0a\0\0" + carga(10, v)


def campo(c, k):
    return next((x for _, n, x in c if n == k), None)


def ver(ruta):
    for _, k, v in leer(open(ruta, "rb").read()):
        for c in v[1]:
            print("  ", campo(c, b"name").decode(), "|", campo(c, b"ip").decode(), "| oculto" if campo(c, b"hidden") else "| visible")


if sys.argv[1] == "--ver":
    ver(sys.argv[2])
else:
    ruta, nombre, ip = sys.argv[1], sys.argv[2].encode(), sys.argv[3].encode()
    viejo = open(ruta, "rb").read()
    raiz = leer(viejo)
    assert escribir(raiz) == viejo, "la vuelta no da los mismos bytes: no escribo"
    if not os.path.exists(ruta + ".antes-lista"):
        shutil.copy2(ruta, ruta + ".antes-lista")
    otros = [c for c in campo(raiz, b"servers")[1] if campo(c, b"ip") != ip]
    nuevo = [(8, b"name", nombre), (8, b"ip", ip), (1, b"hidden", 0)]
    raiz = [(t, k, (10, [nuevo] + otros) if k == b"servers" else v) for t, k, v in raiz]
    open(ruta, "wb").write(escribir(raiz))
    ver(ruta)
