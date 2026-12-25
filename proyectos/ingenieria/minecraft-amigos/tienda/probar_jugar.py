"""El boton JUGAR de punta a punta sin abrir Minecraft (L1-03, L1-13, L1-59): una copia del programa con un Prism de mentira
que solo anota con que lo llamaron, y una carpeta de Prism propia. Nada toca las instancias ni las cuentas de verdad.

  J1  el mundo prendido: baja los mods en frio, deja la instancia, la lista de Multijugador y llama a Prism con el server
  J2  el mundo corre en la otra Casa (una Casa de mentira en :8783 que lo dice): Prism va a la direccion de la otra
  J3  la Casa contesta que no lo pudo prender: Prism NO se abre y el programa dice el motivo
Uso: python tienda/probar_jugar.py [mundo]     (el mundo tiene que estar prendido; por defecto, conejito)
"""
import json, os, re, shutil, socket, subprocess, sys, tempfile, threading, time, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import ctypes, ctypes.wintypes as w

AQUI = os.path.dirname(os.path.abspath(__file__))
CASA = "http://127.0.0.1:8765"
MUNDO = sys.argv[1] if len(sys.argv) > 1 else "conejito"
u = ctypes.windll.user32
PRISM = 'using System.IO; class P { static void Main(string[] a) { File.WriteAllText(@"%s", string.Join("|", a)); } }'


def get(ruta):
    return urllib.request.urlopen(CASA + ruta, timeout=30).read()


class Falsa(BaseHTTPRequestHandler):
    """Una Casa que contesta lo de la de verdad, con lo que cada caso le cambia a /api/mundos y a prender."""
    cambia, prende = staticmethod(lambda d: d), None

    def log_message(self, *a):
        pass

    def _json(self, d, code=200):
        b = json.dumps(d).encode()
        self.send_response(code); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)

    def do_GET(self):
        if self.path.split("?")[0] == "/api/mundos":   # el programa le agrega quien es (Latido)
            return self._json(Falsa.cambia(json.loads(get("/api/mundos"))))
        b = get(self.path)
        self.send_response(200); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)

    def do_POST(self):
        self.rfile.read(int(self.headers.get("Content-Length") or 0))
        self._json(Falsa.prende or {"ok": False, "motivo": "no se espera un POST aca"}, 200 if Falsa.prende and Falsa.prende["ok"] else 409)


def compilar(d):
    src = open(os.path.join(AQUI, "lanzador", "Lanzador.cs"), encoding="utf-8").read()
    for viejo, nuevo in (
            ('Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData), "PrismLauncher")', f'@"{d}\\PrismLauncher"'),
            ('string[] c = { Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), @"Programs\\PrismLauncher\\prismlauncher.exe"),',
             f'string[] c = {{ @"{d}\\prism.exe",'),
            ("const int PUERTO_CASA = 8765;", "const int PUERTO_CASA = 8783;"),
            ('if (!v.ContainsKey("sha1") || v["sha1"] == null) return false;', "return false;"),   # no se cambia por el publicado
            ('new Mutex(true, "MinecraftCasa-Lanzador"', 'new Mutex(true, "MinecraftCasa-Prueba"'),
            ('Path.Combine(dir, "datos")', f'@"{d}\\datos-web"'),   # ni lee ni escribe lo que la ventana de verdad recuerda
            ('Text = "Minecraft Casa";', 'Text = "Minecraft Casa (prueba)";'),
            ('Process.GetProcessesByName("javaw")', "new Process[0]"), ('Process.GetProcessesByName("prismlauncher")', "new Process[0]")):
        assert viejo in src, viejo
        src = src.replace(viejo, nuevo)
    l = os.path.join(d, "fuente", "lanzador")
    os.makedirs(l)
    for x in ("iconos", "web"):
        shutil.copytree(os.path.join(AQUI, x), os.path.join(d, "fuente", x))
    if os.path.isdir(os.path.join(AQUI, "lanzador", "webview2")):
        shutil.copytree(os.path.join(AQUI, "lanzador", "webview2"), os.path.join(l, "webview2"))
    shutil.copy2(os.path.join(AQUI, "lanzador", "compilar.ps1"), l)
    open(os.path.join(l, "Lanzador.cs"), "w", encoding="utf-8-sig").write(src)
    r = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", os.path.join(l, "compilar.ps1"), "-Salida",
                        os.path.join(d, "Minecraft.exe")], capture_output=True, text=True, errors="replace")
    assert r.returncode == 0, r.stdout[-800:]
    open(os.path.join(d, "prism.cs"), "w").write(PRISM % os.path.join(d, "llamada.txt"))
    csc = os.path.join(os.environ["WINDIR"], r"Microsoft.NET\Framework64\v4.0.30319\csc.exe")
    subprocess.run([csc, "/nologo", "/out:" + os.path.join(d, "prism.exe"), os.path.join(d, "prism.cs")], check=True, capture_output=True)


def ventana(pid):
    out = []
    f = ctypes.WINFUNCTYPE(ctypes.c_bool, w.HWND, w.LPARAM)(lambda h, l: out.append(h) or True)
    u.EnumWindows(f, 0)
    for h in out:
        p = w.DWORD(); u.GetWindowThreadProcessId(h, ctypes.byref(p))
        if p.value == pid and u.IsWindowVisible(h) and texto(h).startswith("Minecraft Casa"):
            return h


