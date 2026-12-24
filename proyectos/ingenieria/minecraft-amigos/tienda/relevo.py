"""El testigo: un mundo que se prende en la note o en la PC, en una sola a la vez (docs/25-un-mundo-dos-casas.md; L1-55,
L1-56, L1-57). Cada maquina corre su Casa (tienda.py) y las dos hablan por HTTP.

  <raiz>\\casa.json             quien es esta Casa: casa, nombre, publica (la que arma los mods), ram_max_gb, vecinas
  <raiz>\\relevo\\<id>.json      el testigo visto desde aca: pase, para, turno, fecha
  <raiz>\\relevo\\<id>-entrante  lo que se esta bajando (por SHA-1: si se corta, sigue donde quedo)
  <raiz>\\relevo\\<id>-anterior  lo que reemplazo el ultimo pase (los dos ultimos; nada se pisa sin copia)

La regla: solo la maquina a la que apunta 'para' prende el server. 'pase' sube en cada cesion y lo crea SOLO quien tiene
el testigo; un pase igual o menor al conocido se rechaza. Asi, corte donde se corte, el testigo queda en una maquina o en
ninguna (y pidiendolo de nuevo se completa), nunca en dos. Sin casa.json, o en un mundo sin "relevo": true, nada cambia.

  python relevo.py ver                    los testigos y las vecinas
  python relevo.py activar <mundo>        una sola vez, en la Casa que tiene el mundo bueno: crea su testigo
"""
import contextlib, hashlib, json, os, re, shutil, sys, threading, time, urllib.error, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor

import mundos as M

DIR = os.path.join(M.RAIZ, "relevo")
CASA_JSON = os.path.join(M.RAIZ, "casa.json")
PUERTO = 8765   # el de toda Casa; un host de prueba lleva el suyo (127.0.0.1:8782)
# lo que no viaja: registros, candados y la memoria del java (es de cada maquina)
CARPETAS_FUERA = {"logs", "crash-reports", ".mixin.out", "debug"}
ARCHIVOS_FUERA = {"session.lock", "user_jvm_args.txt", "server-prendido-por-la-casa.log"}
ANTERIORES = 2
ocupado = lambda: False   # la Casa pone aca 'hay un armado en curso' (tienda.py): publicando no se cede


# ============================== quien soy y quienes son las otras ==============================

def casa():
    """casa.json, o None: una sola Casa, como siempre. Un casa.json roto levanta: no se sigue como si no hubiera otra."""
    if not os.path.exists(CASA_JSON):
        return None
    try:
        c = json.load(open(CASA_JSON, encoding="utf-8-sig"))
        c["casa"], c["nombre"]
        return c
    except (ValueError, KeyError, OSError) as e:
        raise M.Error(f"no entiendo {CASA_JSON} ({e}): no prendo nada hasta que se arregle")


def yo():
    c = casa()
    return c["casa"] if c else None


def publica():
    """Los mods se arman en una sola Casa (la note)."""
    c = casa()
    return c is None or bool(c.get("publica"))


def nombre_de(cual):
    c = casa() or {}
    if cual == c.get("casa"):
        return c["nombre"]
    return next((v["nombre"] for v in c.get("vecinas", []) if v["casa"] == cual), cual or "nadie")


def activo(m):
    return casa() is not None and bool(m.get("relevo"))


def ram_gb(m):
    return min(m["ram_gb"], (casa() or {}).get("ram_max_gb", m["ram_gb"]))


# ============================== el testigo ==============================

_candados, _llave = {}, threading.Lock()


@contextlib.contextmanager
def candado(mid, tope=-1):
    with _llave:
        c = _candados.setdefault(mid, threading.RLock())
    if not c.acquire(timeout=tope):
        raise M.Error("ese mundo está en medio de otra operación: probá de nuevo en un rato")
    try:
        yield
    finally:
        c.release()


def _ruta(mid):
    return os.path.join(DIR, f"{mid}.json")


