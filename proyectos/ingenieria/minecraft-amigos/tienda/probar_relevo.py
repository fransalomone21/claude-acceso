"""El testigo (relevo.py, docs/25; L1-55, L1-56, L1-57), con dos Casas de verdad en esta maquina (:8781 y :8782), carpetas
propias y un server de mentira que toma session.lock, escucha su puerto y anota cada arranque ADENTRO del mundo.

Lo que se mide despues de cada paso: (a) el testigo esta en una Casa o en ninguna, nunca en dos; (b) hay un server prendido
como mucho; (c) la historia guardada en el mundo del que tiene el testigo es la lista completa de arranques, en orden: si el
mundo se partiera en dos, faltaria uno. Con Drive (L1-58; aca, una carpeta manejada por el mismo rclone) se mide ademas que
lo guardado alla sea la historia entera; 'sin internet' es que rclone no conteste.

  python probar_relevo.py             los casos y el azar, sin Drive y con Drive
  python probar_relevo.py --nube      solo lo de Drive
  python probar_relevo.py --sabotaje  las mismas medidas con el testigo roto a proposito: tienen que dar ROJO
"""
import json, os, random, shutil, subprocess, sys, tempfile, threading, time, urllib.error, urllib.request

AQUI = os.path.dirname(os.path.abspath(__file__))
PUERTOS = {"note": 8781, "pc": 8782}
MC = {"note": 25591, "pc": 25592}   # en la vida real es el mismo puerto en dos maquinas; aca, una sola maquina

SERVER_FALSO = r'''
import msvcrt, os, socket, sys, threading, uuid
casa, puerto, nivel, bitacora = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
os.makedirs(nivel, exist_ok=True)
lock = open(os.path.join(nivel, "session.lock"), "a+b"); lock.write(b"x"); lock.flush(); lock.seek(0)
msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
marca = casa + " " + uuid.uuid4().hex[:8]
for f in (os.path.join(nivel, "historia.txt"), bitacora):
    with open(f, "a", encoding="utf-8") as h: h.write(marca + "\n")
with open(os.path.join(nivel, "region.mca"), "wb") as f: f.write(os.urandom(200000))
s = socket.socket(); s.bind(("127.0.0.1", puerto)); s.listen(8)
def aceptar():
    while True:
        try: s.accept()[0].close()
        except OSError: return
threading.Thread(target=aceptar, daemon=True).start()
for l in sys.stdin:
    if l.strip() == "stop": break
with open(os.path.join(nivel, "level.dat"), "w") as f: f.write(marca)
os._exit(0)
'''

CASA_FALSA = r'''
import os, runpy, sys, time
tienda, casa, puerto, mc, bitacora, mutante = sys.argv[1:7]
sys.path.insert(0, tienda); os.chdir(tienda)
import armar as A, mundos as M, nube as N, relevo as R
A.comando_server = lambda: [sys.executable, os.path.join(M.RAIZ, "server_falso.py"), casa, mc, "mundo", bitacora]
A.sincronizar_server = lambda log=print, propio=None, mundo=None: R.exigir(mundo) if mutante != "sin-puerta" else None
M.aviso_memoria = lambda m, libre=None: ""
R._aprendidos = lambda: {}   # las IP de casa que publica la vecina llevan a la Casa DE VERDAD (:8765): aca no se usan (2026-12-24)
uno, leer = M.uno, M.leer
M.leer = lambda: [dict(m, puerto=int(mc)) for m in leer()]   # el puerto de esta "maquina"
# cada rotura toca UNA cosa y deja andar el resto: si el mutante se traba solo, la medida no prueba nada (2026-12-24)
ceder, traer, copiar = R.ceder, R.traer, R._copiar
if mutante == "cede-sin-anotar":      # la que cede no anota que cedio
    def sin_anotar(mid, *resto):
        antes = open(R._ruta(mid)).read()
        r = ceder(mid, *resto)
        open(R._ruta(mid), "w").write(antes)
        return r
    R.ceder = sin_anotar
if mutante == "sin-puerta":           # prende sin mirar el testigo
    R.traer = lambda mid, log=print, tomar=True: None if tomar else traer(mid, log, tomar=False)
    R._vecina_prendida = lambda *a, **k: (None, None)
if mutante == "sin-huella":           # toma el testigo sin haber traido lo ultimo
    R._copiar = lambda host, mid, log: (R._pedir(host, f"/api/relevo/{mid}/manifiesto?para={casa}")[1]
                                        if os.path.exists(M.REGISTRO) else copiar(host, mid, log))
d = os.path.dirname(bitacora)
rclone, transferir = N._rclone, N._transferir
def con_internet(f):
    def g(*a, **k):
        if os.path.exists(os.path.join(d, "sin-internet-" + casa)): raise N.SinNube("Drive no contesta (sin internet)")
        return f(*a, **k)
    return g
N._rclone, N._transferir = con_internet(rclone), con_internet(transferir)
R.REINTENTO_S = R.REINTENTO_ERROR_S = 1
cuidar = R.cuidar_nube
R.cuidar_nube = lambda log: cuidar(log, 1)
if mutante == "nube-sin-carrera":     # reclama y no mira si otra gano
    def reclamar(mid, visto, para):
        n = N.anotar(mid, visto["pase"] + 1, para, visto["turno"], visto["huella"])
        return {"pase": visto["pase"] + 1, "turno": visto["turno"], "nombre": n}
    N.reclamar = reclamar
if mutante == "nube-sin-anotar":      # deja el mundo en Drive y no lo anota aca
    escribir = R.escribir
    R.escribir = lambda mid, pase, para, *r, **k: None if para == "nube" else escribir(mid, pase, para, *r, **k)
if mutante == "nube-sin-contenido":   # toma el testigo de Drive sin traer lo ultimo
    contenido = R._contenido
    R._contenido = lambda mid, *r: None if os.path.exists(M.REGISTRO) else contenido(mid, *r)
if mutante == "nube-optimista":       # sin internet, abre igual sin preguntarle a nadie
    prender = R.prender
    R.prender = lambda mid, en="auto", log=print, a_ciegas=False: prender(mid, en, log, True)
if mutante == "nube-borra-la-que-vale":   # limpia sin mirar que version marca el testigo de Drive
    limpiar = N.limpiar
    def sin_mirar(mid, hay, nuevo):
        ts = N.testigos
        N.testigos = lambda m: [dict(t, huella="") for t in ts(m)]
        try: return limpiar(mid, hay, nuevo)
        finally: N.testigos = ts
    N.limpiar = sin_mirar
if mutante == "no-mira-de-nuevo":     # si la otra lo solto en el medio, se rinde
    R.traer = lambda mid, log=print, tomar=True, otra=True: traer(mid, log, tomar, otra=False)
copiar_ya = R._copiar
def con_demora(host, mid, log, *r):   # la otra termina de guardarlo justo entre que la mire y que le pido el mundo
    c = os.path.join(d, "espera-" + casa)
    if os.path.exists(c):
        os.remove(c)
        for _ in range(150):
            if R._pedir(host, "/api/relevo")[1]["mundos"][mid]["para"] == "nube": break
            time.sleep(.2)
    return copiar_ya(host, mid, log, *r)
R._copiar = con_demora
def cortable(donde, nombre):          # un corte de luz justo antes o justo despues de un paso
    f = getattr(donde, nombre)
    def g(*a, **k):
        def corte(cuando):
            c = os.path.join(d, "corte-" + casa)
            if os.path.exists(c) and open(c).read() == nombre + ":" + cuando:
                os.remove(c); os._exit(9)
        corte("antes")
        r = f(*a, **k)
        corte("despues")
        return r
    setattr(donde, nombre, g)
for n in ("subir", "bajar", "guardar_manifiesto", "limpiar", "anotar", "reclamar"): cortable(N, n)
for n in ("escribir", "_aplicar", "_contenido"): cortable(R, n)
sys.argv = ["tienda.py", puerto]
runpy.run_path(os.path.join(tienda, "tienda.py"), run_name="__main__")
'''