def texto(h):
    b = ctypes.create_unicode_buffer(600); u.GetWindowTextW(h, b, 600); return b.value


def hijos(p):
    out = []
    f = ctypes.WINFUNCTYPE(ctypes.c_bool, w.HWND, w.LPARAM)(lambda h, l: out.append(h) or True)
    u.EnumChildWindows(p, f, 0)
    return out


def jugar(d, tope=150):
    """Abre la copia, aprieta JUGAR cuando se habilita; devuelve (con que se llamo a Prism o None, los textos de la ventana)."""
    llamada = os.path.join(d, "llamada.txt")
    if os.path.exists(llamada):
        os.remove(llamada)
    open(os.path.join(d, "lanzador.ini"), "w").write(f"{MUNDO}\nprueba\nliviano\nauto\n")
    p = subprocess.Popen([os.path.join(d, "Minecraft.exe")])
    try:
        t0, apretado, dicho = time.time(), False, []
        while time.time() - t0 < tope:
            time.sleep(0.5)
            v = ventana(p.pid)
            if not v:
                continue
            hs = hijos(v)
            dicho = [texto(h) for h in hs if u.IsWindowVisible(h) and texto(h)]
            b = next((h for h in hs if texto(h) == "JUGAR"), None)
            if not apretado and b and u.IsWindowEnabled(b):
                u.PostMessageW(b, 0x00F5, 0, 0); apretado = True
                continue
            if os.path.exists(llamada) and os.path.getsize(llamada):
                return open(llamada).read(), dicho
            if apretado and any("no prendió" in x or "No se pudo" in x for x in dicho):
                return None, dicho
        return None, dicho
    finally:
        p.kill(); p.wait()


def main():
    m = next(x for x in json.loads(get("/api/mundos"))["mundos"] if x["id"] == MUNDO)
    if not m["prendido"]:
        print(f"[NO CORRE] {MUNDO} tiene que estar prendido"); return 2
    r = []

    def caso(n, bien, que):
        r.append(bool(bien)); print(f"[{'BIEN' if bien else 'MAL'}] {n}: {que}", flush=True)
    d = tempfile.mkdtemp(prefix="mc-jugar-")
    s = ThreadingHTTPServer(("127.0.0.1", 8783), Falsa)
    s.handle_error = lambda *a: None   # el programa se mata con pedidos a medias: no es un error de la prueba
    threading.Thread(target=s.serve_forever, daemon=True).start()
    oye = socket.socket()
    try:
        compilar(d)
        os.makedirs(os.path.join(d, "PrismLauncher"))
        json.dump({"accounts": [{"profile": {"name": "prueba"}}]}, open(os.path.join(d, "PrismLauncher", "accounts.json"), "w"))
        inst = m["instancia"] or m["nombre"]
        mc = os.path.join(d, "PrismLauncher", "instances", inst, ".minecraft")
        dat = lambda: open(os.path.join(mc, "servers.dat"), "rb").read()
        def en_esta(x):   # conejito puede estar prendido de verdad en la PC: para J1 se dice que esta aca
            for k in x["mundos"]:
                if k["id"] == MUNDO:
                    k.update(en=x["casa"], prendido=True)
            return x
        Falsa.cambia = staticmethod(en_esta)
        ll, dicho = jugar(d)
        mods = len(os.listdir(os.path.join(mc, "mods"))) if os.path.isdir(os.path.join(mc, "mods")) else 0
        quiero = f"--launch|{inst}|--server|127.0.0.1:{m['puerto']}|--profile|prueba"
        caso("J1 prendido aca, en frio", ll == quiero and mods > 50 and f"127.0.0.1:{m['puerto']}".encode() in dat() and m["nombre"].encode() in dat(),
             f"{ll}; {mods} mods" + ("" if ll else f"; {dicho[-3:]}"))
        # la otra Casa: 127.0.0.2 atiende el puerto del mundo; antes en su lista va una direccion que no contesta
        oye.bind(("127.0.0.2", 25649)); oye.listen(5)

        def en_la_otra(x):
            for k in x["mundos"]:
                if k["id"] == MUNDO:
                    k.update(en="pc", puerto=25649, prendido=True)
            for k in x["casas"]:
                if k["casa"] == "pc":
                    k.update(hosts=["127.0.0.3", "127.0.0.2"], contesta=True)
            return x
        Falsa.cambia = staticmethod(en_la_otra)
        ll, dicho = jugar(d)
        caso("J2 corre en la otra Casa", ll and "|127.0.0.2:25649|" in ll and dat().count(m["nombre"].encode()) == 1 and b"127.0.0.2:25649" in dat(), str(ll))

        def apagado(x):
            for k in x["mundos"]:
                k.update(prendido=False, en=None)
            return x
        Falsa.cambia, Falsa.prende = staticmethod(apagado), {"ok": False, "motivo": "el mundo lo tiene la PC y no contesta", "log": []}
        ll, dicho = jugar(d, 60)
        caso("J3 no se pudo prender: no abre nada y lo dice", ll is None and any("la PC y no contesta" in x for x in dicho), str([x for x in dicho if "no prendio" in x]))
    finally:
        oye.close(); s.shutdown(); shutil.rmtree(d, ignore_errors=True)
    print(f"{sum(r)} de {len(r)} casos bien")
    return 0 if all(r) else 1


if __name__ == "__main__":
    sys.exit(main())
