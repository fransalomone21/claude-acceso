"""Lo que le da vida a la app (docs/30 §5; L0-23), cada idea con su efecto mirado.

  python tienda/probar_vida.py [parte]      los casos (todas las partes, o una: navidad, celu ...)
  python tienda/probar_vida.py --sabotaje   una rotura por idea, cada una con su caso en rojo
"""
import asyncio, json, os, re, shutil, subprocess, sys, tempfile, threading, time, urllib.request
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

AQUI = os.path.dirname(os.path.abspath(__file__))
WEB = os.path.join(AQUI, "web")
malos = []


def caso(n, bien, que=""):
    print(f"[{'BIEN' if bien else 'MAL'}] {n}" + (f": {que}" if que else ""), flush=True)
    if not bien:
        malos.append(n.split()[0])


def leer(f):
    with open(os.path.join(WEB, f), encoding="utf-8") as h:
        return h.read()


# ============================== Navidad: caras.js corrido de verdad, con la fecha en la direccion y con la de la compu ==============================

NODE = """
const vm = require('vm'), fuente = require('fs').readFileSync(0, 'utf8'), sale = {};
for (const f of %s) {
  const [compu, dir] = f.split('|'), D = class extends Date { constructor() { super(compu + 'T23:30:00'); } };
  const c = vm.createContext({ Date: D, URLSearchParams, encodeURIComponent, location: { search: dir ? '?hoy=' + dir : '' }, document: { createElement: () => ({}), head: { append() {} }, documentElement: { style: {} } } });
  sale[f] = vm.runInContext(fuente + ';Object.fromEntries(Object.keys(CARAS).map(k => [k, dibujo(k)]))', c);
}
console.log(JSON.stringify(sale));
"""


