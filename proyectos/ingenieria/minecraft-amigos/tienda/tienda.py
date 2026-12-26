"""La tienda: pagina local para tildar mods o elegir una combinacion, y el pack publicado que leen las instancias.

  python tienda.py            -> http://localhost:8765  (desde la PC o Kevin: http://10.147.20.2:8765)
  /               la pagina
  /api/catalogo   cartas, familias, combinaciones y lo publicado
  /api/armar      POST: siempre de un mundo (abajo); sin "mundo" ni "nuevo" responde 400 (el canal unico de antes no existe)
  /api/estado     el avance del armado en curso
  /pack/...       lo publicado (lista.json y los jars que no estan en Modrinth)
  -- S2 (mundos y servers, docs/14-mapa.md §2) --
  /api/mundos                    mundos.json mas si cada server esta prendido, quien juega y la memoria libre
  /pack/mundo-<id>.json          la lista de un mundo (mismo formato que lista.json)
  /pack/sha1/<sha1>              un mod de la lista de algun mundo, de la biblioteca: en casa y sin internet (L1-27, L1-34)
  POST /api/armar {"mundo": id, "cartas"?: [...], "reemplazar"?: true}   cambia los mods de UN mundo (respalda antes);
                  sin reemplazar, las cartas se suman al combo del mundo; con reemplazar, son la lista entera
  POST /api/armar {"nuevo": true, "nombre": "...", "combo": id, "ram_gb"?: n}   crea un mundo nuevo
  POST /api/server/<id>/prender | /apagar                      (prender avisa y no prende si no entra en memoria)
  POST /api/mundos/<id>/volver                                 vuelve al respaldo previo al ultimo cambio (L1-38)
  /api/mundos/<id>/reglas, y POST                              las reglas del mundo y quien usa comandos (reglas.py, docs/26)
  POST /api/mundos/<id>/estilo                                 los shaders y texturas, ya (en un mundo vivo van solos: _estilos)
  /api/app/<id>/<que>                                          lo que piden las cinco pestanas (app.py, docs/28)
  -- S3 (Minecraft.exe) --
  /api/programa, /programa/Minecraft.exe   la version publicada del programa (SHA-1) y el archivo (L1-36)
  -- dos Casas (relevo.py, docs/25) --
  /api/relevo                              quien es esta Casa y que testigos tiene
  /api/relevo/<id>/manifiesto, /archivo    el mundo, para la vecina que lo pide (con el server apagado)
  POST /api/relevo/<id>/ceder | /copiar | /pasar | /soltar | /resolver {"con": "aca"|"alla"}   (nube.py: Drive como tercero)
  POST /api/server/<id>/prender {"en": "auto"|"note"|"pc"}   en cualquiera de las dos; apagar, donde este prendido
  /api/codigo, /casa/codigo.zip            el codigo de la Casa, para que la otra maquina corra el mismo (casa_pc.pyw)
  /casa/instalar-casa-pc.ps1, /casa/casa_pc.pyw   con lo que la PC arma su Casa (el boton de Minecraft.exe)
"""
import hashlib, json, math, os, re, shutil, sys, threading, time, urllib.parse
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler

import armar as A
import mundos as M
import relevo as R
from perfil import P, PERFILES, VERSION

PUERTO = P["puerto_web"]   # 8765 la 1.21.1, 8766 la 1.21.4 (TIENDA_VERSION=1.21.4)
WEB = os.path.join(A.AQUI, "web")
_estado = {"ocupado": False, "log": [], "resultado": None}
_lock = threading.Lock()


def memoria_gb(es):
    """Estimada, calibrada con la recomendacion de Better MC 5 (269 mods -> 8 GB)."""
    mb = sum(e["bytes"] for e in es) / 1e6
    return max(4, math.ceil(2.5 + len(es) * 0.0155 + mb * 0.004))