class Banco:
    def __init__(self, mutante="nada", nube=False):
        # dos tandas a la vez usan los mismos puertos y se contestan entre ellas: da rojo por cualquier cosa (2026-12-24)
        if [p for p in list(PUERTOS.values()) + list(MC.values()) if self.escucha(p)]:
            sys.exit("NO CORRI: ya hay otra tanda de estas pruebas andando (o quedo una a medias)")
        self.d = tempfile.mkdtemp(prefix="mc-relevo-")
        self.bitacora = os.path.join(self.d, "bitacora.txt")
        self.mutante, self.p, self.nube = mutante, {}, os.path.join(self.d, "nube") if nube else None
        open(self.bitacora, "w").close()
        open(os.path.join(self.d, "casa.py"), "w", encoding="utf-8").write(CASA_FALSA)
        for c, otra in (("note", "pc"), ("pc", "note")):
            r = self.raiz(c)
            os.makedirs(os.path.join(r, "publicado"))
            open(os.path.join(r, "server_falso.py"), "w", encoding="utf-8").write(SERVER_FALSO)
            json.dump({"casa": c, "nombre": {"note": "la notebook", "pc": "la PC"}[c], "publica": c == "note", "orden": int(c == "pc"),
                       "vecinas": [{"casa": otra, "nombre": {"note": "la notebook", "pc": "la PC"}[otra], "orden": int(otra == "pc"),
                                    "hosts": [f"127.0.0.1:{PUERTOS[otra]}"]}],
                       **({"nube": {"remoto": self.nube.replace(os.sep, "/"), "asentar": 0.6}} if nube else {})}, open(os.path.join(r, "casa.json"), "w"))
        r = self.raiz("note")
        m = {"id": "juguete", "nombre": "Juguete", "combo": None, "concepto": "", "version": "1.21.1-neoforge", "puerto": MC["note"],
             "carpeta": "server-juguete", "nivel": "mundo", "ram_gb": 1, "estado": "vivo", "instancia": None, "legado": [], "relevo": True}
        json.dump([m], open(os.path.join(r, "mundos.json"), "w"))
        json.dump({"nombre": "Juguete", "publicado": "x", "mods": [{"url": "archivos/propio%20uno.jar"}, {"url": "https://x/y.jar"}]},
                  open(os.path.join(r, "publicado", "mundo-juguete.json"), "w"))
        os.makedirs(os.path.join(r, "publicado", "archivos"))
        open(os.path.join(r, "publicado", "archivos", "propio uno.jar"), "wb").write(b"jar propio")
        s = os.path.join(r, "server-juguete")
        for f, b in (("mods/a.jar", b"a" * 5000), ("mods/b.jar", b"b"), ("mundo/data/ñandú.dat", b"n"), ("mundo/viejo.mca", b"v"),
                     ("libraries/l.jar", b"l"), ("logs/latest.log", b"no viaja"), ("server.properties", b"x=1")):
            os.makedirs(os.path.dirname(os.path.join(s, f)), exist_ok=True)
            open(os.path.join(s, f), "wb").write(b)
        os.makedirs(os.path.join(r, "relevo"))
        json.dump({"pase": 1, "para": "note", "turno": 0, "fecha": "2026-12-24 12:00:00"}, open(self.testigo("note"), "w"))
        for c in PUERTOS:
            self.subir(c)

    @staticmethod
    def escucha(puerto):
        import socket
        try:
            socket.create_connection(("127.0.0.1", puerto), timeout=0.3).close()
            return True
        except OSError:
            return False

    def raiz(self, c):
        return os.path.join(self.d, c)

    def testigo(self, c):
        return os.path.join(self.raiz(c), "relevo", "juguete.json")

    def subir(self, c):
        env = dict(os.environ, TIENDA_RAIZ=self.raiz(c), PYTHONUTF8="1", CASA_HOST="127.0.0.1")
        log = open(os.path.join(self.d, f"{c}.log"), "a", encoding="utf-8")
        self.p[c] = subprocess.Popen([sys.executable, os.path.join(self.d, "casa.py"), AQUI, c, str(PUERTOS[c]), str(MC[c]),
                                      self.bitacora, self.mutante], env=env, stdout=log, stderr=log, stdin=subprocess.DEVNULL)
        for _ in range(100):
            if self.pedir(c, "/api/relevo")[0] == 200:
                return
            time.sleep(0.1)
        raise RuntimeError(f"la Casa {c} no subio: {open(os.path.join(self.d, c + '.log'), encoding='utf-8').read()[-1500:]}")

    def matar(self, c):
        """Un corte de luz: la Casa y su server mueren sin guardar."""
        subprocess.run(["taskkill", "/PID", str(self.p[c].pid), "/T", "/F"], capture_output=True)
        self.p[c].wait()

    def internet(self, c, hay):
        f = os.path.join(self.d, "sin-internet-" + c)
        if hay and os.path.exists(f):
            os.remove(f)
        elif not hay:
            open(f, "w").close()

    def cortar_en(self, c, donde):
        open(os.path.join(self.d, "corte-" + c), "w").write(donde)

    def murio(self, c, tope=60):
        try:
            self.p[c].wait(tope)
            return True
        except subprocess.TimeoutExpired:
            return False

    def en_nube(self):
        """El testigo que vale en Drive (el pase mas alto) y la historia de esa version."""
        try:
            n = max(os.listdir(os.path.join(self.nube, "juguete", "testigo")))
        except (OSError, ValueError):
            return None, None
        pase, para, _, h, _ = n.split(".")
        if para != "nube":
            return para, None
        lista = os.path.join(self.nube, "juguete", "manifiestos", f"{pase}-{h}.json")
        if not os.path.exists(lista):
            return "nube", f"INCOMPLETA: a la version que vale en Drive (pase {int(pase)}) le falta la lista"
        man = json.load(open(lista, encoding="utf-8"))
        faltan = [a["ruta"] for a in man["archivos"] if a["bytes"] and not os.path.exists(os.path.join(self.nube, "juguete", "objetos", a["sha1"]))]
        if faltan:
            return "nube", f"INCOMPLETA: a la version que vale en Drive (pase {int(pase)}) le faltan {len(faltan)} archivos"
        sha = next((a["sha1"] for a in man["archivos"] if a["ruta"] == "server/mundo/historia.txt"), None)
        return para, open(os.path.join(self.nube, "juguete", "objetos", sha), encoding="utf-8").read().split("\n")[:-1] if sha else []

    def guardado(self, tope=30):
        """Espera a que el mundo quede en Drive, sin duena."""
        return espera(lambda: self.en_nube()[0] == "nube" and not self.duenas(), tope)

    def pedir(self, c, ruta, cuerpo=None, tope=120):
        q = urllib.request.Request(f"http://127.0.0.1:{PUERTOS[c]}{ruta}", method="GET" if cuerpo is None else "POST",
                                   data=None if cuerpo is None else json.dumps(cuerpo).encode())
        try:
            with urllib.request.urlopen(q, timeout=tope) as r:
                return r.status, json.loads(r.read())
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read() or b"{}")
        except (OSError, ValueError) as e:
            return 0, {"motivo": str(e)}

    def prender(self, a, en="auto", **mas):
        return self.pedir(a, "/api/server/juguete/prender", dict({"en": en}, **mas))[1]

    def apagar(self, a):
        return self.pedir(a, "/api/server/juguete/apagar", {})[1]

    def duenas(self):
        out = []
        for c in PUERTOS:
            try:
                if json.load(open(self.testigo(c)))["para"] == c:
                    out.append(c)
            except (OSError, ValueError, KeyError):
                pass
        return out

    def prendidos(self):
        return [c for c, p in MC.items() if self.escucha(p)]

    def historia(self, c):
        try:
            return open(os.path.join(self.raiz(c), "server-juguete", "mundo", "historia.txt"), encoding="utf-8").read().split("\n")[:-1]
        except OSError:
            return []

    def mal(self):
        """'' si el mundo sigue siendo uno solo; si no, que se partio."""
        d, p = self.duenas(), self.prendidos()
        if len(d) > 1:
            return f"el testigo esta en {d}"
        if len(p) > 1:
            return f"hay server prendido en {p}"
        if self.nube and "INCOMPLETA" in (self.en_nube()[1] or ""):
            return self.en_nube()[1]
        if d and self.nube and self.en_nube()[0] == "nube":   # Drive tambien cuenta: dos lugares de donde abrirlo
            alla = max(os.listdir(os.path.join(self.nube, "juguete", "testigo"))).split(".")[0]
            if int(alla) > json.load(open(self.testigo(d[0])))["pase"]:
                return f"el testigo esta en {d[0]} y tambien en Drive"
        hechos = open(self.bitacora, encoding="utf-8").read().split("\n")[:-1]
        if d and json.load(open(self.testigo(d[0]))).get("huella") is None:   # con huella: reclamado y a medio traer
            if self.historia(d[0]) != hechos:
                return f"la historia de {d[0]} tiene {len(self.historia(d[0]))} arranques y hubo {len(hechos)}"
        elif self.nube and not d:
            para, h = self.en_nube()
            if para == "nube" and h != hechos:
                return f"la historia de Drive tiene {len(h)} arranques y hubo {len(hechos)}"
        return ""

    def cerrar(self):
        for c in self.p:
            self.matar(c)
        shutil.rmtree(self.d, ignore_errors=True)