def leer(mid):
    """El testigo visto desde aca. Falta o esta roto con el mundo ya activado: levanta (se falla cerrado, no se adivina)."""
    if not os.path.exists(_ruta(mid)):
        if any(m["id"] == mid and m.get("relevo") for m in (M.leer() if os.path.exists(M.REGISTRO) else [])):
            raise M.Error(f"falta el testigo de {mid} ({_ruta(mid)}): no lo prendo sin saber quién lo tiene")
        return {"pase": 0, "para": None, "turno": 0, "fecha": None}
    try:
        e = json.load(open(_ruta(mid), encoding="utf-8"))
        return {"pase": int(e["pase"]), "para": e["para"], "turno": int(e["turno"]), "fecha": e.get("fecha")}
    except (ValueError, KeyError, TypeError, OSError) as x:
        raise M.Error(f"el testigo de {mid} está roto ({_ruta(mid)}: {x}): no lo prendo sin saber quién lo tiene")


def escribir(mid, pase, para, turno):
    os.makedirs(DIR, exist_ok=True)
    tmp = _ruta(mid) + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump({"pase": pase, "para": para, "turno": turno, "fecha": time.strftime("%Y-%m-%d %H:%M:%S")}, f)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, _ruta(mid))


def tiene(mid):
    m = M.uno(mid)
    return not activo(m) or leer(mid)["para"] == yo()


def exigir(mid):
    """Para todo lo que toca el mundo sin traerlo antes: si el testigo no esta aca, no se toca."""
    if not tiene(mid):
        raise M.Error(f"{M.uno(mid)['nombre']} lo tiene {nombre_de(leer(mid)['para'])}: acá no se toca")


def nuevo_turno(mid):
    if activo(M.uno(mid)):
        e = leer(mid)
        escribir(mid, e["pase"], e["para"], e["turno"] + 1)


def en_uso(m):
    """El server corre o esta arrancando: el puerto, el proceso que prendio esta Casa o el candado que toma Minecraft."""
    p = M._procesos.get(m["id"])
    if M.escucha(m["puerto"]) or (p and p.poll() is None):
        return True
    lock = os.path.join(M.carpeta(m), m["nivel"], "session.lock")
    if not os.path.exists(lock):
        return False
    import msvcrt
    try:
        with open(lock, "r+b") as f:
            msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
            f.seek(0)
            msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1)
        return False
    except OSError:
        return True


# ============================== que viaja ==============================

def _viaja(rel):
    partes = rel.split("/")
    return not (set(partes[:-1]) & CARPETAS_FUERA) and partes[-1] not in ARCHIVOS_FUERA and not partes[-1].endswith((".part", ".tmp"))


def local(m, ruta):
    """'server/...' o 'pack/...' a su lugar en el disco de esta maquina; nada que se salga de esas dos carpetas."""
    base, _, rel = ruta.partition("/")
    if base not in ("server", "pack") or not rel or re.search(r'(^|/)\.\.(/|$)|[:\\]|^/', rel):
        raise M.Error(f"ruta inválida: {ruta}")
    return os.path.join(M.carpeta(m) if base == "server" else M.PUBLICADO, *rel.split("/"))


def _archivos(m):
    d = M.carpeta(m)
    for raiz, carpetas, archivos in os.walk(d):
        carpetas[:] = [c for c in carpetas if c not in CARPETAS_FUERA]
        for a in archivos:
            rel = os.path.relpath(os.path.join(raiz, a), d).replace(os.sep, "/")
            if _viaja(rel):
                yield "server/" + rel
    for lista in (M.lista_de(m["id"]), M.estilo_de(m["id"])):
        if not os.path.exists(lista):
            continue
        yield "pack/" + os.path.basename(lista)
        for e in json.load(open(lista, encoding="utf-8"))["mods"]:   # lo que sirve la Casa (no esta en Modrinth)
            if not e["url"].startswith("http"):
                yield "pack/" + urllib.parse.unquote(e["url"])