def choques_por_carta(cur):
    """Las reglas que bloquean (choques.json + incompatibles.json), llevadas a cartas: {carta: [{carta, motivo}]} para que
    la pagina no deje sumar una carta que choca con el carrito, y {carta: motivo} de las que no van solas (L1-22, L1-23)."""
    de_mod = {}
    for c in cur["cartas"]:
        for s in c["mods"]:
            de_mod.setdefault(s, []).append(c["id"])
    choca, sola = {}, {}
    for r in A.reglas_de_choque():
        if not r.get("bloquea") or r.get("minecraft") not in (None, A.MC):
            continue
        grupos = [de_mod.get(s, []) for s in r["mods"]] if "mods" in r else [[x] for x in r["cartas"]]
        if len(grupos) == 1:
            for x in grupos[0]:
                sola[x] = r["motivo"]
            continue
        for i, a in enumerate(grupos):
            for b in grupos[i + 1:]:
                for x in a:
                    for y in b:
                        if x != y:
                            choca.setdefault(x, []).append({"carta": y, "motivo": r["motivo"]})
                            choca.setdefault(y, []).append({"carta": x, "motivo": r["motivo"]})
    return choca, sola


def receta(c):
    """E5 (L1-28): el concepto de un combo en una linea: que es, que no tiene y su balance."""
    k = c.get("concepto") or {}
    partes = [k.get("es") or c["desc"]]
    if k.get("no_tiene"):
        partes.append("No tiene: " + k["no_tiene"])
    if k.get("balance"):
        partes.append("Balance: " + k["balance"])
    return ". ".join(p.rstrip(".") for p in partes) + "."


def catalogo():
    cat, cur = A.cargar()
    choca, sola = choques_por_carta(cur)
    cartas = []
    for c in cur["cartas"]:
        ps = [cat["proyectos"][m] for m in c["mods"]]
        mb = sum(cat["versiones"][m]["bytes"] for m in c["mods"]) / 1e6
        # 2 o 3 fotos del mod (las que el autor eligio en Modrinth): primero las del mod principal de la carta
        fotos = []
        for p in ps:
            fotos += [u for u in p.get("galeria", []) if u not in fotos]
        cartas.append({"id": c["id"], "nombre": c["nombre"], "familia": c["familia"], "sub": c.get("sub"), "desc": c["desc"],
                       "fotos": fotos[:3],
                       "icono": next((p["icono"] for p in ps if p.get("icono")), None), "mods": len(c["mods"]),
                       "mb": round(mb, 1), "peso": "liviano" if mb < 10 else ("medio" if mb < 40 else "pesado"),
                       "choca": choca.get(c["id"], []), "no_va": sola.get(c["id"])})
    combos = []
    for c in cur["combos"]:
        if c.get("oculta"):   # la usan las pruebas o un mundo viejo: no se ofrece (L1-08: de 4 a 8)
            continue
        n, slugs, todo = A.resolver(cat, cur, combo=c["id"])
        es = A.entradas(cat, slugs, todo)
        combos.append({"id": c["id"], "nombre": c["nombre"], "desc": c["desc"], "cartas": c["cartas"], "receta": receta(c),
                       "recomendada": bool(c.get("recomendada")), "todo_bmc5": bool(c.get("todo_bmc5")),
                       "mods_total": len(es), "memoria_gb": memoria_gb(es)})
    pub = os.path.join(A.PUBLICADO, "lista.json")
    publicado = None
    if os.path.exists(pub):
        d = json.load(open(pub, encoding="utf-8"))
        publicado = {"nombre": d["nombre"], "combo": d.get("combo"), "publicado": d["publicado"], "mods": len(d["mods"])}
    otras = [{"version": v, "nombre": p["nombre"], "puerto": p["puerto_web"]} for v, p in PERFILES.items() if v != VERSION]
    return {"version": VERSION, "version_nombre": P["nombre"], "otras": otras, "instancia": P["instancia"],
            "base_nombre": cur.get("base_nombre", "Better MC 5 entero (sin estaciones)"), "familias": cur["familias"], "subfamilias": cur.get("subfamilias", {}), "cartas": cartas, "combos": combos,
            "publicado": publicado,
            "nucleo": len(cur["nucleo"])}