malos = []
EMPEZO = time.time()


def publicaciones():
    """Los mundos que se publicaron mientras esto corria. Publicar prende un server y un juego de prueba: con la maquina asi, una sola
    consulta de rclone paso de 0,3 s a mas de 90 y un caso dio MAL por tiempo (2026-12-24)."""
    d = os.path.join(os.path.expanduser("~"), "MinecraftServer", "tienda", "operar")
    return [f for f in (os.listdir(d) if os.path.isdir(d) else []) if f.endswith(".log") and os.path.getmtime(os.path.join(d, f)) > EMPEZO]


def caso(nombre, bien, detalle="", b=None):
    roto = b.mal() if b else ""
    ok = bool(bien) and not roto
    print(f"[{'BIEN' if ok else 'MAL'}] {nombre}" + (f": {detalle}" if detalle else "") + (f" -- {roto}" if roto else ""), flush=True)
    if not ok:
        malos.append(nombre)


def espera(cond, tope=15):
    t0 = time.time()
    while time.time() - t0 < tope:
        if cond():
            return True
        time.sleep(0.2)
    return False


def casos():
    b = Banco()
    try:
        r = b.prender("pc")
        caso("C1 desde la PC, automatico: lo prende la note", r.get("ok") and r.get("en") == "note" and b.prendidos() == ["note"], r.get("motivo"), b)
        r = b.prender("pc", "pc")
        caso("C2 prendido en la note, lo piden en la PC: no se prende otro", r.get("ok") and r.get("en") == "note" and b.prendidos() == ["note"], r.get("motivo"), b)
        time.sleep(5.5)
        m = b.pedir("pc", "/api/relevo")[1]
        ms = b.pedir("note", "/api/mundos")[1]["mundos"][0]
        caso("C3 /api/mundos dice donde corre", ms["en"] == "note" and ms["testigo"]["casa"] == "note", json.dumps(ms["testigo"]), b)
        r = b.apagar("pc")
        caso("C4 lo apaga la PC aunque corra en la note", r.get("ok") and b.prendidos() == [], r.get("motivo"), b)
        caso("C5 al apagar, la PC se lleva una copia sin el testigo", espera(lambda: b.historia("pc") == b.historia("note") and os.path.exists(b.testigo("pc")))
             and b.duenas() == ["note"], f"testigo en {b.duenas()}", b)
        os.remove(os.path.join(b.raiz("note"), "server-juguete", "mundo", "viejo.mca"))
        r = b.prender("note", "pc")
        s = os.path.join(b.raiz("pc"), "server-juguete")
        caso("C6 el pase a la PC", r.get("ok") and b.duenas() == ["pc"] and b.prendidos() == ["pc"], r.get("motivo"), b)
        caso("C7 viajo lo que va y nada mas", os.path.exists(os.path.join(s, "mundo", "data", "ñandú.dat")) and os.path.exists(os.path.join(s, "libraries", "l.jar"))
             and not os.path.exists(os.path.join(s, "logs", "latest.log")) and not os.path.exists(os.path.join(s, "mundo", "viejo.mca"))
             and os.path.exists(os.path.join(b.raiz("pc"), "publicado", "archivos", "propio uno.jar")), "", b)
        time.sleep(5.5)
        ms = b.pedir("note", "/api/mundos")[1]["mundos"][0]
        caso("C8 la note ve que corre en la PC", ms["prendido"] and ms["en"] == "pc", ms["en"], b)

        b.matar("pc")
        n = len(b.historia("pc"))
        r = b.prender("note")
        caso("S1 la PC se apago de golpe con el testigo: la note NO prende y la nombra", not r.get("ok") and "la PC" in r.get("motivo", "") and not b.prendidos(), r.get("motivo"), b)
        b.subir("pc")
        r = b.prender("note")
        caso("C9 vuelve la PC: el mundo pasa a la note con lo ultimo", r.get("ok") and b.duenas() == ["note"] and len(b.historia("note")) == n + 1, r.get("motivo"), b)
        b.apagar("note")

        # S2: la note cede y la respuesta se pierde (la PC no llega a anotar)
        time.sleep(2)
        man = b.pedir("note", "/api/relevo/juguete/manifiesto?para=pc")[1]
        code, r = b.pedir("note", "/api/relevo/juguete/ceder", {"a": "pc", "pase": 0, "para": None, "turno": man["turno"], "huella": man["huella"]})
        caso("S2 cedido y perdido en el camino: no lo tiene nadie", code == 200 and b.duenas() == [], json.dumps(r), b)
        r2 = b.pedir("note", "/api/relevo/juguete/ceder", {"a": "pc", "pase": 0, "para": None, "turno": man["turno"], "huella": man["huella"]})[1]
        caso("S3 pedirlo de nuevo da el mismo pase", r2 == r, json.dumps(r2), b)
        x = b.prender("note", "note")
        caso("S4 la note lo recupera (la PC nunca lo tomo) con un pase mas alto", x.get("ok") and b.duenas() == ["note"] and
             json.load(open(b.testigo("note")))["pase"] == r["pase"] + 1, x.get("motivo"), b)
        b.apagar("note")
        time.sleep(1)
        code, r = b.pedir("note", "/api/relevo/juguete/ceder", {"a": "pc", "pase": 0, "para": None, "turno": 0, "huella": "vieja"})
        caso("S5 cedersela con una copia vieja: rechazado", code == 409 and "cambió" in r["motivo"], r.get("motivo"), b)
        code, r = b.pedir("note", "/api/relevo/juguete/ceder", {"a": "intruso", "pase": 0, "para": None, "turno": 0, "huella": ""})
        caso("S6 una maquina que nadie declaro: rechazada", code == 409, r.get("motivo"), b)
        for ruta in ("server/../../casa.json", "server/logs/latest.log", "pack/../casa.json", "otra/x", "server/C:/Windows/win.ini"):
            code = b.pedir("note", "/api/relevo/juguete/archivo?ruta=" + ruta)[0]
            caso(f"S7 pedir {ruta}: negado", code == 409, str(code))
        r = b.pedir("note", "/api/relevo/juguete/pasar", {"a": "pc"})[1]
        caso("C10 pasarlo sin prender", r.get("ok") and b.duenas() == ["pc"] and not b.prendidos(), r.get("motivo"), b)
        p = subprocess.run([sys.executable, "-c", "import relevo as R; R.exigir('juguete')"], cwd=AQUI, capture_output=True, text=True,
                           encoding="utf-8", env=dict(os.environ, TIENDA_RAIZ=b.raiz("note"), PYTHONUTF8="1"))
        caso("S8 la puerta de los .bat en la que no lo tiene", p.returncode != 0 and "lo tiene la PC" in p.stderr, p.stderr.strip().split("\n")[-1], b)

        guardado = open(b.testigo("pc"), encoding="utf-8").read()
        open(b.testigo("pc"), "w").write('{"pase": 9')
        r = b.prender("pc", "pc")
        caso("S9 testigo roto: no se prende", not r.get("ok") and "roto" in r.get("motivo", ""), r.get("motivo"))
        os.remove(b.testigo("pc"))
        r = b.prender("pc", "pc")
        caso("S10 testigo borrado: no se prende", not r.get("ok") and "falta el testigo" in r.get("motivo", ""), r.get("motivo"))
        open(b.testigo("pc"), "w", encoding="utf-8").write(guardado)

        rs = {}
        hs = [threading.Thread(target=lambda c=c: rs.__setitem__(c, b.prender(c, c))) for c in PUERTOS]
        [h.start() for h in hs]; [h.join() for h in hs]
        caso("S11 las dos piden prenderlo a la vez", len(b.prendidos()) == 1, " / ".join(f"{c}: {r.get('ok')} {r.get('motivo', '')[:60]}" for c, r in rs.items()), b)
        b.apagar("note")
    finally:
        b.cerrar()


