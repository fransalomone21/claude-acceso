"""La ventana del programa, manejada desde una prueba sin tocar el publicado ni abrir el juego: compila la copia de probar_jugar.py contra una
Casa de juguete (probar_app.py --servir), con los ajustes y los mods de esta maquina copiados al lado, y le da ordenes a la pagina de adentro
por el puerto de depuracion de WebView2. Sirve para sacar fotos y para probar que cada cosa se hace DESDE la ventana.

  python tienda/capturar.py salida.png [pestana] [js] [--quien male] [--mundo apretundo] [--casa http://127.0.0.1:8791]
"""
import asyncio, ctypes, ctypes.wintypes as w, json, os, shutil, struct, subprocess, sys, tempfile, threading, time, urllib.error, urllib.request, zlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import probar_jugar as J

CDP, PROXY = 9333, 8783
PESTANAS = {"jugar": "Jugar", "mundo": "Mundo", "mods": "Mods", "estilo": "Estilo", "maquinas": "Máquinas"}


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
    filas = bytearray()
    for y in range(al):   # BGRA -> RGB, con el filtro 0 de PNG
        f = px.raw[y * an * 4:(y + 1) * an * 4]
        r = bytearray(an * 3); r[0::3], r[1::3], r[2::3] = f[2::4], f[1::4], f[0::4]
        filas += b"\0" + r
    trozo = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    with open(salida, "wb") as s:
        s.write(b"\x89PNG\r\n\x1a\n" + trozo(b"IHDR", struct.pack(">IIBBBBB", an, al, 8, 2, 0, 0, 0)) + trozo(b"IDAT", zlib.compress(bytes(filas), 6)) + trozo(b"IEND", b""))


def _puente(casa):
    """La copia del programa busca la Casa en :8783: todo lo que pide se le pasa a la de juguete."""
    class Puente(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _pasar(self, cuerpo=None):
            try:
                r = urllib.request.urlopen(urllib.request.Request(casa + self.path, data=cuerpo), timeout=600)
            except urllib.error.HTTPError as e:
                r = e
            with r:
                b = r.read()
                self.send_response(r.status if hasattr(r, "status") else r.code)
                self.send_header("Content-Type", r.headers.get("Content-Type") or "application/octet-stream")
                if r.headers.get("Content-Encoding"):   # el mapa viaja comprimido
                    self.send_header("Content-Encoding", r.headers["Content-Encoding"])
                self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)

        def do_GET(self):
            self._pasar()

        def do_POST(self):
            self._pasar(self.rfile.read(int(self.headers.get("Content-Length") or 0)))
    s = ThreadingHTTPServer(("127.0.0.1", PROXY), Puente)
    s.handle_error = lambda *a: None
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s