PROGRAMA = os.path.join(A.AQUI, "lanzador", "Minecraft.exe")   # lo que deja compilar.ps1: compilar = publicar (L1-36)


def exe():
    """El programa que sirve esta Casa: el compilado en la note; en la otra, la copia que se trajo (traer_programa)."""
    return PROGRAMA if R.publica() else os.path.join(M.RAIZ, "programa", "Minecraft.exe")


def version_de(b):
    """El numero que le puso compilar.ps1 (solo sube), leido de adentro del exe. 0 si es de antes del 2026-12-24."""
    v = re.search(rb"MCCASA-VERSION:(\d{12});", b)
    return int(v.group(1)) if v else 0


_programa = {}   # (ruta, fecha, tamano) -> lo que se contesta: se pide cada 5 s desde cada maquina


def programa():
    """/api/programa: la version publicada de Minecraft.exe. El programa se iguala a esta al abrirse, si no es mas vieja."""
    f = exe()
    if not os.path.exists(f):
        return {"sha1": None, "version": 0, "red_casa": ips_casa()}
    s = os.stat(f)
    clave = (f, s.st_mtime_ns, s.st_size)
    if clave not in _programa:
        b = open(f, "rb").read()
        _programa.clear()
        _programa[clave] = {"sha1": hashlib.sha1(b).hexdigest().upper(), "version": version_de(b), "bytes": len(b), "url": "/programa/Minecraft.exe"}
    return dict(_programa[clave], red_casa=ips_casa())


def traer_programa():
    """La Casa que no publica se guarda el ultimo programa de la que si: con la note apagada, las demas maquinas igual se
    ponen al dia. Nunca lo cambia por uno mas viejo."""
    import urllib.request
    while True:
        try:
            for v in (R.casa() or {}).get("vecinas", []):
                h = R._hosts.get(v["casa"])
                if not v.get("publica") or not h or not R.vista(v["casa"]):
                    continue
                code, p = R._pedir(h, "/api/programa", tope=5)
                if code != 200 or not p.get("sha1") or p["version"] <= programa()["version"]:
                    continue
                host, _, puerto = h.partition(":")
                with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(f"http://{host}:{puerto or R.PUERTO}/programa/Minecraft.exe", timeout=60) as r:
                    b = r.read()
                if hashlib.sha1(b).hexdigest().upper() == p["sha1"]:
                    os.makedirs(os.path.dirname(exe()), exist_ok=True)
                    with open(exe() + ".nuevo", "wb") as f:
                        f.write(b)
                    os.replace(exe() + ".nuevo", exe())
                    print(f"programa {p['version']} guardado para las demas maquinas", flush=True)
        except Exception as e:
            print(f"programa: {e}", flush=True)
        time.sleep(30)


def ips_casa():
    """Las IPv4 de la note en la red de casa (sin ZeroTier, loopback ni enlace local), las 192.168. primero. El programa
    las recuerda y las prueba cuando ZeroTier no anda: el nombre MSI sólo se resuelve por ZeroTier (docs/18 §5)."""
    import socket
    try:
        ips = {a[4][0] for a in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET)}
    except OSError:
        return []
    ips = [i for i in ips if not i.startswith(("127.", "169.254.", "10.147.20."))]
    return sorted(ips, key=lambda i: (not i.startswith("192.168."), i))[:3]


def _trabajo(pedido):
    def log(m):
        with _lock:
            _estado["log"].append(m)
    import operar as O   # E0: la pagina, el exe y la consola usan el mismo camino
    try:
        if pedido.get("nuevo"):
            r = O.crear(pedido["nombre"], pedido.get("combo"), pedido.get("cartas", []), pedido.get("icono"),
                        pedido.get("ram_gb", 8), log=log)
        else:
            r = O.publicar(pedido["mundo"], cartas=pedido.get("cartas"), reemplazar=bool(pedido.get("reemplazar")),
                           sumar=pedido.get("sumar", []), sacar=pedido.get("sacar", []), log=log, pc=pedido.get("pc", True))
    except Exception as e:   # cualquier rotura del armado es un no-publicado, nunca un publicado a medias
        log(f"ERROR: {e}")
        r = {"ok": False, "motivo": str(e)}
    with _lock:
        _estado["resultado"], _estado["ocupado"] = r, False