def caras(fechas, fuente=None):
    r = subprocess.run(["node", "-e", NODE % json.dumps(fechas)], input=fuente or leer("caras.js"), capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        sys.exit("caras.js no corre: " + r.stderr[-600:])
    return json.loads(r.stdout)


def navidad(fuente=None):
    f = ["2026-12-07", "2026-12-08", "2026-12-24", "2026-12-31", "2027-01-01", "2027-01-06", "2027-01-07", "2026-06-14", "2026-06-14|2026-12-31", "2026-12-24|2026-06-14", "2026-10-31"]
    r = caras(f, fuente)
    # que se ve en cada fecha, en las seis caras: «si» es en todas, «no» en ninguna, «a medias» es un error
    def hay(fecha, marca):
        n = sum(marca in d for d in r[fecha].values())
        return "si" if n == len(r[fecha]) else "no" if not n else "a medias"
    dice = {x: (hay(x, 'class="cae"'), hay(x, 'class="gorro"'), hay(x, 'class="fuego"')) for x in f}
    todo, nada = ("si", "si", "no"), ("no", "no", "no")
    caso("V1 nieve y gorritos del 8/12 al 6/1, en las seis caras", [dice[x] for x in ("2026-12-08", "2026-12-24", "2027-01-06")] == [todo] * 3, str(dice["2027-01-06"]))
    caso("V2 ni un día antes ni uno después, ni en junio", [dice[x] for x in ("2026-12-07", "2027-01-07", "2026-06-14")] == [nada] * 3)
    caso("V3 fuegos artificiales el 31 y el 1, con la nieve", [dice[x] for x in ("2026-12-31", "2027-01-01")] == [("si", "si", "si")] * 2)
    caso("V4 ?hoy= manda sobre la fecha de la compu, para los dos lados", (dice["2026-06-14|2026-12-31"], dice["2026-12-24|2026-06-14"]) == (("si", "si", "si"), nada))
    caso("V5 otra fecha es una fila de la tabla: el 31/10, gorro de bruja y sin nieve", dice["2026-10-31"] == ("no", "si", "no"))
    caso("V6 el que pidió menos movimiento lo ve quieto", bool(re.search(r"prefers-reduced-motion:reduce\) \{ \*, \*::before, \*::after \{ animation:none !important", leer("casa.css"))))


# ============================== un Edge sin ventana, y una Casa de mentira que anota lo que le piden ==============================

EDGE, CDP, CASA = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe", 9341, 8797


class Navegador:
    """Edge sin ventana: nada aparece en la pantalla de Fran."""

    def __init__(self, ancho=1040, alto=700):
        self.tam = f"--window-size={ancho},{alto}"
        self.medida = dict(width=ancho, height=alto, deviceScaleFactor=1, mobile=ancho < 600)

    def __enter__(self):
        self.d = tempfile.mkdtemp(prefix="mc-edge-")
        self.p = subprocess.Popen([EDGE, "--headless=new", "--no-first-run", "--disable-sync", f"--remote-debugging-port={CDP}", f"--user-data-dir={self.d}", self.tam, "about:blank"],
                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(60):
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{CDP}/json", timeout=2) as r:
                    self.ws = next(p for p in json.load(r) if p["type"] == "page")["webSocketDebuggerUrl"]
                    return self
            except (OSError, StopIteration):
                time.sleep(0.25)
        raise TimeoutError("Edge no abrió")

    def __exit__(self, *a):
        try:
            self.cdp(("Browser.close", {}))
        except Exception:
            pass
        try:
            self.p.wait(10)
        except subprocess.TimeoutExpired:
            self.p.kill()
        shutil.rmtree(self.d, ignore_errors=True)

    def cdp(self, *pedidos):
        import websockets

        async def f():
            async with websockets.connect(self.ws, max_size=None) as c:
                for i, (m, p) in enumerate(pedidos, 1):
                    await c.send(json.dumps({"id": i, "method": m, "params": p}))
                    while (r := json.loads(await c.recv())).get("id") != i:
                        pass
                return r.get("result", r)
        return asyncio.run(f())

    def js(self, codigo):
        r = self.cdp(("Emulation.setDeviceMetricsOverride", self.medida), ("Runtime.evaluate", dict(expression=codigo, awaitPromise=True, returnByValue=True, userGesture=True)))
        if "exceptionDetails" in r:
            raise RuntimeError(r["exceptionDetails"].get("exception", {}).get("description") or r["exceptionDetails"]["text"])
        return r["result"].get("value")

    def esperar(self, condicion, tope=12):
        t0 = time.time()
        while time.time() - t0 < tope:
            try:
                if self.js(condicion):
                    return True
            except RuntimeError:
                pass   # la pagina todavia se esta cargando
            time.sleep(0.15)
        return False

    def ir(self, url, listo):
        self.js(f"location.href = {json.dumps(url)}")
        time.sleep(0.4)
        return self.esperar(listo)

    def tocar(self, texto):
        """El boton que dice eso, tocado si esta a la vista y prendido."""
        return self.js("(() => { const b = [...document.querySelectorAll('button')].reverse().find(b => b.textContent.trim() === %s && !b.disabled && b.offsetParent); if (b) b.click(); return !!b; })()" % json.dumps(texto))

    def texto(self):
        return self.js("document.body.innerText")


class CasaFalsa:
    """Sirve las paginas de verdad y contesta lo que se le cargue en .mundos y .app; todo lo que le mandan queda en .pedidos."""

    def __init__(self, web=WEB):
        yo = self
        self.mundos, self.app, self.pedidos, self.demora = [], {}, [], 0

        class H(SimpleHTTPRequestHandler):
            def __init__(self, *a):
                super().__init__(*a, directory=web)

            def log_message(self, *a):
                pass

            def _j(self, x, code=200):
                b = json.dumps(x).encode()
                self.send_response(code); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)

            def do_GET(self):
                ruta = self.path.split("?")[0]
                if ruta == "/api/mundos":
                    return self._j({"mundos": yo.mundos, "duenios": ["fran"], "casas": [{"casa": "note", "nombre": "la notebook", "hosts": ["127.0.0.1"]}, {"casa": "pc", "nombre": "la PC", "hosts": ["10.0.0.3", "127.0.0.9"]}]})
                if ruta.startswith("/api/app/"):
                    x = yo.app.get(ruta.split("/")[-1], {})
                    return self._j(dict(x, ok=True))
                return super().do_GET()

            def do_POST(self):
                p = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
                yo.pedidos.append((self.path, p))
                _, _, que, mid, accion = (self.path.split("/") + [""] * 5)[:5]
                if que == "server":
                    time.sleep(yo.demora)
                    m = next(x for x in yo.mundos if x["id"] == mid)
                    if m.get("no"):
                        return self._j({"ok": False, "motivo": m["no"]}, 409)
                    m.update(prendido=accion == "prender", jugadores=[], en="note" if accion == "prender" else None)
                return self._j({"ok": True, "motivo": "Listo."})
        self.s = ThreadingHTTPServer(("127.0.0.1", CASA), H)
        self.s.handle_error = lambda *a: None
        threading.Thread(target=self.s.serve_forever, daemon=True).start()

    def __enter__(self):
        return self

    def cerrar(self):
        if self.s:
            self.s.shutdown(); self.s.server_close(); self.s = None

    def __exit__(self, *a):
        self.cerrar()


# ============================== el celular ==============================

def celu(web=WEB):
    U = f"http://127.0.0.1:{CASA}/celu.html"
    with CasaFalsa(web) as c, Navegador(360, 740) as n:
        c.mundos = [{"id": "conejito", "nombre": "Mundo conejito", "estado": "vivo", "prendido": True, "jugadores": ["male"], "en": "pc"},
                    {"id": "apretundo", "nombre": "Apretundo", "estado": "vivo", "prendido": False, "jugadores": [], "en": None},
                    {"id": "vegeta", "nombre": "Vegeta", "estado": "congelado", "prendido": False, "jugadores": []}]
        c.app = {"diario": {"jugadores": [{"nombre": "male", "horas": 9}, {"nombre": "fran", "horas": 5}]}}
        n.ir(U, "document.querySelectorAll('#quienes button').length === 2")
        n.tocar("fran"); n.esperar("document.querySelectorAll('.mundo').length === 2")
        n.ir(U, "document.querySelectorAll('.mundo').length === 2")
        t = n.texto()
        caso("C1 quién sos se elige una vez y queda", "Hola, fran" in t and "¿Quién sos?" not in t)
        caso("C2 dice quién está adentro y dónde anda; el que no se puede prender no está", "male está adentro" in t and "en la PC" in t and "Vegeta" not in t)
        caso("C3 en un celu angosto entra sin correrse, con botones grandes", n.js("document.documentElement.scrollWidth <= innerWidth && [...document.querySelectorAll('.grande')].every(b => b.offsetHeight >= 48 && b.offsetWidth > 250)"))
        n.tocar("Apagar"); pregunta = n.esperar("!!document.querySelector('dialog[open]')", 3)
        t = n.js("(document.querySelector('dialog') || {}).innerText || ''")
        n.tocar("No, dejar como está"); time.sleep(0.6)
        caso("C4 apagar con alguien adentro pregunta y dice a quién; «No» no apaga", pregunta and "male" in t and not c.pedidos and c.mundos[0]["prendido"], t.split("\n")[2] if pregunta else "no preguntó")
        c.pedidos.clear(); c.mundos[0].update(prendido=True, jugadores=["male"]); n.esperar("document.body.innerText.includes('male está adentro')")
        n.tocar("Apagar"); n.esperar("!!document.querySelector('dialog[open]')", 3); n.tocar("Sí, apagar")
        caso("C5 «Sí» apaga, y la página queda en «Apagado»", n.esperar("(document.querySelector('[data-id=conejito] .estado') || {}).innerText === 'Apagado'") and [p[0] for p in c.pedidos] == ["/api/server/conejito/apagar"] and not c.mundos[0]["prendido"], str(c.pedidos))
        c.pedidos.clear(); c.demora = 2
        n.js("document.querySelector('[data-id=conejito] .grande').click()")
        durante = n.esperar("document.querySelector('[data-id=conejito]').innerText.includes('Prendiéndose') && document.querySelector('[data-id=conejito] .grande').disabled", 2)
        caso("C6 prender: lo dice mientras tarda, y termina prendido", durante and n.esperar("document.querySelector('[data-id=conejito] .estado').innerText.startsWith('Prendido')") and c.pedidos[0][0] == "/api/server/conejito/prender" and c.pedidos[0][1]["en"] == "auto" and c.mundos[0]["prendido"], str(c.pedidos))
        c.pedidos.clear(); c.demora = 0
        n.tocar("Apagar"); n.esperar("document.querySelector('[data-id=conejito] .estado').innerText === 'Apagado'")
        caso("C7 vacío se apaga sin preguntar", [p[0] for p in c.pedidos] == ["/api/server/conejito/apagar"])
        c.pedidos.clear(); c.mundos[0].update(prendido=True, jugadores=[], en="note"); n.esperar("document.querySelector('[data-id=conejito] .estado').innerText.startsWith('Prendido')")
        c.mundos[0]["jugadores"] = ["male"]   # entro recien: la pagina todavia no lo sabe
        n.tocar("Apagar"); pregunta = n.esperar("!!document.querySelector('dialog[open]')", 3); time.sleep(0.3)
        caso("C8 si alguien entró hace un segundo, también pregunta", pregunta and not c.pedidos)
        n.tocar("No, dejar como está")
        c.mundos[1]["no"] = "La notebook no tiene memoria libre."
        n.js("document.querySelector('[data-id=apretundo] .grande').click()")
        caso("C9 si no se puede, dice por qué y deja probar de nuevo", n.esperar("document.querySelector('[data-id=apretundo]').innerText.includes('no tiene memoria libre') && !document.querySelector('[data-id=apretundo] .grande').disabled"))
        c.cerrar()
        caso("C10 si esa compu no contesta, lo dice y ofrece la otra", n.esperar("[...document.querySelectorAll('a')].some(a => a.href === 'http://127.0.0.9:%d/celu.html')" % CASA))


PARTES = {"navidad": navidad, "celu": celu}


# ============================== sabotaje ==============================

def rota_navidad():
    s = leer("caras.js")
    a = "hoy >= f.de || hoy <= f.a"   # la fiesta que cruza el anio
    assert s.count(a) == 1
    navidad(s.replace(a, "hoy >= f.de && hoy <= f.a"))


def con_rota(archivo, a, b, parte):
    """La parte, corrida sobre una copia de web/ con una sola cosa rota."""
    d = tempfile.mkdtemp(prefix="mc-roto-")
    try:
        w = shutil.copytree(WEB, os.path.join(d, "web"))
        s = leer(archivo)
        assert s.count(a) == 1, (archivo, a, s.count(a))
        with open(os.path.join(w, archivo), "w", encoding="utf-8") as h:
            h.write(s.replace(a, b))
        parte(w)
    finally:
        shutil.rmtree(d, ignore_errors=True)


ROTURAS = {"la Navidad no cruza el año": (rota_navidad, {"V1", "V3"}),
           "el celu apaga sin preguntar": (lambda: con_rota("celu.html", "que === 'apagar' && js.length &&", "false &&", celu), {"C4", "C8"})}


def main():
    if "--sabotaje" in sys.argv:
        bien = True
        for que, (f, quiero) in ROTURAS.items():
            malos.clear()
            f()
            ok = quiero <= set(malos)
            bien = bien and ok
            print(f"  => {'ROJO, como tiene que ser' if ok else 'NO SE VIO'}: {que} ({', '.join(malos)})", flush=True)
        sys.exit(0 if bien else 1)
    for p in [a for a in sys.argv[1:] if a in PARTES] or PARTES:
        PARTES[p]()
    print("TODO BIEN" if not malos else f"{len(malos)} MAL: {', '.join(malos)}")
    sys.exit(1 if malos else 0)


if __name__ == "__main__":
    main()