def _sha1(ruta):
    h = hashlib.sha1()
    with open(ruta, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def manifiesto(m):
    """[{ruta, bytes, sha1}] de todo lo que viaja, y su huella. Los SHA-1 se recuerdan por tamano y fecha."""
    memoria = os.path.join(DIR, f"{m['id']}-sha1.json")
    try:
        viejos = json.load(open(memoria, encoding="utf-8"))
    except (OSError, ValueError):
        viejos = {}
    nuevos, out = {}, []
    for ruta in sorted(set(_archivos(m))):
        f = local(m, ruta)
        if not os.path.isfile(f):
            continue
        s = os.stat(f)
        v = viejos.get(ruta)
        sha = v[2] if v and v[:2] == [s.st_size, s.st_mtime_ns] else _sha1(f)
        nuevos[ruta] = [s.st_size, s.st_mtime_ns, sha]
        out.append({"ruta": ruta, "bytes": s.st_size, "sha1": sha})
    os.makedirs(DIR, exist_ok=True)
    json.dump(nuevos, open(memoria, "w", encoding="utf-8"))
    return out, huella(out)


def huella(archivos):
    return hashlib.sha1("\n".join(f"{a['ruta']}\t{a['sha1']}" for a in sorted(archivos, key=lambda a: a["ruta"])).encode("utf-8")).hexdigest()


# ============================== hablar con las vecinas ==============================

_visto, _hosts = {}, {}   # casa -> (cuando, lo que dijo) ; casa -> el host que contesto


def _pedir(host, ruta, cuerpo=None, tope=10):
    host, _, puerto = host.partition(":")
    q = urllib.request.Request(f"http://{host}:{puerto or PUERTO}{ruta}", method="POST" if cuerpo is not None else "GET",
                               data=json.dumps(cuerpo).encode() if cuerpo is not None else None,
                               headers={"Content-Type": "application/json"})
    abrir = urllib.request.build_opener(urllib.request.ProxyHandler({})).open
    try:
        with abrir(q, timeout=tope) as r:
            return r.status, json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read() or b"{}")
        except ValueError:
            return e.code, {}