_de_sha = {}   # SHA-1 -> archivo de la biblioteca


def jar_publicado(h):
    """La ruta del mod con ese SHA-1, si esta en la lista de algun mundo; si no, una que no existe. El programa lo vuelve a comprobar."""
    if h not in _de_sha:
        for f in os.listdir(A.PUBLICADO):
            if re.fullmatch(r"mundo-[a-z0-9-]+\.json", f):
                with open(os.path.join(A.PUBLICADO, f), encoding="utf-8") as a:
                    _de_sha.update({e["sha1"].lower(): os.path.join(A.CACHE, os.path.basename(e["archivo"])) for e in json.load(a)["mods"]})
    return _de_sha.get(h, os.path.join(A.PUBLICADO, "no-esta"))


class H(SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=WEB, **k)

    def log_message(self, *a):
        pass

    def _json(self, obj, code=200):
        b = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(b)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(b)

    def translate_path(self, path):
        if path.startswith("/pack/"):
            rel = path[len("/pack/"):].split("?")[0]
            if re.fullmatch(r"sha1/[0-9a-f]{40}", rel):
                return jar_publicado(rel[5:])
            ruta = os.path.normpath(os.path.join(A.PUBLICADO, rel))
            return ruta if ruta.startswith(os.path.normpath(A.PUBLICADO)) else A.PUBLICADO
        return super().translate_path(path)

    def end_headers(self):
        if not self.path.startswith(("/api/", "/pack/", "/programa/", "/casa/")):   # las paginas: la ventana nunca muestra una vieja
            self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def _app(self, metodo):
        """/api/app/<mundo>/<que> (app.py). 403: lo pide alguien que no es dueno."""
        import app
        ruta, q = app.consulta(self.path)
        m = re.match(r"^/api/app/([a-z0-9-]+)/([a-z-]+)$", ruta)
        log = []
        try:
            if not m:
                raise M.Error("no existe")
            if metodo == "GET" and m.group(2) == "foto":
                with open(app.foto(M.uno(m.group(1)), q.get("id")), "rb") as f:
                    b = f.read()
                self.send_response(200)
                self.send_header("Content-Type", "image/png")
                self.send_header("Content-Length", str(len(b)))
                self.send_header("Cache-Control", "max-age=31536000")
                self.end_headers()
                return self.wfile.write(b)
            if metodo == "GET":
                return self._json(app.get(m.group(1), m.group(2), q))
            if "nombre" in q:   # un archivo en el cuerpo
                n = int(self.headers.get("Content-Length") or 0)
                if n > 300_000_000:
                    raise M.Error("ese archivo es demasiado grande")
                r = app.subir(m.group(1), m.group(2), q, self.rfile.read(n))
            else:
                r = app.post(m.group(1), m.group(2), self._cuerpo(), log.append)
            return self._json(dict(r if isinstance(r, dict) else {"motivo": r}, ok=True, log=log))
        except Exception as e:   # un error nuestro se dice; no deja la pagina esperando
            code = 403 if type(e).__name__ == "Negado" else 409 if isinstance(e, M.Error) else 500
            if code == 500:
                print(time.strftime("%Y-%m-%d %H:%M:%S ") + f"app {self.path}: {type(e).__name__}: {e}", flush=True)
            return self._json({"ok": False, "motivo": str(e)[:1].upper() + str(e)[1:] if code != 500 else f"Algo falló adentro: {e}", "log": log}, code)

    def _relevo_get(self):
        u = urllib.parse.urlsplit(self.path)
        q = {k: v[0] for k, v in urllib.parse.parse_qs(u.query).items()}
        if u.path == "/api/relevo":
            return self._json(R.mio(ips_casa()))
        m = re.match(r"^/api/relevo/([a-z0-9-]+)/(manifiesto|archivo)$", u.path)
        if not m:
            return self._json({"motivo": "no existe"}, 404)
        try:
            if m.group(2) == "manifiesto":
                return self._json(R.dar_manifiesto(m.group(1), q.get("para"), q.get("huella")))
            mundo = M.uno(m.group(1))
            if not R.activo(mundo) or not R._viaja(q.get("ruta", "")):
                raise M.Error("ese archivo no viaja")
            with open(R.local(mundo, q["ruta"]), "rb") as f:
                self.send_response(200)
                self.send_header("Content-Type", "application/octet-stream")
                self.send_header("Content-Length", str(os.fstat(f.fileno()).st_size))
                self.end_headers()
                shutil.copyfileobj(f, self.wfile, 1 << 20)
        except M.Error as e:
            return self._json({"motivo": str(e)}, 409)
        except OSError as e:
            return self._json({"motivo": f"no pude leerlo: {e}"}, 404)

    def _relevo_post(self):
        m = re.match(r"^/api/relevo/([a-z0-9-]+)/(ceder|copiar|pasar|soltar|resolver)$", self.path.split("?")[0])
        if not m:
            return self._json({"motivo": "no existe"}, 404)
        mid, que = m.groups()
        p, log = self._cuerpo(), []
        try:
            if que == "ceder":
                return self._json(R.ceder(mid, p.get("a"), int(p.get("pase", 0)), p.get("para"), int(p.get("turno", 0)), p.get("huella")))
            if que == "soltar":
                return self._json(R.soltar(mid, p.get("a"), int(p.get("pase", 0)), int(p.get("turno", 0)), p.get("huella")))
            if que == "resolver":
                R.resolver(mid, p.get("con"), log.append)
                return self._json({"ok": True, "motivo": log[-1] if log else "", "log": log})
            if que == "copiar":   # la otra apago el server: me llevo una copia, sin hacerla esperar
                threading.Thread(target=_copiar_callado, args=(mid,), daemon=True).start()
                return self._json({"ok": True}, 202)
            if "quien" in p:   # desde la app; entre las dos Casas no va
                import app
                app.exigir_duenio(p["quien"], "dónde está el mundo")
            r = R.pasar(mid, p.get("a"), log.append)
        except M.Error as e:
            r = {"ok": False, "motivo": str(e)}
        return self._json(dict(r, log=log), 200 if r.get("ok") else 409)

    def _cuerpo(self):
        try:
            return json.loads(self.rfile.read(min(int(self.headers.get("Content-Length") or 0), 1_000_000)) or b"{}")
        except ValueError:
            return {}

    def do_GET(self):
        if self.path.startswith("/api/relevo"):
            return self._relevo_get()
        m = re.match(r"^/pack/mundo-([a-z0-9-]+)\.json$", self.path.split("?")[0])
        if m and os.path.exists(M.lista_de(m.group(1))):
            return self._json(M.lista_servida(m.group(1)))
        if self.path.startswith("/api/codigo"):
            return self._json({"sha1": hashlib.sha1(codigo()).hexdigest()} if R.publica() else {"sha1": None})
        if self.path.startswith("/casa/codigo.zip"):
            b = codigo()
            self.send_response(200)
            self.send_header("Content-Type", "application/zip")
            self.send_header("Content-Length", str(len(b)))
            self.end_headers()
            return self.wfile.write(b)
        suelto = {"/casa/casa_pc.pyw": os.path.join(A.AQUI, "casa_pc.pyw"),
                  "/casa/instalar-casa-pc.ps1": os.path.join(os.path.dirname(A.AQUI), "paquete", "instalar-casa-pc.ps1"),
                  "/casa/conectar-drive-pc.ps1": os.path.join(os.path.dirname(A.AQUI), "paquete", "conectar-drive-pc.ps1")}.get(self.path.split("?")[0])
        if suelto and os.path.exists(suelto):   # lo que baja la PC para tener su Casa (paquete/instalar-casa-pc.ps1)
            b = open(suelto, "rb").read()
            self.send_response(200)
            self.send_header("Content-Type", "application/octet-stream")
            self.send_header("Content-Length", str(len(b)))
            self.end_headers()
            return self.wfile.write(b)
        m = re.match(r"^/bajar/([a-z]{5})$", self.path.split("?")[0])
        if m:   # el paquete para otra compu (app_maquinas.py)
            import app_maquinas
            f = app_maquinas.zip_de(m.group(1))
            if not f:
                return self._json({"error": "Esa dirección ya venció: hay que armar el paquete de nuevo, en Máquinas."}, 404)
            with open(f, "rb") as h:
                self.send_response(200)
                self.send_header("Content-Type", "application/zip")
                self.send_header("Content-Disposition", "attachment; filename=Minecraft-casa.zip")
                self.send_header("Content-Length", str(os.fstat(h.fileno()).st_size))
                self.end_headers()
                return shutil.copyfileobj(h, self.wfile, 1 << 20)
        if self.path.startswith("/api/catalogo"):
            if not R.publica():
                return self._json({"error": "Los mods se cambian con la notebook prendida: esta Casa sólo prende los mundos."}, 503)
            return self._json(catalogo())
        if self.path.startswith("/api/estado"):
            with _lock:
                return self._json(dict(_estado))
        m = re.match(r"^/api/mundos/([a-z0-9-]+)/reglas$", self.path.split("?")[0])
        if m:
            import reglas
            try:
                return self._json(dict(reglas.leer_donde_este(m.group(1)), ok=True))
            except M.Error as e:
                return self._json({"ok": False, "motivo": str(e)}, 404)
        if self.path.startswith("/api/app/"):
            return self._app("GET")
        if self.path.startswith("/api/mundos"):
            import app
            try:
                avisos = app.latido(app.consulta(self.path)[1])
                return self._json(dict(M.estado(), casa=R.yo(), casas=R.casas(ips_casa()), programa=programa()["version"], duenios=app.duenios(), avisos=avisos))
            except M.Error as e:
                return self._json({"error": str(e)}, 500)
        if self.path.startswith("/api/programa"):
            return self._json(programa())
        if self.path.startswith("/api/doctor/"):   # el Doctor v1: el mod que trabo el server de un mundo (doctor.py)
            import doctor
            try:
                return self._json(doctor.de_mundo(self.path.split("?")[0].split("/")[3]))
            except Exception as e:
                return self._json({"diagnostico": [], "resumen": f"el Doctor no pudo leer el mundo: {e}"}, 404)
        if self.path.split("?")[0] == "/programa/Minecraft.exe":
            if not os.path.exists(exe()):
                return self._json({"error": "no hay programa compilado"}, 404)
            b = open(exe(), "rb").read()
            self.send_response(200)
            self.send_header("Content-Type", "application/octet-stream")
            self.send_header("Content-Length", str(len(b)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            return self.wfile.write(b)
        if self.path.startswith("/mapa/"):   # el mundo en 3D (mapa.py)
            import mapa
            return mapa.servir(self)
        return super().do_GET()

    def _mundo_accion(self):
        """POST /api/server/<id>/prender|apagar y /api/mundos/<id>/volver: corren en el pedido (prender espera el
        puerto, hasta 5 min) y no chocan con un armado en curso de OTRO mundo."""
        m = re.match(r"^/api/(server|mundos)/([a-z0-9-]+)/(prender|apagar|volver|estilo|reglas)$", self.path.split("?")[0])
        if not m:
            return self._json({"error": "no existe"}, 404)
        _, mid, accion = m.groups()
        log, pedido = [], self._cuerpo()
        try:
            if accion not in ("prender", "apagar"):   # los mods, las reglas y los respaldos son del dueno (docs/28 §1.2)
                import app
                app.exigir_duenio(pedido.get("quien"), "este mundo")
            if accion == "volver":
                M.volver(mid, log.append)
                r = {"ok": True, "motivo": ""}
            elif accion == "reglas":
                import reglas
                r = {"ok": True, "motivo": reglas.pedido(mid, pedido, log.append)}
            elif accion == "estilo":
                with R.candado(mid):   # viaja con el mundo: se cambia donde esta el testigo
                    R.traer(mid, log.append) if R.activo(M.uno(mid)) else None
                    n = len(M.publicar_estilo(mid, log.append)["mods"])
                r = {"ok": True, "motivo": f"{n} shaders y texturas compartidos: a los demás les llegan al tocar JUGAR"}
            else:
                r = R.prender(mid, pedido.get("en"), log.append, bool(pedido.get("a_ciegas"))) if accion == "prender" else R.apagar(mid, log.append)
        except M.Error as e:
            r = {"ok": False, "motivo": str(e)}
            if type(e).__name__ == "Negado":
                return self._json(r, 403)
        return self._json(dict(r, log=log), 200 if r["ok"] else 409)

    def do_POST(self):
        if self.path.startswith("/api/app/"):
            return self._app("POST")
        if self.path.startswith("/api/relevo/"):
            return self._relevo_post()
        if self.path.startswith("/api/server/") or self.path.startswith("/api/mundos/"):
            return self._mundo_accion()
        if self.path.startswith("/api/doctor/"):   # el juego de una maquina revento: el programa manda su log (doctor.py)
            import doctor
            n = min(int(self.headers.get("Content-Length", 0)), 2_000_000)
            texto = self.rfile.read(n).decode("utf-8", "replace")
            try:
                return self._json(doctor.de_cliente(self.path.split("?")[0].split("/")[3], texto))
            except Exception as e:
                return self._json({"diagnostico": [], "resumen": f"el Doctor no pudo leer el mundo: {e}"}, 404)
        if not self.path.startswith("/api/armar"):
            return self._json({"error": "no existe"}, 404)
        if not R.publica():
            return self._json({"error": "los mods se cambian con la notebook prendida"}, 409)
        n = int(self.headers.get("Content-Length", 0))
        pedido = json.loads(self.rfile.read(n) or b"{}")
        import app
        if not app.es_duenio(pedido.get("quien")):
            return self._json({"error": "Los mods los elige " + " o ".join(d.capitalize() for d in app.duenios()) + "."}, 403)
        if not (pedido.get("mundo") or pedido.get("nuevo")):
            # el canal unico de antes (lista.json, la instancia Tienda de Prism) ya no existe: todo armado es de un mundo
            return self._json({"error": "elegí un mundo (o uno nuevo): la tienda arma los mods de un mundo"}, 400)
        with _lock:
            if _estado["ocupado"]:
                return self._json({"error": "ya hay un armado en curso"}, 409)
            _estado.update(ocupado=True, log=[], resultado=None)
        threading.Thread(target=_trabajo, args=(pedido,), daemon=True).start()
        return self._json({"ok": True}, 202)


def codigo():
    """El codigo de la Casa en un zip que da siempre los mismos bytes: la Casa de la PC se iguala a este al arrancar."""
    import io, zipfile
    repo, b = os.path.dirname(A.AQUI), io.BytesIO()
    quiero = [os.path.join("tienda", f) for f in os.listdir(A.AQUI) if f.endswith(".py") and not f.startswith(("probar_", "banco_"))]
    quiero += [os.path.join("herramientas", f) for f in ("escribir-en-consola.ps1", "ctrl-c.ps1")]
    quiero += [os.path.join("tienda", "web", f) for f in os.listdir(WEB) if f.endswith((".html", ".js", ".css", ".json"))] + [os.path.join("tienda", "casa_pc.pyw")]
    quiero += [os.path.join("tienda", "datos", "aspectos.json")]
    with zipfile.ZipFile(b, "w", zipfile.ZIP_DEFLATED) as z:
        for rel in sorted(quiero):
            i = zipfile.ZipInfo(rel.replace(os.sep, "/"), (2026, 1, 1, 0, 0, 0))
            i.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(i, open(os.path.join(repo, rel), "rb").read())
    return b.getvalue()


def _copiar_callado(mid):
    try:
        R.conocer(mid, lambda t: print(f"relevo {mid}: {t}", flush=True))
        R.traer(mid, lambda t: print(f"relevo {mid}: {t}", flush=True), tomar=False)
    except Exception as e:   # es una copia de mas: si no sale, el proximo pase la hace
        print(f"relevo {mid}: sin copia: {e}", flush=True)


def _estilos():
    """Los shaders y texturas son los mismos en todas las compus: apenas cambia la carpeta de estilos (mundos.ESTILOS), va a la lista
    de cada mundo vivo y a cada compu le llega sola. En un mundo con testigo, donde esta el testigo; si anda en la otra, espera."""
    espera = {}
    while True:
        for m in (M.leer() if os.path.exists(M.REGISTRO) else []):
            try:
                if time.time() < espera.get(m["id"], 0) or not M.estilo_atrasado(m):
                    continue
                with R.candado(m["id"], 60):
                    R.traer(m["id"]) if R.activo(m) else None
                    M.publicar_estilo(m["id"], lambda t: print(time.strftime("%Y-%m-%d %H:%M:%S ") + t, flush=True))
                R.despertar.set()
            except Exception as e:
                espera[m["id"]] = time.time() + 600
                print(time.strftime("%Y-%m-%d %H:%M:%S ") + f"estilos de {m['id']}: {e}", flush=True)
        time.sleep(30)


def _cuidador():
    """E2: cada minuto, respaldo diario de los mundos vivos prendidos y apagado de los que llevan 20 min vacios."""
    import time, operar as O
    print(time.strftime("%Y-%m-%d %H:%M:%S ") + f"cuidador: apaga cada server a los {O.APAGAR_VACIO_MIN:g} min sin nadie"
          + ("; respaldo diario prendido" if O.RESPALDO_DIARIO else ""), flush=True)
    while True:
        time.sleep(60)
        try:
            O.cuidar(lambda t: print(time.strftime("%Y-%m-%d %H:%M:%S ") + t, flush=True), ocupado=lambda: _estado["ocupado"])
        except Exception as e:
            print(f"cuidador: {e}", flush=True)


if __name__ == "__main__":
    puerto = int(sys.argv[1]) if len(sys.argv) > 1 else PUERTO
    # el apagado solo queda APAGADO (Fran, 2026-12-05: «saca ese timeout, sino no se puede dejar el server abierto lo que
    # quiera»); el exe avisa al abrir que servers estan prendidos. Se prende a mano con --cuidador.
    if VERSION == "1.21.1" and "--cuidador" in sys.argv:
        threading.Thread(target=_cuidador, daemon=True).start()
    R.ocupado, R.es_casa = (lambda: _estado["ocupado"]), True
    if R.publica() and VERSION == "1.21.1":
        threading.Thread(target=_estilos, daemon=True).start()
    if R.casa():
        threading.Thread(target=R.vigilar, daemon=True).start()
        if not R.publica():
            threading.Thread(target=traer_programa, daemon=True).start()
        threading.Thread(target=R.cuidar_nube, args=(lambda t: print(time.strftime("%Y-%m-%d %H:%M:%S ") + t, flush=True),), daemon=True).start()
        import siempre   # los mundos que quedan prendidos por tiempo indefinido ("siempre" en casa.json)
        threading.Thread(target=siempre.cuidar, args=(lambda t: print(time.strftime("%Y-%m-%d %H:%M:%S ") + t, flush=True),), daemon=True).start()
    print(f"Tienda de mods {P['nombre']} en http://localhost:{puerto}  (desde otra maquina: http://10.147.20.2:{puerto})")
    # CASA_HOST=127.0.0.1 en las pruebas: un programa nuevo que atiende a toda la red hace saltar el cuadro del firewall de
    # Windows y queda esperando a Fran (2026-12-24)
    ThreadingHTTPServer((os.environ.get("CASA_HOST", "0.0.0.0"), puerto), H).serve_forever()
