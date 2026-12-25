"""Lo que le da vida a la app (docs/30 §5; L0-23), cada idea con su efecto mirado.

  python tienda/probar_vida.py [parte]      los casos (todas las partes, o una: navidad, celu, casa, jugar, mapa)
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


# ============================== hoy, notas, semana y recuerdo: contra dos Casas de juguete que se hablan ==============================

def casa(codigo=AQUI):
    import datetime
    import probar_app as PA
    ds, ps = {}, {}
    dia = lambda n: (datetime.date.today() - datetime.timedelta(days=n))

    def pedir(c, que, cuerpo=None, crudo=None):
        PA.PUERTO = 8796 if c == "note" else 8798
        return PA.pedir(f"/api/app/conejito/{que}", cuerpo, crudo)
    try:
        for c, otra, p in (("note", "pc", 8796), ("pc", "note", 8798)):
            PA.PUERTO, PA.SERVER = p, 25610 + p - 8796
            ds[c] = tempfile.mkdtemp(prefix="mc-vida-")
            s, m = PA.juguete(ds[c])
            json.dump({"casa": c, "nombre": c, "orden": 0, "publica": c == "note", "hosts": [], "duenios": ["fran"], "vecinas": [{"casa": otra, "nombre": otra, "orden": 1, "hosts": [f"127.0.0.1:{8798 if c == 'note' else 8796}"]}]},
                      open(os.path.join(ds[c], "casa.json"), "w"))
            if c == "note":
                nivel = os.path.join(s, m["nivel"])
            ps[c] = PA.prender_casa(ds[c], codigo)

        # hoy
        import app_vida as AV
        for d in ds.values():   # una de cada dos ya la hicieron: asi, si alguna vez propone una hecha, se ve
            g = os.path.join(d, "server-conejito", m["nivel"], "advancements")
            g = os.path.join(g, sorted(os.listdir(g))[-1])
            l = json.load(open(g, encoding="utf-8")); l.update({i["id"]: {"criteria": {"x": "2026-12-01 20:00:00 -0300"}, "done": True} for i in AV.ideas()[::2]}); json.dump(l, open(g, "w", encoding="utf-8"))
        r, r2 = pedir("note", "hoy")[1]["hoy"], pedir("pc", "hoy")[1]["hoy"]
        ids = [x["id"] for x in r]
        caso("H1 tres propuestas, de tres tipos, y las mismas en las dos compus", len(set(ids)) == 3 and len({x["tipo"] for x in r}) == 3 and ids == [x["id"] for x in r2], "; ".join(x["texto"] for x in r))
        hechos = {k for f in os.listdir(os.path.join(nivel, "advancements")) for k, v in json.load(open(os.path.join(nivel, "advancements", f), encoding="utf-8")).items() if isinstance(v, dict) and v.get("done")}
        vistas, raras = set(ids), []
        for _ in range(60):   # pasarlas todas con «Otra»: ninguna ya hecha, ninguna sin su paso previo, ninguna de un mod que no esta
            code, x = pedir("note", "hoy", {"quien": "male", "otra": r[0]["id"]})
            if code != 200:
                break
            r = x["hoy"]
            vistas |= {y["id"] for y in r}
        antes = {i["id"]: i["antes"] for i in AV.ideas()}
        raras = [i for i in vistas if i in hechos or i.startswith(("aether:", "cataclysm:")) or (antes[i] and antes[i] not in hechos)]
        caso("H2 nunca una ya lograda, ni de un mod que no está, ni una a la que le falta el paso anterior", len(vistas) > 20 and not raras, f"{len(vistas)} distintas; raras: {raras}")
        a = [x["id"] for x in r]
        code, x = pedir("note", "hoy", {"quien": "male", "otra": a[1]})
        b = [y["id"] for y in x.get("hoy", r)]
        caso("H3 «Otra» cambia ésa y deja las demás, para todos", code == 200 and b[0] == a[0] and b[2] == a[2] and b[1] != a[1] and [y["id"] for y in pedir("note", "hoy")[1]["hoy"]] == b)
        f = os.path.join(nivel, "advancements", sorted(os.listdir(os.path.join(nivel, "advancements")))[0])
        l = json.load(open(f, encoding="utf-8")); l[b[0]] = {"criteria": {"x": "2026-12-24 20:00:00 -0300"}, "done": True}; json.dump(l, open(f, "w", encoding="utf-8"))
        y = pedir("note", "hoy")[1]["hoy"][0]
        caso("H4 la que cumplen queda tildada, con quién fue, y ya no se cambia", y["id"] == b[0] and len(y["hizo"]) == 1 and pedir("note", "hoy", {"quien": "fran", "otra": b[0]})[0] == 409, str(y["hizo"]))

        # notas
        ver = lambda c, q: pedir(c, "notas?quien=" + q)[1]
        pedir("note", "notas", {"quien": "fran", "para": "male", "texto": "hola <b>vos</b>"})
        man = (datetime.date.today() + datetime.timedelta(days=1)).isoformat()
        pedir("note", "notas", {"quien": "fran", "para": "", "texto": "sorpresa", "abrir": man})
        def pasa(f, tope=12):
            t0 = time.time()
            while time.time() - t0 < tope:
                if f():
                    return True
                time.sleep(0.3)
            return False
        caso("N1 la notita dejada en una compu se lee en la otra", pasa(lambda: [n["texto"] for n in ver("pc", "male")["nuevas"]] == ["hola <b>vos</b>"]) and ver("pc", "APRETIN1")["nuevas"] == [])
        c = ver("pc", "male")
        caso("N2 la que tiene fecha dice de quién y cuándo, nunca qué dice", [(x["de"], x["abrir"]) for x in c["cerradas"]] == [("fran", man)] and "sorpresa" not in json.dumps(c), str(c["cerradas"]))
        pedir("pc", "notas", {"quien": "male", "leida": c["nuevas"][0]["id"]})
        caso("N3 el que la dejó ve que la leyeron, y al que la leyó no le vuelve a salir", pasa(lambda: any(x["leyeron"] == ["male"] for x in ver("note", "fran")["mias"])) and ver("note", "male")["nuevas"] == [])
        malas = [pedir("note", "notas", dict({"quien": "male", "para": "fran", "texto": "x"}, **k))[0] for k in ({"texto": " "}, {"texto": "x" * 281}, {"para": "nadie"}, {"abrir": dia(1).isoformat()}, {"abrir": "2027-02-31"}, {"quien": ""}, {"sacar": ver("note", "fran")["mias"][0]["id"], "texto": None})]
        caso("N4 vacía, larguísima, a un desconocido, con fecha pasada, sin nombre, o sacar una ajena: no", malas == [409] * 7, str(malas))
        n = len(json.load(open(os.path.join(ds["note"], "vida", "notas.json"), encoding="utf-8")))
        pedir("note", "notas", {"hechos": [{"id": "x", "que": "nota", "quien": "a", "cuando": "2026", "para": "", "texto": "y" * 999}, {"que": "leida"}, 7]})
        caso("N5 lo que llega mal formado de la otra Casa no entra", len(json.load(open(os.path.join(ds["note"], "vida", "notas.json"), encoding="utf-8"))) == n)
        mia = next(x["id"] for x in ver("note", "fran")["mias"] if x["texto"] == "sorpresa")
        pedir("note", "notas", {"quien": "fran", "sacar": mia})
        caso("N6 sacarla la saca en las dos", pasa(lambda: ver("pc", "male")["cerradas"] == []))

        # semana: el respaldo se fabrica restando lo que se quiere ver
        caso("S1 sin nada de hace unos días, no aparece", "gente" not in pedir("note", "semana")[1])
        st = os.path.join(nivel, "stats")
        for viejo, resta in ((8, 1), (20, 2)):
            v = os.path.join(ds["note"], "respaldos", "conejito", dia(viejo).strftime("%Y%m%d") + "-120000", "mundo", "stats")
            os.makedirs(v)
            for g in os.listdir(st):
                x = json.load(open(os.path.join(st, g), encoding="utf-8")); k = x["stats"]["minecraft:custom"]
                k["minecraft:walk_one_cm"] -= 700000 * resta; k["minecraft:deaths"] -= resta; k["minecraft:play_time"] -= 72000 * resta
                json.dump(x, open(os.path.join(v, g), "w"))
        r = pedir("note", "semana")[1]
        caso("S2 cuenta la diferencia contra el respaldo de hace una semana, no contra el más viejo", r.get("desde") == dia(8).isoformat() and len(r["gente"]) == 2 and all("anduvo 7 km" in g["texto"] and "se murió una vez" in g["texto"] for g in r["gente"]), str(r.get("gente")))

        # recuerdo
        foto = lambda n: b"\x89PNG\r\n\x1a\n" + bytes([n]) * 900
        caso("R1 sin fotos viejas no aparece", pedir("note", f"foto?quien=male&nombre={dia(2)}_10.00.00.png", crudo=foto(1))[0] == 200 and "foto" not in pedir("note", "recuerdo")[1])
        pedir("note", f"foto?quien=fran&nombre={dia(12)}_10.00.00.png", crudo=foto(2))
        r = pedir("note", "recuerdo")[1]
        caso("R2 una foto de otro día, y siempre la misma en el día", r["hace"] == "Hace 12 días" and r["foto"]["quien"] == "fran" and pedir("note", "recuerdo")[1] == r, r["hace"])
        caso("R3 si hay una de hace justo un mes, ésa", AV_mes())
    finally:
        for p in ps.values():
            p.kill(); p.wait()
        for d in ds.values():
            shutil.rmtree(d, ignore_errors=True)


def AV_mes():
    import datetime
    import app, app_vida as AV
    viejo, app.album = app.album, lambda m: {"fotos": [{"id": "a", "quien": "x", "cuando": "2026-11-24 10:00"}, {"id": "b", "quien": "x", "cuando": "2026-12-01 10:00"}]}
    try:
        return AV.recuerdo({"id": "z"}, datetime.date(2026, 12, 24))["hace"] == "Hace un mes" and AV.recuerdo({"id": "z"}, datetime.date(2027, 11, 24))["hace"] == "Hace un año"
    finally:
        app.album = viejo


# ============================== los bloques en la pagina de Jugar ==============================

def jugar(web=WEB):
    U = f"http://127.0.0.1:{CASA}/jugar.html?quien=male&mundo=conejito"
    with CasaFalsa(web) as c, Navegador(660, 700) as n:
        c.mundos = [{"id": "conejito", "nombre": "Mundo conejito", "concepto": "x", "estado": "vivo", "prendido": True, "jugadores": ["fran"], "en": "note"}]
        c.app = {"novedades": {"novedades": []}, "notas": {"nuevas": [], "cerradas": [], "mias": [], "gente": ["fran"]}, "hoy": {"hoy": []}}
        n.ir(U, "!!document.getElementById('novedades')?.innerText")
        caso("J1 si no hay nada para decir, no aparece ningún bloque", n.js("document.getElementById('vida').children.length") == 0 and "fran está adentro" in n.texto())
        c.app.update(notas={"nuevas": [{"id": "n1", "de": "fran", "texto": "<img src=x onerror=document.title='mal'>", "cuando": "2026-12-24 20:00", "para": "male"}], "cerradas": [], "mias": [], "gente": ["fran"]},
                     hoy={"hoy": [{"id": "a:b", "tipo": "jefe", "texto": "Vencer a Skor", "mod": "Bosses'Rise (Forge)", "hizo": []}]})
        n.ir(U + "&x=2", "document.getElementById('vida')?.innerText.includes('Skor')")
        caso("J2 quién está adentro va primero, y lo que escriben no se ejecuta", n.js("document.getElementById('gente').getBoundingClientRect().top < document.getElementById('vida').getBoundingClientRect().top && !document.querySelector('.nota img') && document.title !== 'mal'"))
        n.tocar("La leí"); n.esperar("true"); time.sleep(0.6)
        n.tocar("Otra"); time.sleep(0.6)
        caso("J3 «La leí» y «Otra» mandan lo suyo, con quién fue", ("/api/app/conejito/notas", {"quien": "male", "leida": "n1"}) in c.pedidos and ("/api/app/conejito/hoy", {"quien": "male", "otra": "a:b"}) in c.pedidos, str(c.pedidos))
        c.pedidos.clear()
        n.tocar("Dejar una notita"); n.esperar("!!document.querySelector('dialog[open] textarea')")
        n.js("document.getElementById('n-para').value = 'fran'; document.getElementById('n-texto').value = 'hola'; 1"); n.tocar("Dejarla"); n.esperar("!document.querySelector('dialog')")
        caso("J4 dejar una notita desde la página", c.pedidos[:1] == [("/api/app/conejito/notas", {"quien": "male", "para": "fran", "texto": "hola", "abrir": ""})], str(c.pedidos))


# ============================== el mapa: que nunca muestre lo que no pisaron, ni moleste al que juega ==============================

def region(pedazos):
    """Un archivo de region de verdad con {(x, z): ticks}."""
    import struct, zlib
    cab, cuerpo = bytearray(8192), bytearray()
    for (x, z), t in pedazos.items():
        d = zlib.compress(b"\x0a\x00\x00\x04\x00\x0dInhabitedTime" + struct.pack(">q", t) + b"MARCA%d,%d" % (x, z) + os.urandom(5000) + b"\x00")
        n = (len(d) + 5 + 4095) // 4096
        cab[(x + z * 32) * 4:(x + z * 32) * 4 + 4] = struct.pack(">I", ((2 + len(cuerpo) // 4096) << 8) | n)
        cuerpo += (struct.pack(">IB", len(d) + 1, 2) + d).ljust(n * 4096, b"\0")
    return bytes(cab + cuerpo)


def mapa(fuente=None):
    import importlib.util, io, struct, zlib
    f = os.path.join(AQUI, "mapa.py")
    s = open(f, encoding="utf-8").read()
    import types
    MP = types.ModuleType("mapa_prueba"); MP.__file__ = f
    exec(compile(fuente(s) if fuente else s, f, "exec"), MP.__dict__)
    b, cuantos = MP.recortar(region({(0, 0): 5000, (3, 7): 0, (31, 31): 199, (12, 4): 200}))
    dentro = []
    for i in range(1024):
        o = struct.unpack(">I", b[i * 4:i * 4 + 4])[0]
        if o:
            p = (o >> 8) * 4096
            dentro.append(zlib.decompress(b[p + 5:p + 4 + struct.unpack(">I", b[p:p + 4])[0]]).split(b"MARCA")[1].split(b"\x00")[0][:4])
    caso("M1 la copia lleva sólo lo pisado: lo demás no está ni en el archivo", set(cuantos) == {(0, 0), (12, 4)} and len(dentro) == 2 and dentro[0].startswith(b"0,0") and dentro[1].startswith(b"12,4"), str(sorted(cuantos)))
    caso("M2 si no pisaron nada de esa región, no hay archivo", MP.recortar(region({(1, 1): 0})) == (None, {}))
    d = tempfile.mkdtemp(prefix="mc-mapa-")
    try:
        MP.RAIZ, MP.JAR = d, os.path.join(d, "bluemap.jar")
        m = {"id": "x", "nivel": "n", "nombre": "X", "carpeta": d, "puerto": 1}
        os.makedirs(os.path.join(d, "n"))
        open(os.path.join(d, "n", "level.dat"), "w").close()
        caso("M3 sin BlueMap puesto, el mapa no existe para la app", MP.get(m) == {})
        open(MP.JAR, "w").close()
        dibujo = []
        MP.dibujar = lambda m, decir: dibujo.append(1)
        MP.M.leer, viejo = (lambda: [m]), MP.M.leer
        como = {}
        try:
            for que, ench, quieto, vecina, juego in (("se puede", 1, 1, None, 0), ("a batería", 0, 1, None, 0), ("server prendido", 1, 0, None, 0), ("prendido en la otra", 1, 1, "pc", 0), ("jugando", 1, 1, None, 1)):
                MP.enchufada, MP.jugando = (lambda e=ench: bool(e)), (lambda j=juego: bool(j))
                q, v = MP.R.quieto, MP.R._vecina_prendida
                MP.R.quieto, MP.R._vecina_prendida = (lambda m, x=quieto: bool(x)), (lambda *a, x=vecina, **k: (x, None))
                dibujo.clear(); MP._ultimo.clear()
                MP.get(m); time.sleep(0.3)
                MP.R.quieto, MP.R._vecina_prendida = q, v
                como[que] = len(dibujo)
        finally:
            MP.M.leer = viejo
        caso("M4 se dibuja solo, y nunca a batería, con un server prendido acá o allá, ni con el juego abierto", como == {"se puede": 1, "a batería": 0, "server prendido": 0, "prendido en la otra": 0, "jugando": 0}, str(como))
        import gzip
        os.makedirs(os.path.join(d, "x", "web", "maps"))
        open(os.path.join(d, "x", "web", "index.html"), "w").write("hola"); open(os.path.join(d, "x", "web", "maps", "a.prbm.gz"), "wb").write(gzip.compress(b"dato")); open(os.path.join(d, "x", "secreto.txt"), "w").write("no")

        class H:
            def __init__(self, p): self.path, self.cod, self.cab, self.wfile = p, 0, {}, io.BytesIO()
            def send_response(self, c): self.cod = c
            def send_header(self, k, v): self.cab[k] = v
            def end_headers(self): pass
        def pedir(p):
            h = H(p); MP.servir(h); return h
        a, z = pedir("/mapa/x/"), pedir("/mapa/x/maps/a.prbm?1")
        caso("M5 sirve la página y lo comprimido, y nada de afuera de su carpeta", a.wfile.getvalue() == b"hola" and gzip.decompress(z.wfile.getvalue()) == b"dato" and z.cab["Content-Encoding"] == "gzip"
             and [pedir(p).cod for p in ("/mapa/x/../secreto.txt", "/mapa/x/%2e%2e/secreto.txt", "/mapa/x/..%5csecreto.txt", "/mapa/../x", "/mapa/x/C:/Windows/win.ini")] == [404] * 5 and pedir("/mapa/x/maps/tiles/0/x9.prbm").cod == 204)
        caso("M6 sin cuevas y sin avisarle a nadie de afuera", "remove-caves-below-y: 10000" in MP.MAPA and "metrics: false" in MP.CORE and "enable-free-flight-view: false" in MP.MAPA and "render-edges: false" in MP.MAPA)
    finally:
        shutil.rmtree(d, ignore_errors=True)


PARTES = {"navidad": navidad, "celu": celu, "casa": casa, "jugar": jugar, "mapa": mapa}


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


def con_codigo_roto(a, b):
    """Las Casas de juguete corriendo una copia de la tienda con una sola cosa rota en app_vida.py."""
    t = tempfile.mkdtemp(prefix="mc-roto-")
    try:
        d = os.path.join(t, "tienda")
        shutil.copytree(AQUI, d, ignore=shutil.ignore_patterns("lanzador", "__pycache__", "paquete-kevin"))
        with open(os.path.join(d, "app_vida.py"), encoding="utf-8") as h:
            s = h.read()
        assert s.count(a) == 1, (a, s.count(a))
        with open(os.path.join(d, "app_vida.py"), "w", encoding="utf-8") as h:
            h.write(s.replace(a, b))
        casa(d)
    finally:
        shutil.rmtree(t, ignore_errors=True)


def rota_mapa():
    mapa(lambda s: s.replace("if t < PISADO:", "if t < -1:", 1))


ROTURAS = {"el mapa muestra lo que no pisaron": (rota_mapa, {"M1", "M2"}),
           "propone lo ya hecho": (lambda: con_codigo_roto("if i not in hechos and i not in vistas", "if i not in vistas"), {"H2"}),
           "la notita cerrada muestra lo que dice": (lambda: con_codigo_roto('"abrir": n["abrir"]})', '"abrir": n["abrir"], "texto": n["texto"]})'), {"N2"}),
           "la semana se mide contra el respaldo más viejo": (lambda: con_codigo_roto("f = max(de_siete)", "f = min(de_siete)"), {"S2"}),
           "el recuerdo muestra fotos de esta semana": (lambda: con_codigo_roto("(hoy_ - d).days > 7]", "(hoy_ - d).days > 0]"), {"R1"}),
           "la Navidad no cruza el año": (rota_navidad, {"V1", "V3"}),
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