DEJAR = [f"{p}:{c}" for p in ("subir", "guardar_manifiesto", "limpiar", "escribir", "anotar") for c in ("antes", "despues")]
TOMAR = [f"{p}:{c}" for p in ("bajar", "_aplicar", "_contenido", "anotar", "reclamar", "escribir") for c in ("antes", "despues")]


def casos_nube():
    b = Banco(nube=True)
    try:
        r = b.prender("pc", "pc")   # recien prendidas, la note lo esta subiendo justo cuando la PC se lo pide
        caso("N0 lo pide la PC mientras la note lo guarda en Drive", r.get("ok") and b.prendidos() == ["pc"], r.get("motivo"), b)
        b.apagar("pc"); b.guardado()
        r = b.prender("pc", "note")
        caso("N1 prende en la note", r.get("ok") and b.prendidos() == ["note"], r.get("motivo"), b)
        t = (b.pedir("note", "/api/mundos")[1]["mundos"][0].get("nube") or {}).get("texto", "")
        caso("N1b prendido no dice que está guardando: dice cuándo se guarda", t == "Se guarda en Drive cuando apagues el server", t)
        b.apagar("note")
        caso("N2 al apagar queda en Drive y sin duena", b.guardado(), str(b.en_nube()[0]), b)
        ms = b.pedir("note", "/api/mundos")[1]["mundos"][0]
        caso("N3 el programa dice que ya se puede apagar", "ya podés apagar la notebook" in (ms.get("nube") or {}).get("texto", ""), str(ms.get("nube")))
        b.matar("note")
        r = b.prender("pc")
        caso("N4 la note apagada: lo abre la PC con lo ultimo", r.get("ok") and r.get("en") == "pc" and b.duenas() == ["pc"], r.get("motivo"), b)
        s = os.path.join(b.raiz("pc"), "server-juguete")
        caso("N5 viajo lo que va (nombres con enie, el jar propio) y nada mas", os.path.exists(os.path.join(s, "mundo", "data", "ñandú.dat"))
             and os.path.exists(os.path.join(b.raiz("pc"), "publicado", "archivos", "propio uno.jar")) and not os.path.exists(os.path.join(s, "logs", "latest.log")))
        b.subir("note")
        time.sleep(1.5)
        r = b.prender("note", "note")
        caso("N6 prendido en la PC, lo piden en la note: no se prende otro", r.get("en") == "pc" and b.prendidos() == ["pc"], r.get("motivo"), b)
        b.apagar("note")
        b.guardado()
        b.matar("pc")
        r = b.prender("note")
        caso("N7 al reves: la PC apagada, lo abre la note", r.get("ok") and b.duenas() == ["note"], r.get("motivo"), b)
        b.apagar("note")
        b.guardado()
        b.subir("pc")
        n = len(os.listdir(os.path.join(b.nube, "juguete", "manifiestos")))
        caso("N8 en Drive quedan dos versiones, no todas", n == 2, f"{n} listas")

        # dos reclamos a la vez, sin verse (cada una mira solo a Drive)
        for i in range(4):
            for c in PUERTOS:
                b.pedir(c, "/api/relevo")
            hosts = {c: open(os.path.join(b.raiz(c), "casa.json"), encoding="utf-8").read() for c in PUERTOS}
            for c in PUERTOS:
                open(os.path.join(b.raiz(c), "casa.json"), "w", encoding="utf-8").write(hosts[c].replace("127.0.0.1:87", "127.0.0.1:97"))
            rs = {}
            hs = [threading.Thread(target=lambda c=c: rs.__setitem__(c, b.prender(c, c))) for c in PUERTOS]
            [h.start() for h in hs]; [h.join() for h in hs]
            uno = b.prendidos()
            caso(f"N9.{i} las dos lo piden a la vez sin verse: una sola", len(uno) == 1 and sum(bool(r.get("ok")) for r in rs.values()) == 1,
                 " / ".join(f"{c}: {r.get('ok')} {(r.get('motivo') or '')[:70]}" for c, r in rs.items()), b)
            for c in PUERTOS:
                open(os.path.join(b.raiz(c), "casa.json"), "w", encoding="utf-8").write(hosts[c])
            b.apagar(uno[0]) if uno else None
            b.guardado()

        # sin internet
        b.internet("note", False); b.internet("pc", False)
        r = b.prender("pc", "pc")
        caso("I1 sin internet pero viendose: se arreglan entre las dos", r.get("ok") and b.duenas() == ["pc"], r.get("motivo"), b)
        b.apagar("pc")
        time.sleep(3)
        ms = b.pedir("pc", "/api/mundos")[1]["mundos"][0]
        caso("I2 sin internet no dice que se puede apagar", "no se abre en otra" in ms["nube"]["texto"] and b.duenas() == ["pc"], ms["nube"]["texto"], b)
        b.matar("note")
        r = b.prender("pc", "pc")
        caso("I3 sola y sin internet, pero con el testigo: abre sin preguntar", r.get("ok"), r.get("motivo"), b)
        b.apagar("pc")
        b.internet("pc", True)
        caso("I4 vuelve internet: se guarda solo", b.guardado(), "", b)
        b.internet("pc", False)
        r = b.prender("pc", "pc")
        caso("I5 sola, sin internet y con el mundo en Drive: no abre, pregunta", not r.get("ok") and r.get("confirmar") == "ciegas" and not b.prendidos(), r.get("motivo"), b)
        r = b.prender("pc", "pc", a_ciegas=True)
        caso("I6 la persona dice que nadie lo abrio: abre", r.get("ok") and b.duenas() == ["pc"], r.get("motivo"))
        b.internet("pc", True)
        caso("I7 vuelve internet con el server prendido: queda en regla", espera(lambda: "ciegas" not in json.load(open(b.testigo("pc"))) and b.en_nube()[0] == "pc"), str(b.en_nube()[0]), b)
        b.apagar("pc")
        b.guardado()

        # se parte de verdad: la PC a ciegas y la note por Drive
        b.internet("pc", False)
        b.prender("pc", "pc", a_ciegas=True)
        b.apagar("pc")
        b.matar("pc")
        b.subir("note"); b.internet("note", True)
        r = b.prender("note", "note")
        b.apagar("note"); espera(lambda: b.en_nube()[0] == "nube")
        caso("P1 la note lo abrio por Drive sin saber de la PC", r.get("ok"), r.get("motivo"))
        b.matar("note")
        antes = b.historia("pc")
        b.subir("pc"); b.internet("pc", True)
        caso("P2 al volver internet la PC ve que se partio", espera(lambda: json.load(open(b.testigo("pc"))).get("partido")), "")
        r = b.prender("pc", "pc")
        caso("P3 partido no se abre: pregunta cual, y no piso nada", r.get("confirmar") == "partido" and b.historia("pc") == antes and not b.prendidos(), r.get("motivo"))
        r = b.pedir("pc", "/api/relevo/juguete/resolver", {"con": "alla"})[1]
        guardados = [x for x in os.listdir(os.path.join(b.raiz("pc"), "respaldos", "juguete")) if x.startswith("partido-")]
        r2 = b.prender("pc", "pc")
        caso("P4 elige el otro: sigue ese, y el de aca quedo respaldado", r.get("ok") and r2.get("ok") and len(guardados) == 1 and b.historia("pc")[:-1] != antes,
             f"{r.get('motivo')} / {r2.get('motivo')}")
        b.apagar("pc"); b.guardado()
        # y al reves: se queda con el de aca
        b.internet("pc", False)
        b.prender("pc", "pc", a_ciegas=True); b.apagar("pc"); b.matar("pc")
        b.subir("note")
        b.prender("note", "note"); b.apagar("note"); espera(lambda: b.en_nube()[0] == "nube"); b.matar("note")
        antes = b.historia("pc")
        b.subir("pc"); b.internet("pc", True)
        espera(lambda: json.load(open(b.testigo("pc"))).get("partido"))
        r = b.pedir("pc", "/api/relevo/juguete/resolver", {"con": "aca"})[1]
        r2 = b.prender("pc", "pc")
        caso("P5 elige el de aca: sigue ese, y el otro quedo conservado en Drive", r.get("ok") and r2.get("ok") and b.historia("pc")[:-1] == antes
             and len(os.listdir(os.path.join(b.nube, "juguete", "conservados"))) == 1, f"{r.get('motivo')} / {r2.get('motivo')}")
    finally:
        b.cerrar()