class Ventana:
    """with Ventana() as v: v.ir("mundo"); v.js("..."); v.foto("x.png")"""

    def __init__(self, quien="fran", mundo="conejito", casa="http://127.0.0.1:8791", cambios=()):
        self.quien, self.mundo, self.casa, self.cambios = quien, mundo, casa, cambios

    def __enter__(self):
        self.d = d = tempfile.mkdtemp(prefix="mc-foto-")
        self.s = _puente(self.casa)
        J.compilar(d)
        self.prism = os.path.join(d, "PrismLauncher")
        os.makedirs(self.prism)
        json.dump({"accounts": [{"profile": {"name": n}} for n in dict.fromkeys([self.quien, "fran", "male"])]}, open(os.path.join(self.prism, "accounts.json"), "w"))
        open(os.path.join(d, "lanzador.ini"), "w").write(f"{self.mundo}\n{self.quien}\nnormal\nauto\n")
        with urllib.request.urlopen(self.casa + "/api/mundos", timeout=30) as r:
            m = next(x for x in json.load(r)["mundos"] if x["id"] == self.mundo)
        inst = os.path.join("PrismLauncher", "instances", m["instancia"] or m["nombre"], ".minecraft")
        self.mc = os.path.join(d, inst)
        for f in ("options.txt", r"config\iris.properties", "mods", "shaderpacks", "resourcepacks", r"quickskin\uploads\skins"):
            a, b = os.path.join(os.environ["APPDATA"], inst, f), os.path.join(d, inst, f)
            os.makedirs(os.path.dirname(b), exist_ok=True)
            if os.path.isdir(a):
                os.makedirs(b)
                for x in os.scandir(a):   # enlazados: borrar el enlace no borra el archivo de verdad
                    if x.is_file():
                        try:
                            os.link(x.path, os.path.join(b, x.name))
                        except OSError:
                            shutil.copy2(x.path, b)
            elif os.path.exists(a):
                shutil.copy2(a, b)
        self.p = subprocess.Popen([os.path.join(d, "Minecraft.exe")], env=dict(os.environ, WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS=f"--remote-debugging-port={CDP}"))
        try:
            self._listo("jugar")
        except BaseException:
            self.__exit__()
            raise
        return self

    def __exit__(self, *a):
        self.p.kill(); self.p.wait()
        self.s.shutdown(); self.s.server_close(); time.sleep(1.5)
        shutil.rmtree(self.d, ignore_errors=True)

    def h(self):
        return J.ventana(self.p.pid)

    def textos(self):
        return [J.texto(x) for x in J.hijos(self.h()) if J.u.IsWindowVisible(x) and J.texto(x)]

    def boton(self, t):
        b = next(x for x in J.hijos(self.h()) if J.u.IsWindowVisible(x) and J.texto(x) == t)
        J.u.PostMessageW(b, 0x00F5, 0, 0)

    def _pagina(self):
        with urllib.request.urlopen(f"http://127.0.0.1:{CDP}/json", timeout=5) as r:
            return next(p for p in json.load(r) if p["type"] == "page")

    def _listo(self, cual, tope=60):
        t0 = time.time()
        while time.time() - t0 < tope:
            try:
                if f"/{cual}.html" in self._pagina()["url"] and self.js("document.readyState === 'complete' && !!App.op && !!App.m && !document.body.innerText.includes('Leyendo…')"):
                    time.sleep(0.7)
                    return
            except Exception:
                pass
            time.sleep(0.3)
        raise TimeoutError(f"{cual} no abrió: {self.textos() if self.h() else 'sin ventana'}")

    def ir(self, cual):
        self.boton(PESTANAS[cual]); time.sleep(0.4); self._listo(cual)

    def cdp(self, metodo, **p):
        import websockets

        async def f():
            async with websockets.connect(self._pagina()["webSocketDebuggerUrl"], max_size=None) as c:
                await c.send(json.dumps({"id": 1, "method": metodo, "params": p}))
                while True:
                    r = json.loads(await c.recv())
                    if r.get("id") == 1:
                        return r
        return asyncio.run(f())

    def js(self, codigo):
        r = self.cdp("Runtime.evaluate", expression=codigo, awaitPromise=True, returnByValue=True, userGesture=True)["result"]
        if "exceptionDetails" in r:
            raise RuntimeError(r["exceptionDetails"].get("exception", {}).get("description") or r["exceptionDetails"]["text"])
        return r["result"].get("value")

    def esperar(self, condicion, tope=30):
        t0 = time.time()
        while time.time() - t0 < tope:
            if self.js(condicion):
                return True
            time.sleep(0.25)
        return False

    def seccion(self, s):
        self.js(f"document.querySelector('#indice [data-s=\"{s}\"]').click()")
        self.esperar("!document.body.innerText.includes('Leyendo…')"); time.sleep(0.5)

    def foto(self, salida):
        foto(self.h(), salida)


def main():
    a, op = [], {}
    xs = iter(sys.argv[1:])
    for x in xs:
        if x.startswith("--"):
            op[x[2:]] = next(xs)
        else:
            a.append(x)
    with Ventana(**op) as v:
        if len(a) > 1:
            v.ir(a[1])
        if len(a) > 2:
            print(v.js(a[2])); time.sleep(1.5)
        v.foto(a[0])


if __name__ == "__main__":
    main()