def _aprendidos():
    try:
        return json.load(open(os.path.join(DIR, "vecinas.json"), encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def hosts_de(cual):
    """Los de casa.json (ZeroTier) y las IP de la red de casa que esa Casa publico la ultima vez."""
    v = next((v for v in (casa() or {}).get("vecinas", []) if v["casa"] == cual), None)
    hs = list(v["hosts"]) if v else []
    return hs + [h for h in _aprendidos().get(cual, []) if h not in hs]


def mirar(cual, tope=2.0):
    """Pregunta AHORA a una vecina quien es y que tiene. None si no contesta. Prueba todos sus hosts a la vez."""
    hs = hosts_de(cual)
    if not hs:
        return None

    def uno(h):
        try:
            code, r = _pedir(h, "/api/relevo", tope=tope)
            return (h, r) if code == 200 and r.get("casa") == cual else None
        except (OSError, ValueError):
            return None
    with ThreadPoolExecutor(len(hs)) as ex:
        ok = [r for r in ex.map(uno, hs) if r]
    if not ok:
        _visto[cual] = (time.time(), None)
        return None
    h, r = ok[0]
    _hosts[cual], _visto[cual] = h, (time.time(), r)
    red = r.get("red_casa") or []
    a = _aprendidos()
    if red and a.get(cual) != red:
        os.makedirs(DIR, exist_ok=True)
        json.dump(dict(a, **{cual: red}), open(os.path.join(DIR, "vecinas.json"), "w", encoding="utf-8"))
    return r


def vista(cual, edad=20):
    """Lo ultimo que dijo una vecina (lo refresca el hilo de la Casa); None si no contesto o es viejo."""
    cuando, r = _visto.get(cual, (0, None))
    return r if time.time() - cuando < edad else None


def vigilar(cada=5):
    """El hilo de la Casa que mantiene la vista de las vecinas: /api/mundos no espera a una maquina apagada."""
    while True:
        try:
            for v in (casa() or {}).get("vecinas", []):
                mirar(v["casa"])
        except Exception as e:
            print(f"relevo: {e}", flush=True)
        time.sleep(cada)


def mio(red_casa=()):
    """GET /api/relevo: lo que esta Casa le cuenta a las otras."""
    c = casa()
    if not c:
        return {"casa": None, "mundos": {}}
    ms = {}
    for m in (M.leer() if os.path.exists(M.REGISTRO) else []):
        if not m.get("relevo"):
            continue
        try:
            e = leer(m["id"])
        except M.Error as x:
            e = {"pase": -1, "para": None, "turno": -1, "roto": str(x)}
        prendido = M.escucha(m["puerto"])
        ms[m["id"]] = dict(e, nombre=m["nombre"], puerto=m["puerto"], prendido=prendido, en_uso=prendido or en_uso(m), jugadores=M.jugadores(m) if prendido else [])
    return {"casa": c["casa"], "nombre": c["nombre"], "publica": bool(c.get("publica")), "red_casa": list(red_casa),
            "libre_gb": round(M.libre_gb(), 1), "mundos": ms}


# ============================== el pase ==============================

def dar_manifiesto(mid, para):
    """GET /api/relevo/<id>/manifiesto?para=<casa>: solo quien tiene el testigo (o se lo cedio a quien pregunta), con el
    server apagado."""
    m = M.uno(mid)
    e = leer(mid)
    if e["para"] not in (yo(), para):
        raise M.Error(f"{m['nombre']} lo tiene {nombre_de(e['para'])}")
    if en_uso(m):
        raise M.Error(f"{m['nombre']} está prendido en {nombre_de(yo())}")
    with candado(mid, 5):
        archivos, h = manifiesto(m)
    return {"pase": e["pase"], "para": e["para"], "turno": e["turno"], "huella": h, "mundo": m, "archivos": archivos}


def ceder(mid, a, pase, para, turno, huella_vista):
    """POST /api/relevo/<id>/ceder: el unico lugar donde nace un pase nuevo. Pedirlo dos veces da la misma respuesta."""
    if a not in [v["casa"] for v in (casa() or {}).get("vecinas", [])]:
        raise M.Error(f"no conozco una Casa '{a}'")
    with candado(mid, 5):
        m, e = M.uno(mid), leer(mid)
        if pase > e["pase"] and para == yo():
            # me lo habia cedido y nunca lo tome (se corto en el medio): lo devuelvo; lo ultimo lo tiene ella
            if en_uso(m):
                raise M.Error(f"{m['nombre']} está prendido en {nombre_de(yo())}")
            escribir(mid, pase + 1, a, turno)
            return {"pase": pase + 1, "turno": turno}
        if e["para"] == a:
            return {"pase": e["pase"], "turno": e["turno"]}   # ya se lo cedi: la respuesta se habia perdido
        if e["para"] != yo():
            raise M.Error(f"{m['nombre']} lo tiene {nombre_de(e['para'])}")
        if en_uso(m):
            raise M.Error(f"{m['nombre']} está prendido en {nombre_de(yo())}")
        if ocupado():
            raise M.Error(f"{nombre_de(yo())} está armando mods: esperá que termine")
        if turno != e["turno"] or manifiesto(m)[1] != huella_vista:
            raise M.Error(f"{m['nombre']} cambió mientras se copiaba: probá de nuevo")
        escribir(mid, e["pase"] + 1, a, e["turno"])
        return {"pase": e["pase"] + 1, "turno": e["turno"]}


def _bajar(host, mid, faltan, log):
    """Lo que falta, a <id>-entrante por SHA-1. Levanta si algo no llega igual: el mundo de aca no se toco."""
    d = os.path.join(DIR, f"{mid}-entrante")
    os.makedirs(d, exist_ok=True)
    h, _, puerto = host.partition(":")

    def uno(a):
        dst = os.path.join(d, a["sha1"])
        if os.path.exists(dst) and os.path.getsize(dst) == a["bytes"] and _sha1(dst) == a["sha1"]:
            return
        part = f"{dst}.{threading.get_ident()}.part"
        url = f"http://{h}:{puerto or PUERTO}/api/relevo/{mid}/archivo?ruta={urllib.parse.quote(a['ruta'])}"
        for intento in range(3):
            try:
                with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(url, timeout=60) as r, open(part, "wb") as f:
                    shutil.copyfileobj(r, f, 1 << 20)
                if _sha1(part) == a["sha1"]:
                    os.replace(part, dst)
                    return
                error = "llegó distinto"
            except OSError as e:
                error = str(e)
            time.sleep(1 + intento)
        raise M.Error(f"no pude traer {a['ruta']}: {error}. El mundo de acá no se tocó")
    distintos = list({a["sha1"]: a for a in faltan}.values())
    mb = sum(a["bytes"] for a in distintos) / 1e6
    log(f"traigo {len(distintos)} archivos ({mb:.0f} MB)")
    t0 = time.time()
    with ThreadPoolExecutor(6) as ex:
        list(ex.map(uno, distintos))
    log(f"bajado en {time.time() - t0:.0f} s")
    return d


def _aplicar(m, man, faltan, tengo, entrante, log):
    """Pone lo bajado en su lugar. Lo que se reemplaza o sobra va a <id>-anterior\\<fecha>, no se borra."""
    aparte = os.path.join(DIR, f"{m['id']}-anterior", time.strftime("%Y%m%d-%H%M%S"))

    def apartar(ruta):
        f = local(m, ruta)
        if os.path.exists(f):
            d = os.path.join(aparte, *ruta.split("/"))
            os.makedirs(os.path.dirname(d), exist_ok=True)
            shutil.move(f, d)
    quiero = {a["ruta"] for a in man["archivos"]}
    # sobra: solo adentro del mundo, los mods y la configuracion; librerias y demas no se tocan
    sobran = [r for r in tengo if r not in quiero and r.startswith((f"server/{m['nivel']}/", "server/mods/", "server/config/"))]
    for r in sobran:
        apartar(r)
    usos = {}
    for a in faltan:
        usos[a["sha1"]] = usos.get(a["sha1"], 0) + 1
    for a in faltan:
        apartar(a["ruta"])
        f = local(m, a["ruta"])
        os.makedirs(os.path.dirname(f), exist_ok=True)
        usos[a["sha1"]] -= 1
        (shutil.copy2 if usos[a["sha1"]] else shutil.move)(os.path.join(entrante, a["sha1"]), f)
    shutil.rmtree(entrante, ignore_errors=True)
    previos = os.path.join(DIR, f"{m['id']}-anterior")
    for viejo in (sorted(os.listdir(previos))[:-ANTERIORES] if os.path.isdir(previos) else []):
        shutil.rmtree(os.path.join(previos, viejo), ignore_errors=True)
    log(f"{m['nombre']}: {len(faltan)} archivos puestos, {len(sobran)} apartados")


def _copiar(host, mid, log):
    """La carpeta de aca igual a la de la que lo tiene, por SHA-1. Devuelve el manifiesto que quedo puesto."""
    code, man = _pedir(host, f"/api/relevo/{mid}/manifiesto?para={yo()}", tope=600)
    if code != 200:
        raise M.Error(man.get("motivo") or f"la otra Casa contestó {code}")
    m = dict(man["mundo"])
    ms = M.leer() if os.path.exists(M.REGISTRO) else []
    propia = next((x for x in ms if x["id"] == mid), None)
    m["carpeta"] = propia["carpeta"] if propia else f"server-{mid}"   # la ruta en el disco es de cada maquina
    if en_uso(m):
        raise M.Error(f"{m['nombre']} está prendido acá")
    os.makedirs(M.carpeta(m), exist_ok=True)
    tengo = {a["ruta"]: a["sha1"] for a in manifiesto(m)[0]}
    faltan = [a for a in man["archivos"] if tengo.get(a["ruta"]) != a["sha1"]]
    libre = shutil.disk_usage(M.RAIZ).free / 2**30
    if libre < 2 * sum(a["bytes"] for a in faltan) / 2**30 + 2:
        raise M.Error(f"no hay lugar en el disco de {nombre_de(yo())}: quedan {libre:.0f} GB")
    _aplicar(m, man, faltan, tengo, _bajar(host, mid, faltan, log) if faltan else os.path.join(DIR, f"{mid}-entrante"), log)
    if manifiesto(m)[1] != man["huella"]:
        raise M.Error(f"la copia de {m['nombre']} no quedó igual a la de {nombre_de(man['para'])}: no la uso")
    if not os.path.exists(_ruta(mid)):   # antes que el registro: un mundo registrado sin testigo queda trabado
        escribir(mid, man["pase"], man["para"], man["turno"])
    M.escribir([m if x["id"] == mid else x for x in ms] if propia else ms + [m])
    return man


def _duena(mid, e):
    """La vecina con la que hay que hablar para traer el mundo, y lo que dice de el. Levanta si no contesta."""
    vs = [v["casa"] for v in casa().get("vecinas", [])]
    for v in ([e["para"]] if e["para"] in vs else []) + [v for v in vs if v != e["para"]]:
        r = mirar(v)
        if r and mid in r["mundos"]:
            return v, r["mundos"][mid]
        if r and e["para"] == v:   # contesta, pero no lo conoce: disco nuevo o registro borrado. No se adivina
            raise M.Error(f"el mundo se le pasó a {nombre_de(v)} y esa máquina ya no lo conoce: hay que revisarlo a mano (docs/25)")
    quien = nombre_de(e["para"]) if e["para"] else " o ".join(nombre_de(v) for v in vs)
    cuando = f" (lo último que sé es del {e['fecha'][:16]})" if e["fecha"] else ""
    raise M.Error(f"el mundo lo tiene {quien} y no contesta{cuando}. Prendela y probá de nuevo: si lo abriera acá, "
                  "quedarían dos mundos distintos")


def traer(mid, log=print, tomar=True):
    """Deja el mundo aca igual al de la que lo tiene y, con tomar, se queda con el testigo. Sin tomar es una copia: sirve
    para que el proximo pase tarde segundos."""
    with candado(mid):
        e = leer(mid)
        if e["para"] == yo():
            return
        v, s = _duena(mid, e)
        if s.get("roto"):
            raise M.Error(s["roto"])
        if s["prendido"]:
            raise M.Error(f"ya está prendido en {nombre_de(v)}")
        pedido = {"a": yo(), "pase": e["pase"], "para": e["para"], "turno": e["turno"], "huella": None}
        if s["pase"] < e["pase"] and e["para"] == v:
            if not tomar:
                return   # lo ultimo esta aca: no hay nada que copiar
            log(f"{nombre_de(v)} nunca lo llegó a tomar: vuelve acá")
        else:
            log(f"trayendo el mundo de {nombre_de(v)}")
            man = _copiar(_hosts[v], mid, log)
            if not tomar:
                escribir(mid, max(man["pase"], e["pase"]), man["para"], man["turno"])
                log("copia al día (el testigo sigue allá)")
                return
            pedido.update(turno=man["turno"], huella=man["huella"])
        code, r = _pedir(_hosts[v], f"/api/relevo/{mid}/ceder", pedido, tope=600)
        if code != 200:
            raise M.Error(r.get("motivo") or f"la otra Casa contestó {code}")
        if r["pase"] <= e["pase"]:
            raise M.Error(f"{nombre_de(v)} mandó un pase viejo ({r['pase']}, acá ya había {e['pase']}): no lo tomo")
        escribir(mid, r["pase"], yo(), r["turno"])
        log(f"el testigo es de {nombre_de(yo())} (pase {r['pase']}, turno {r['turno']})")


def conocer(mid, log=print):
    """Un mundo que esta Casa todavia no tiene en su registro: se copia de la vecina que lo tenga."""
    if casa() and not any(m["id"] == mid for m in (M.leer() if os.path.exists(M.REGISTRO) else [])):
        traer(mid, log, tomar=False)


def preparar_local(m):
    """La Casa que no publica: los mods ya vinieron con el mundo; solo la memoria del java es de esta maquina."""
    with open(os.path.join(M.carpeta(m), "user_jvm_args.txt"), "w") as f:
        f.write(f"-Xms2G\n-Xmx{ram_gb(m)}G\n")


# ============================== prender, apagar y pasar, este donde este ==============================

def _vecina_prendida(mid, fresco=True):
    for v in (casa() or {}).get("vecinas", []):
        r = mirar(v["casa"]) if fresco else vista(v["casa"])
        if r and r["mundos"].get(mid, {}).get("prendido"):
            return v["casa"], r["mundos"][mid]
    return None, None


def prender(mid, en="auto", log=print):
    """Lo que pide el programa. en: 'auto' (la primera de la lista que conteste y tenga lugar) o el id de una Casa."""
    c = casa()
    propio = next((m for m in (M.leer() if os.path.exists(M.REGISTRO) else []) if m["id"] == mid), None)
    if not c or (propio and not activo(propio)):
        return M.prender(mid, log)
    v, _ = _vecina_prendida(mid)
    if v:
        return {"ok": True, "motivo": f"ya estaba prendido en {nombre_de(v)}", "en": v}
    if propio and M.escucha(propio["puerto"]):
        return {"ok": True, "motivo": "ya estaba prendido", "en": yo()}
    casas = [(c["casa"], c.get("orden", 0))] + [(x["casa"], x.get("orden", 1)) for x in c.get("vecinas", [])]
    orden = [x for x, _ in sorted(casas, key=lambda x: x[1])] if en in (None, "", "auto") else [en]
    motivos = []
    for destino in orden:
        if destino == yo():
            try:
                conocer(mid, log)
                r = M.prender(mid, log)
            except M.Error as e:
                r = {"ok": False, "motivo": str(e)}
        elif vista(destino) is None and mirar(destino) is None:
            r = {"ok": False, "motivo": f"{nombre_de(destino)} no contesta"}
        else:
            log(f"lo prende {nombre_de(destino)}")
            code, r = _pedir(_hosts[destino], f"/api/server/{mid}/prender", {"en": destino}, tope=900)
            for l in r.get("log", []):
                log(f"{nombre_de(destino)}: {l}")
        if r.get("ok"):
            return {"ok": True, "motivo": r.get("motivo", ""), "en": destino}
        motivos.append(r.get("motivo") or "sin motivo")
    # en automatico, que la segunda opcion este apagada no agrega nada a por que no pudo la primera
    utiles = [x for x in dict.fromkeys(motivos) if not x.endswith(" no contesta")] or motivos[:1]
    return {"ok": False, "motivo": ". ".join(utiles)}


def apagar(mid, log=print):
    propio = next((m for m in (M.leer() if os.path.exists(M.REGISTRO) else []) if m["id"] == mid), None)
    if not (propio and M.escucha(propio["puerto"])):
        v, _ = _vecina_prendida(mid)
        if v:
            log(f"lo apaga {nombre_de(v)}")
            _, r = _pedir(_hosts[v], f"/api/server/{mid}/apagar", {}, tope=330)
            return {"ok": bool(r.get("ok")), "motivo": r.get("motivo", "")}
    r = M.apagar(mid, log)
    if r["ok"] and propio and activo(propio):
        threading.Thread(target=_avisar_copia, args=(mid,), daemon=True).start()
    return r


def _avisar_copia(mid):
    """Al apagar: las vecinas prendidas se llevan una copia (el testigo se queda). El proximo pase tarda segundos, y de
    paso hay un respaldo en otra maquina."""
    for v in (casa() or {}).get("vecinas", []):
        try:
            if mirar(v["casa"]):
                _pedir(_hosts[v["casa"]], f"/api/relevo/{mid}/copiar", {}, tope=10)
        except OSError as e:
            print(f"relevo: {v['nombre']} no tomó la copia de {mid}: {e}", flush=True)


def pasar(mid, a, log=print):
    """El testigo a otra Casa sin prender nada: antes de apagar esta maquina, para que la otra quede habilitada."""
    if a == yo():
        conocer(mid, log)
        traer(mid, log)
        return {"ok": True, "motivo": f"{M.uno(mid)['nombre']} quedó en {nombre_de(a)}"}
    if a not in [v["casa"] for v in (casa() or {}).get("vecinas", [])]:
        raise M.Error(f"no conozco una Casa '{a}'")
    if mirar(a) is None:
        raise M.Error(f"{nombre_de(a)} no contesta")
    _, r = _pedir(_hosts[a], f"/api/relevo/{mid}/pasar", {"a": a}, tope=900)
    for l in r.get("log", []):
        log(f"{nombre_de(a)}: {l}")
    return {"ok": bool(r.get("ok")), "motivo": r.get("motivo", "")}


def completar(out):
    """/api/mundos con lo que pasa en las otras Casas: donde esta prendido cada mundo y quien tiene el testigo."""
    c = casa()
    for m in out:
        m["en"], m["testigo"] = (yo() if m["prendido"] else None), None
        if not c or not m.get("relevo"):
            continue
        try:
            e = leer(m["id"])
            m["testigo"] = {"casa": e["para"], "nombre": nombre_de(e["para"]), "fecha": e["fecha"]}
        except M.Error as x:
            m["testigo"] = {"casa": None, "nombre": "nadie", "fecha": None, "roto": str(x)}
        if not m["prendido"]:
            v, s = _vecina_prendida(m["id"], fresco=False)
            if v:
                m.update(prendido=True, jugadores=s["jugadores"], en=v)
    return out


def casas(red_casa=()):
    """Para el programa: cada Casa, su nombre, por donde se la busca y si contesta."""
    c = casa()
    if not c:
        return []
    out = [{"casa": c["casa"], "nombre": c["nombre"], "orden": c.get("orden", 0), "publica": bool(c.get("publica")),
            "hosts": list(c.get("hosts", [])) + [h for h in red_casa if h not in c.get("hosts", [])], "contesta": True}]
    for v in c.get("vecinas", []):
        r = vista(v["casa"])
        out.append({"casa": v["casa"], "nombre": v["nombre"], "orden": v.get("orden", 1), "publica": bool(v.get("publica")),
                    "hosts": hosts_de(v["casa"]), "contesta": r is not None})
    return sorted(out, key=lambda x: x["orden"])


def activar(mid):
    """Una vez por mundo, en la Casa que tiene el mundo bueno: nace el testigo, con el pase 1."""
    if not casa():
        raise M.Error(f"falta {CASA_JSON}")
    m = M.uno(mid)
    if m["estado"] != "vivo":
        raise M.Error(f"{m['nombre']} está congelado: el pase es para los mundos de la tienda")
    if m.get("relevo") or os.path.exists(_ruta(mid)):
        raise M.Error(f"{m['nombre']} ya tiene testigo: {json.dumps(leer(mid), ensure_ascii=False)}")
    for v in casa().get("vecinas", []):
        r = mirar(v["casa"])
        if r and mid in r["mundos"]:
            raise M.Error(f"{v['nombre']} ya conoce este mundo: no creo otro testigo")
    escribir(mid, 1, yo(), 0)
    M.actualizar(dict(m, relevo=True))


if __name__ == "__main__":
    try:
        if sys.argv[1:2] == ["activar"]:
            activar(sys.argv[2])
        c = casa()
        print("sin casa.json: una sola Casa" if not c else f"esta Casa: {c['casa']} ({c['nombre']}), publica={publica()}")
        for m in M.leer():
            if m.get("relevo"):
                e = leer(m["id"])
                print(f"  {m['id']}: el testigo es de {nombre_de(e['para'])} (pase {e['pase']}, turno {e['turno']}, {e['fecha']})")
        for v in (c or {}).get("vecinas", []):
            r = mirar(v["casa"])
            print(f"  vecina {v['nombre']}: " + ("no contesta" if r is None else f"contesta en {_hosts[v['casa']]}, {r['libre_gb']} GB libres"))
    except M.Error as e:
        print(f"ERROR: {e}")
        sys.exit(1)