def a_ciegas(mutante):
    """La PC sola y sin internet pide un mundo que esta en Drive; se apaga, y la note lo abre por Drive. El azar casi nunca
    arma esta secuencia (3 semillas, 2026-12-24): va derecho."""
    b = Banco(mutante, nube=True)
    try:
        b.prender("pc", "pc")
        if b.duenas() != ["pc"]:
            return "no se pudo armar el caso"
        b.apagar("pc"); b.guardado()
        b.matar("note")
        b.internet("pc", False)
        b.prender("pc", "pc")
        b.matar("pc")
        b.subir("note")
        b.prender("note", "note")
        return b.mal()
    finally:
        b.cerrar()


def casos_mixto():
    """La PC todavia no entra a Drive (falta el inicio de sesion de Fran ahi) y la note si."""
    b = Banco(nube=True)
    try:
        b.matar("pc")
        f = os.path.join(b.raiz("pc"), "casa.json")
        c = json.load(open(f)); del c["nube"]; json.dump(c, open(f, "w"))
        b.subir("pc")
        b.prender("note", "note"); b.apagar("note"); b.guardado()
        r = b.prender("pc", "pc")
        caso("X1 la PC sin Drive, con la note a la vista: se lo pide a ella", r.get("ok") and b.duenas() == ["pc"] and b.en_nube()[0] == "pc", r.get("motivo"), b)
        b.apagar("pc")
        time.sleep(3)
        ms = b.pedir("pc", "/api/mundos")[1]["mundos"][0]
        caso("X2 la PC sin Drive no promete que se puede apagar", b.duenas() == ["pc"] and "ya podés" not in str(ms.get("nube")), str(ms.get("nube")), b)
        r = b.prender("note", "note")
        caso("X3 vuelve a la note", r.get("ok") and b.duenas() == ["note"], r.get("motivo"), b)
        b.apagar("note"); b.guardado(); b.matar("note")
        r = b.prender("pc", "pc")
        caso("X4 la PC sin Drive y la note apagada: no abre sola", not r.get("ok") and not b.prendidos(), r.get("motivo"), b)
    finally:
        b.cerrar()


