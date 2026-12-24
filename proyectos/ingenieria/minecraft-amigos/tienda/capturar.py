"""Una foto de la ventana del programa, sin tocar el publicado ni abrir el juego: compila la copia de prueba de
probar_jugar.py contra una Casa de mentira que repite a la de verdad, y le cambia a un mundo lo que se quiera mostrar.

  python tienda/capturar.py salida.png [mundo] ["{json que pisa los datos del mundo}"] [segundos] [pestana]
Con pestana (Mods o Ajustes) la aprieta antes de la foto; la copia tiene los ajustes de verdad de la instancia de esta maquina.
"""
import ctypes, ctypes.wintypes as w, json, os, shutil, subprocess, sys, tempfile, threading, time
from http.server import ThreadingHTTPServer

import probar_jugar as J

def foto(h, salida):
    """PrintWindow: la ventana entera aunque este tapada."""
    u, g = ctypes.windll.user32, ctypes.windll.gdi32
    for f, r, a in ((u.GetWindowDC, w.HDC, [w.HWND]), (g.CreateCompatibleDC, w.HDC, [w.HDC]), (g.CreateCompatibleBitmap, w.HBITMAP, [w.HDC, ctypes.c_int, ctypes.c_int]),
                    (g.SelectObject, w.HGDIOBJ, [w.HDC, w.HGDIOBJ]), (u.PrintWindow, w.BOOL, [w.HWND, w.HDC, ctypes.c_uint]),
                    (g.GetDIBits, ctypes.c_int, [w.HDC, w.HBITMAP, w.UINT, w.UINT, ctypes.c_void_p, ctypes.c_void_p, w.UINT])):
        f.restype, f.argtypes = r, a
    rc = w.RECT(); u.GetWindowRect(h, ctypes.byref(rc))
    an, al = rc.right - rc.left, rc.bottom - rc.top
    dc = u.GetWindowDC(h); m = g.CreateCompatibleDC(dc); b = g.CreateCompatibleBitmap(dc, an, al)
    g.SelectObject(m, b); u.PrintWindow(h, m, 2)
    cab = (ctypes.c_uint32 * 10)(40, an, ctypes.c_uint32(-al & 0xFFFFFFFF).value, 1 | (32 << 16), 0, 0, 0, 0, 0, 0)
    px = ctypes.create_string_buffer(an * al * 4)
    g.GetDIBits(m, b, 0, al, px, cab, 0)
    import struct, zlib
    filas = bytearray()
    for y in range(al):   # BGRA -> RGB, con el filtro 0 de PNG
        f = px.raw[y * an * 4:(y + 1) * an * 4]
        r = bytearray(an * 3); r[0::3], r[1::3], r[2::3] = f[2::4], f[1::4], f[0::4]
        filas += b"\0" + r
    trozo = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    open(salida, "wb").write(b"\x89PNG\r\n\x1a\n" + trozo(b"IHDR", struct.pack(">IIBBBBB", an, al, 8, 2, 0, 0, 0)) + trozo(b"IDAT", zlib.compress(bytes(filas), 6)) + trozo(b"IEND", b""))


def main():
    salida, mundo = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "conejito"
    pisa = json.loads(sys.argv[3]) if len(sys.argv) > 3 else {}
    espera = float(sys.argv[4]) if len(sys.argv) > 4 else 6

    def cambia(x):
        for m in x["mundos"]:
            if m["id"] == mundo:
                m.update(pisa)
        return x
    J.Falsa.cambia = staticmethod(cambia)
    pestana = sys.argv[5] if len(sys.argv) > 5 else None

    def do_GET(self, normal=J.Falsa.do_GET):
        if self.path.endswith("/reglas"):   # leido aca: la Casa prendida puede ser de antes de esta pagina
            import reglas
            return self._json(dict(reglas.leer(self.path.split("/")[3]), ok=True))
        return normal(self)
    J.Falsa.do_GET = do_GET
    d = tempfile.mkdtemp(prefix="mc-foto-")
    s = ThreadingHTTPServer(("127.0.0.1", 8783), J.Falsa)
    s.handle_error = lambda *a: None
    threading.Thread(target=s.serve_forever, daemon=True).start()
    try:
        J.compilar(d)
        os.makedirs(os.path.join(d, "PrismLauncher"))
        json.dump({"accounts": [{"profile": {"name": "fran"}}]}, open(os.path.join(d, "PrismLauncher", "accounts.json"), "w"))
        open(os.path.join(d, "lanzador.ini"), "w").write(f"{mundo}\nfran\nnormal\nauto\n")
        m = next(x for x in json.loads(J.get("/api/mundos"))["mundos"] if x["id"] == mundo)
        inst = os.path.join("PrismLauncher", "instances", m["instancia"] or m["nombre"], ".minecraft")
        for f in ("options.txt", r"config\iris.properties", "shaderpacks", "resourcepacks", r"quickskin\uploads\skins"):
            a, b = os.path.join(os.environ["APPDATA"], inst, f), os.path.join(d, inst, f)
            os.makedirs(os.path.dirname(b), exist_ok=True)
            if os.path.isdir(a):
                os.makedirs(b)
                for n in os.listdir(a):
                    open(os.path.join(b, n), "w").close()   # el nombre alcanza
            elif os.path.exists(a):
                shutil.copy2(a, b)
        p = subprocess.Popen([os.path.join(d, "Minecraft.exe")])
        try:
            time.sleep(espera)
            if pestana:
                b = next(h for h in J.hijos(J.ventana(p.pid)) if J.texto(h) == pestana)
                J.u.PostMessageW(b, 0x00F5, 0, 0)
                time.sleep(6)
            foto(J.ventana(p.pid), salida)
        finally:
            p.kill(); p.wait()
    finally:
        s.shutdown(); time.sleep(0.5); shutil.rmtree(d, ignore_errors=True)


if __name__ == "__main__":
    main()