def cortes():
    """Un corte de luz en cada paso de dejar y de tomar, y despues la otra lo pide sola y con la que se corto de vuelta."""
    b = Banco(nube=True)
    try:
        for paso in DEJAR:
            b.prender("note", "note")
            b.cortar_en("note", paso)
            b.apagar("note")
            murio = b.murio("note")
            medio = b.mal()
            r = b.prender("pc", "pc")   # la note, muerta: abre si llego a quedar en Drive; si no, dice quien lo tiene
            sola = b.mal() or ("" if r.get("ok") or "la notebook" in r.get("motivo", "") else f"motivo raro: {r}")
            b.subir("note")
            r2 = {} if r.get("ok") else b.prender("pc", "pc")
            if not r.get("ok") and not r2.get("ok"):
                b.guardado(); r2 = b.prender("pc", "pc")
            caso(f"D {paso}", murio and not medio and not sola and (r.get("ok") or r2.get("ok")),
                 f"sola: {'abre' if r.get('ok') else 'no abre'}" + (f" -- {medio or sola or r2.get('motivo')}" if medio or sola or not (r.get('ok') or r2.get('ok')) else ""), b)
            b.apagar("pc")
            if not b.guardado():
                caso(f"D {paso}: al final no quedo en Drive", False, str(b.duenas()), b)
        for paso in TOMAR:
            b.matar("note")
            # la PC con una copia vieja: hay algo que bajar
            b.cortar_en("pc", paso)
            hs = os.path.join(b.raiz("pc"), "server-juguete", "mundo", "region.mca")
            open(hs, "ab").write(b"tocado")
            r0 = b.prender("pc", "pc")
            murio = b.murio("pc")
            medio = b.mal()
            b.subir("note")
            r = b.prender("note", "note")
            sola = b.mal() or ("" if r.get("ok") or "la PC" in r.get("motivo", "") else f"motivo raro: {r}")
            b.subir("pc")
            time.sleep(1)
            r2 = {} if r.get("ok") else b.prender("note", "note")
            caso(f"T {paso}", murio and not medio and not sola and (r.get("ok") or r2.get("ok")),
                 f"sola: {'abre' if r.get('ok') else 'no abre'}" + (f" -- {medio or sola or r2.get('motivo') or r0}" if medio or sola or not (r.get('ok') or r2.get('ok')) or not murio else ""), b)
            b.apagar("note")
            if not b.guardado():
                caso(f"T {paso}: al final no quedo en Drive", False, str(b.duenas()), b)
    finally:
        b.cerrar()


def limpieza(mutante="nada"):
    """'' si hasta anotar la version nueva sigue entera la que Drive marca. Lo encontro el azar con semilla 3 (2026-12-24): sin
    internet el mundo cambia de manos sin que Drive se entere; si despues una subida se corta y se vuelve a jugar, 'la anterior'
    pasaba a ser la cortada y se borraba la que valia."""
    b = Banco(mutante, nube=True)
    try:
        b.prender("note", "note"); b.apagar("note")
        if not b.guardado():
            return "no llego a guardarse la primera"
        for x in PUERTOS:
            b.internet(x, False)
        if not b.prender("note", "note").get("ok"):
            return "sin internet y viendose, no abrio"
        for x in PUERTOS:
            b.internet(x, True)
        for vuelta in (1, 2):   # la 1.a deja una lista de mas; la 2.a limpia con esa lista ahi
            b.cortar_en("note", "limpiar:despues")
            b.apagar("note")
            if not b.murio("note"):
                return f"la vuelta {vuelta} no se corto donde tenia que cortarse"
            roto = b.mal()
            b.subir("note")
            if roto:
                return f"vuelta {vuelta}: {roto}"
            if vuelta == 1 and not b.prender("note", "note").get("ok"):
                return "despues del corte no volvio a abrir"
        return "" if b.guardado() and not b.mal() else f"al final: {b.mal() or 'no quedo en Drive'}"
    finally:
        b.cerrar()


def carrera(mutante="nada"):
    """'' si la PC lo abre aunque la note termine de guardarlo justo entre que la PC la mira y le pide el mundo. Lo encontro N0 por
    azar (2026-12-24): contestaba «lo tiene Drive» y habia que tocar de nuevo."""
    b = Banco(mutante, nube=True)
    try:
        b.prender("pc", "pc"); b.apagar("pc")   # que ya lo conozca: si no, el que se lo pide a la note es el cuidador, de fondo
        if not b.guardado():
            return "no llego a guardarse la primera"
        b.prender("note", "note"); b.internet("note", False); b.apagar("note")
        time.sleep(3)   # la copia que la PC se lleva al apagarse la note
        if b.duenas() != ["note"]:
            return "no se pudo armar el caso"
        f = os.path.join(b.d, "espera-pc")
        open(f, "w").close()
        threading.Timer(2, lambda: b.internet("note", True)).start()
        r = b.prender("pc", "pc")
        if os.path.exists(f):
            return "no se armo: la PC no llego a pedirselo a la note"
        return "" if r.get("ok") and b.duenas() == ["pc"] and not b.mal() else f"{r.get('motivo')} {b.mal()}"
    finally:
        b.cerrar()


def azar_nube(mutante="nada", pasos=40, semilla=None):
    """Lo mismo que azar, con Drive, internet que va y viene y cortes en un paso cualquiera."""
    rnd = random.Random(semilla)
    b = Banco(mutante, nube=True)
    try:
        prendidas = 0
        for i in range(pasos):
            c, otra = rnd.sample(["note", "pc"], 2)
            que = rnd.choices(["prender", "apagar", "corte", "dos", "internet", "paso", "esperar"], [5, 5, 2, 3, 3, 3, 2])[0]
            if que == "prender":
                prendidas += bool(b.prender(c, rnd.choice(["auto", "note", "pc"])).get("ok"))
            elif que == "apagar":
                b.apagar(c)
            elif que == "corte":
                b.matar(c)
                b.prender(otra, rnd.choice(["auto", otra]))
                roto = b.mal()
                b.subir(c)
                if roto:
                    return f"paso {i} (corte de {c}): {roto}"
            elif que == "internet":
                b.internet(c, rnd.random() < 0.5)
            elif que == "esperar":
                time.sleep(rnd.uniform(0.5, 4))
            elif que == "paso":
                b.cortar_en(c, rnd.choice(DEJAR + TOMAR))
                b.prender(c, c); b.apagar(c)
                if not b.murio(c, 4):
                    f = os.path.join(b.d, "corte-" + c)
                    os.path.exists(f) and os.remove(f)
                if b.p[c].poll() is not None:
                    roto = b.mal()
                    b.subir(c)
                    if roto:
                        return f"paso {i} (corte en un paso de {c}): {roto}"
            else:
                hs = [threading.Thread(target=b.prender, args=(x, x)) for x in PUERTOS]
                [h.start() for h in hs]; [h.join() for h in hs]
            roto = b.mal()
            if roto:
                return f"paso {i} ({que} {c}): {roto}"
        for c in PUERTOS:
            b.internet(c, True)
            b.apagar(c)
        if not b.guardado(40):
            return f"al final no quedo en Drive: {b.duenas()} {b.en_nube()[0]} {b.mal()}"
        fin = b.prender("note")
        if not fin.get("ok") or b.mal() or not b.duenas():
            return f"al final no se pudo prender: {fin.get('motivo')} {b.mal()}"
        print(f"       {pasos} pasos, {prendidas} prendidas, {len(b.historia(b.duenas()[0]))} arranques en una sola historia", flush=True)
        return ""
    finally:
        b.cerrar()


def azar(mutante="nada", pasos=60, semilla=None):
    """Pedidos, cortes de luz y respuestas perdidas al azar; devuelve lo primero que se rompio, o ''."""
    rnd = random.Random(semilla)
    b = Banco(mutante)
    try:
        prendidas = 0
        for i in range(pasos):
            c, otra = rnd.sample(["note", "pc"], 2)
            que = rnd.choices(["prender", "apagar", "corte", "perdida", "dos"], [5, 5, 2, 1, 2])[0]
            if que == "prender":
                prendidas += bool(b.prender(c, rnd.choice(["auto", "note", "pc"])).get("ok"))
            elif que == "apagar":
                b.apagar(c)
            elif que == "corte":
                b.matar(c)
                b.prender(otra, rnd.choice(["auto", otra]))
                roto = b.mal()
                b.subir(c)
                if roto:
                    return f"paso {i} (corte de {c}): {roto}"
            elif que == "perdida":
                code, man = b.pedir(c, f"/api/relevo/juguete/manifiesto?para={otra}")
                if code == 200:
                    b.pedir(c, "/api/relevo/juguete/ceder", {"a": otra, "pase": 0, "para": None, "turno": man["turno"], "huella": man["huella"]})
            else:
                hs = [threading.Thread(target=b.prender, args=(x, x)) for x in PUERTOS]
                [h.start() for h in hs]; [h.join() for h in hs]
            roto = b.mal()
            if roto:
                return f"paso {i} ({que} {c}): {roto}"
        for c in PUERTOS:
            b.apagar(c)
        fin = b.prender("note")
        if not fin.get("ok") or b.mal() or not b.duenas():
            return f"al final no se pudo prender: {fin.get('motivo')} {b.mal()}"
        print(f"       {pasos} pasos, {prendidas} prendidas, {len(b.historia(b.duenas()[0]))} arranques en una sola historia", flush=True)
        return ""
    finally:
        b.cerrar()


if __name__ == "__main__":
    if "--carrera" in sys.argv:   # un caso y su rotura, en un minuto
        roto, mal = carrera(), carrera("no-mira-de-nuevo")
        caso("C la note lo termina de guardar justo cuando la PC se lo pide", not roto, roto)
        caso("M no-mira-de-nuevo: la medida lo ve", "lo tiene" in mal, mal or "NO LO VIO")
    elif "--sabotaje" in sys.argv:
        for mutante, debe in (("cede-sin-anotar", "el testigo esta en"), ("sin-puerta", "historia|prendido en"), ("sin-huella", "historia")):
            roto = azar(mutante, 40, 7)
            caso(f"M {mutante}: la medida lo ve", roto and any(d in roto for d in debe.split("|")), roto or "NO LO VIO")
        for mutante, debe in (("nube-sin-carrera", "el testigo esta en|prendido en"), ("nube-sin-anotar", "el testigo esta en|historia|prendido en"),
                              ("nube-sin-contenido", "historia")):
            for s in (7, 8, 9):
                roto = azar_nube(mutante, 40, s)
                if roto:
                    break
            caso(f"M {mutante}: la medida lo ve", roto and any(d in roto for d in debe.split("|")), roto or "NO LO VIO")
        roto = a_ciegas("nube-optimista")
        caso("M nube-optimista: la medida lo ve", "el testigo esta en" in roto, roto or "NO LO VIO")
        caso("M y sin la rotura, ese mismo camino da bien", not a_ciegas("nada"))
        roto = carrera("no-mira-de-nuevo")
        caso("M no-mira-de-nuevo: la medida lo ve", "lo tiene" in roto, roto or "NO LO VIO")
        roto = limpieza("nube-borra-la-que-vale")
        caso("M nube-borra-la-que-vale: la medida lo ve", "INCOMPLETA" in roto, roto or "NO LO VIO")
    else:
        t0 = time.time()
        if "--nube" not in sys.argv:
            casos()
            for s in (1, 2, 3):
                roto = azar(semilla=s)
                caso(f"A{s} azar con semilla {s}", not roto, roto)
        casos_nube()
        casos_mixto()
        cortes()
        roto = limpieza()
        caso("L la version que vale en Drive queda entera hasta anotar la nueva", not roto, roto)
        roto = carrera()
        caso("C la note lo termina de guardar justo cuando la PC se lo pide", not roto, roto)
        for s in (1, 2, 3):
            roto = azar_nube(semilla=s)
            caso(f"AN{s} azar con Drive, semilla {s}", not roto, roto)
        print(f"{time.time() - t0:.0f} s")
    print("TODO BIEN" if not malos else f"{len(malos)} MAL: {', '.join(malos)}")
    if malos and publicaciones():
        print(f"OJO: mientras corria se publico un mundo ({', '.join(publicaciones())}). Un MAL por tiempo puede ser la carga: repetir ese caso solo.")
    sys.exit(1 if malos else 0)
