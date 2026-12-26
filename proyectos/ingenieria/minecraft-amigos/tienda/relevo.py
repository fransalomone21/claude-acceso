"""El testigo: un mundo que se prende en la note o en la PC, en una sola a la vez (docs/25-un-mundo-dos-casas.md; L1-55,
L1-56, L1-57). Cada maquina corre su Casa (tienda.py) y las dos hablan por HTTP.

  <raiz>\\casa.json             quien es esta Casa: casa, nombre, publica (la que arma los mods), ram_max_gb, vecinas
  <raiz>\\relevo\\<id>.json      el testigo visto desde aca: pase, para, turno, fecha
  <raiz>\\relevo\\<id>-entrante  lo que se esta bajando (por SHA-1: si se corta, sigue donde quedo)
  <raiz>\\relevo\\<id>-anterior  lo que reemplazo el ultimo pase (los dos ultimos; nada se pisa sin copia)

La regla: solo la maquina a la que apunta 'para' prende el server. 'pase' sube en cada cesion y lo crea SOLO quien tiene
el testigo; un pase igual o menor al conocido se rechaza. Asi, corte donde se corte, el testigo queda en una maquina o en
ninguna (y pidiendolo de nuevo se completa), nunca en dos. Sin casa.json, o en un mundo sin "relevo": true, nada cambia.

Con "nube" en casa.json (nube.py), cuando nadie usa un mundo su testigo queda en Drive ('para': 'nube') con la copia: asi
lo abre cualquiera de las dos con la otra apagada (L1-58). Drive es un estacionamiento, no una maquina. Lo toma la que
Drive ponga primero; sin internet, se arreglan entre las dos si se ven; sola y sin internet, decide la persona
('ciegas') y al volver internet se mira si el mundo se partio.

  python relevo.py ver                    los testigos y las vecinas
  python relevo.py activar <mundo>        una sola vez, en la Casa que tiene el mundo bueno: crea su testigo
  python relevo.py dejar <mundo>          subirlo a Drive ahora (la Casa lo hace sola al apagar el server)
"""
import contextlib, hashlib, json, os, re, shutil, sys, threading, time, urllib.error, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor

import mundos as M
import nube as N

NUBE = "nube"
DIR =os.path.join(M.RAIZ, "relevo")
CASA_JSON = os.path.join(M.RAIZ, "casa.json")
PUERTO = 8765   # el de toda Casa; un host de prueba lleva el suyo (127.0.0.1:8782)
# lo que no viaja: registros, candados y la memoria del java (es de cada maquina)
CARPETAS_FUERA = {"logs", "crash-reports", ".mixin.out", "debug"}
ARCHIVOS_FUERA = {"session.lock", "user_jvm_args.txt", "server-prendido-por-la-casa.log"}
ANTERIORES = 2
ocupado = lambda: False   # la Casa pone aca 'hay un armado en curso' (tienda.py): publicando no se cede
es_casa = False           # lo prende tienda.py: un script suelto que toca un mundo lo retiene hasta terminar (retener)


class Confirmar(M.Error):
    """No se puede saber y lo tiene que decidir la persona. 'que' le dice al programa que preguntar."""
    def __init__(self, texto, que):
        super().__init__(texto)
        self.que = que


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
    if cual == NUBE:
        return "Drive"
    if cual == c.get("casa"):
        return c["nombre"]
    return next((v["nombre"] for v in c.get("vecinas", []) if v["casa"] == cual), cual or "nadie")


def activo(m):
    return casa() is not None and bool(m.get("relevo"))


def ram_gb(m):
    return min(m["ram_gb"], (casa() or {}).get("ram_max_gb", m["ram_gb"]))


# ============================== el testigo ==============================

_candados, _llave, _hondo = {}, threading.Lock(), {}


def _tomar(ruta):
    """El archivo tomado para este proceso (lo suelta Windows si el proceso muere), o None si lo tiene otro."""
    import msvcrt
    os.makedirs(DIR, exist_ok=True)
    f = open(ruta, "a+b")
    try:
        f.seek(0)
        msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
        return f
    except OSError:
        f.close()
        return None


@contextlib.contextmanager
def candado(mid, tope=-1):
    """Una operacion por mundo a la vez, entre los hilos de esta Casa y entre procesos (un script suelto y la Casa)."""
    t0 = time.time()
    ocupada = M.Error("ese mundo está en medio de otra operación: probá de nuevo en un rato")
    with _llave:
        c = _candados.setdefault(mid, threading.RLock())
    if not c.acquire(timeout=tope):
        raise ocupada
    f = None
    try:
        if casa() and not _hondo.get(mid):   # reentrante: el archivo lo toma el primero
            while (f := _tomar(os.path.join(DIR, f"{mid}.candado"))) is None:
                if 0 <= tope < time.time() - t0:
                    raise ocupada
                time.sleep(0.1)
        _hondo[mid] = _hondo.get(mid, 0) + 1
        try:
            yield
        finally:
            _hondo[mid] -= 1
    finally:
        if f:
            f.close()
        c.release()


_retenidos = {}


def retener(mid):
    """Un script suelto que va a tocar el mundo: mientras su proceso viva, la Casa no lo sube a Drive ni lo cede."""
    if casa() and not es_casa and mid not in _retenidos:
        for _ in range(20):   # la Casa lo toma un instante para mirar (quieto)
            f = _tomar(os.path.join(DIR, f"{mid}.retenido"))
            if f:
                _retenidos[mid] = f
                return
            time.sleep(0.1)
        raise M.Error(f"otro programa está usando {mid}: esperá que termine")


def quieto(m):
    """Nadie lo usa en esta maquina: ni un server, ni un armado de mods, ni un script."""
    if ocupado() or en_uso(m):
        return False
    f = _tomar(os.path.join(DIR, f"{m['id']}.retenido"))
    if f:
        f.close()
    return f is not None


def _ruta(mid):
    return os.path.join(DIR, f"{mid}.json")


def leer(mid):
    """El testigo visto desde aca. Falta o esta roto con el mundo ya activado: levanta (se falla cerrado, no se adivina).
    huella: la del mundo guardado en Drive (con para 'nube') o la que se abrio a ciegas."""
    if not os.path.exists(_ruta(mid)):
        if any(m["id"] == mid and m.get("relevo") for m in (M.leer() if os.path.exists(M.REGISTRO) else [])):
            raise M.Error(f"falta el testigo de {mid} ({_ruta(mid)}): no lo prendo sin saber quién lo tiene")
        return {"pase": 0, "para": None, "turno": 0, "fecha": None, "huella": None, "ciegas": False, "partido": None}
    try:
        e = json.load(open(_ruta(mid), encoding="utf-8"))
        return {"pase": int(e["pase"]), "para": e["para"], "turno": int(e["turno"]), "fecha": e.get("fecha"),
                "huella": e.get("huella"), "ciegas": bool(e.get("ciegas")), "partido": e.get("partido")}
    except (ValueError, KeyError, TypeError, OSError) as x:
        raise M.Error(f"el testigo de {mid} está roto ({_ruta(mid)}: {x}): no lo prendo sin saber quién lo tiene")


def escribir(mid, pase, para, turno, huella=None, ciegas=False, partido=None):
    os.makedirs(DIR, exist_ok=True)
    tmp = _ruta(mid) + ".tmp"
    e = {"pase": pase, "para": para, "turno": turno, "fecha": time.strftime("%Y-%m-%d %H:%M:%S")}
    e.update({k: v for k, v in (("huella", huella), ("ciegas", ciegas), ("partido", partido)) if v})
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(e, f)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, _ruta(mid))


def tiene(mid):
    m = M.uno(mid)
    return not activo(m) or _listo(leer(mid))


def exigir(mid):
    """Para todo lo que toca el mundo sin traerlo antes: si el testigo no esta aca, no se toca."""
    if activo(M.uno(mid)):
        retener(mid)   # antes de mirar: entre mirar y tocar, la Casa no lo sube
    if not tiene(mid):
        raise M.Error(f"{M.uno(mid)['nombre']} lo tiene {nombre_de(leer(mid)['para'])}: acá no se toca")


def nuevo_turno(mid):
    if activo(M.uno(mid)):
        e = leer(mid)
        escribir(mid, e["pase"], e["para"], e["turno"] + 1, e["huella"], e["ciegas"], e["partido"])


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
        ms[m["id"]] = dict(e, nombre=m["nombre"], puerto=m["puerto"], prendido=prendido, en_uso=prendido or en_uso(m),
                           jugadores=M.jugadores(m) if prendido else [], nube=como_va(m["id"], e))
    return {"casa": c["casa"], "nombre": c["nombre"], "publica": bool(c.get("publica")), "red_casa": list(red_casa),
            "libre_gb": round(M.libre_gb(), 1), "mundos": ms}


# ============================== el pase ==============================

def dar_manifiesto(mid, para, quiero=None):
    """GET /api/relevo/<id>/manifiesto?para=<casa>: solo quien tiene el testigo (o se lo cedio a quien pregunta), con el
    server apagado. Con quiero=<huella> (el mundo esta en Drive): cualquiera que tenga ESA version, para no bajarla de
    internet."""
    m = M.uno(mid)
    e = leer(mid)
    if not quiero and e["para"] not in (yo(), para):
        raise M.Error(f"{m['nombre']} lo tiene {nombre_de(e['para'])}")
    if en_uso(m):
        raise M.Error(f"{m['nombre']} está prendido en {nombre_de(yo())}")
    with candado(mid, 5):
        archivos, h = manifiesto(m)
    if h != (quiero or (h if e["para"] != yo() or _listo(e) else e["huella"])):
        raise M.Error(f"{nombre_de(yo())} no tiene esa versión")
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
        if e["partido"]:
            raise M.Error(PARTIDO)
        if not quieto(m):
            raise M.Error(f"{nombre_de(yo())} está armando mods: esperá que termine")
        if turno != e["turno"] or manifiesto(m)[1] != huella_vista:
            raise M.Error(f"{m['nombre']} cambió mientras se copiaba: probá de nuevo")
        escribir(mid, e["pase"] + 1, a, e["turno"])
        return {"pase": e["pase"] + 1, "turno": e["turno"]}


def soltar(mid, a, pase, turno, h):
    """POST /api/relevo/<id>/soltar: el mundo esta en Drive en ese pase y la vecina 'a', que no llega a Drive, lo pide. Si
    esta maquina llega, lo reclama en su nombre; si no, las dos juntas son todas las que lo pueden reclamar: alcanza con
    que esta lo anote. La vecina espera con su candado puesto: si las dos piden a la vez, la segunda opcion se rinde antes."""
    if a not in [v["casa"] for v in (casa() or {}).get("vecinas", [])]:
        raise M.Error(f"no conozco una Casa '{a}'")
    with candado(mid, 3 + 9 * (not casa().get("orden", 0))):
        e = leer(mid)
        if pase > e["pase"] and e["para"] != yo():   # la vecina sabe algo mas nuevo: el mundo quedo en Drive despues
            escribir(mid, pase, NUBE, turno, h)
            e = leer(mid)
        if e["para"] == a and e["pase"] == pase + 1 and e["huella"]:
            return {"pase": e["pase"], "turno": e["turno"]}   # ya se lo di: la respuesta se habia perdido
        if N.cfg() and e["para"] == NUBE:
            try:
                e = _segun_drive(mid, e)
                if e["para"] == NUBE and e["pase"] == pase and not N.reclamar(mid, e, a):
                    e = _segun_drive(mid, e)
            except N.SinNube:
                pass
        if e["para"] != NUBE or e["pase"] != pase:
            raise M.Error(f"{M.uno(mid)['nombre']} lo tiene {nombre_de(e['para'])}")
        escribir(mid, pase + 1, a, e["turno"], e["huella"])
        return {"pase": pase + 1, "turno": e["turno"]}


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


def _copiar(host, mid, log, quiero=None):
    """La carpeta de aca igual a la de la que lo tiene, por SHA-1. Devuelve el manifiesto que quedo puesto."""
    code, man = _pedir(host, f"/api/relevo/{mid}/manifiesto?para={yo()}" + (f"&huella={quiero}" if quiero else ""), tope=600)
    if code != 200:
        raise M.Error(man.get("motivo") or f"la otra Casa contestó {code}")
    return _poner(mid, man, lambda faltan: _bajar(host, mid, faltan, log), log)


def _poner(mid, man, bajar, log):
    """El mundo de ese manifiesto en la carpeta de aca: bajar(faltan) los deja en <id>-entrante y recien ahi se mueven."""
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
    _aplicar(m, man, faltan, tengo, bajar(faltan) if faltan else os.path.join(DIR, f"{mid}-entrante"), log)
    if manifiesto(m)[1] != man["huella"]:
        raise M.Error(f"la copia de {m['nombre']} no quedó igual a la de {nombre_de(man['para'])}: no la uso")
    if not os.path.exists(_ruta(mid)):   # antes que el registro: un mundo registrado sin testigo queda trabado
        escribir(mid, man["pase"], man["para"], man["turno"], man["huella"] if man["para"] == NUBE else None)
    M.escribir([m if x["id"] == mid else x for x in ms] if propia else ms + [m])
    return man


def _listo(e):
    """El testigo es de aca Y el mundo de aca es el ultimo. Reclamado en Drive y sin bajar todavia, 'huella' dice cual falta."""
    return e["para"] == yo() and (e["ciegas"] or not e["huella"])


def _segun_drive(mid, e):
    """El testigo de aca al dia con el de Drive: vale el del pase mas alto. Levanta SinNube si Drive no contesta."""
    n = N.testigo(mid)
    if e["para"] == NUBE and (n is None or n["pase"] < e["pase"]):   # se corto entre anotarlo aca y anotarlo en Drive
        if "testigo" not in N.carpetas(mid):   # no se vuelve a crear: las dos maquinas a la vez harian dos
            raise M.Error("la carpeta de este mundo ya no está en Drive: hay que mirarlo a mano (docs/25)")
        N.anotar(mid, e["pase"], NUBE, e["turno"], e["huella"])
    elif n and n["pase"] > e["pase"]:
        escribir(mid, n["pase"], n["para"], n["turno"], n["huella"])
        e = leer(mid)
    _anotado[mid] = e["pase"]
    return e


def _duena(mid, e, vistas, contestan):
    """La vecina con la que hay que hablar para traer el mundo, y lo que dice de el. Levanta si no contesta."""
    vs = [v["casa"] for v in casa().get("vecinas", [])]
    if e["para"] in contestan and e["para"] not in vistas:   # disco nuevo o registro borrado. No se adivina
        raise M.Error(f"el mundo se le pasó a {nombre_de(e['para'])} y esa máquina ya no lo conoce: hay que revisarlo a mano (docs/25)")
    for v in ([e["para"]] if e["para"] in vistas else []) + sorted(vistas, key=lambda v: -vistas[v]["pase"]):
        return v, vistas[v]
    quien = nombre_de(e["para"]) if e["para"] not in (None, yo()) else " o ".join(nombre_de(v) for v in vs)
    cuando = f" (lo último que sé es del {e['fecha'][:16]})" if e.get("fecha") else ""
    raise M.Error(f"el mundo lo tiene {quien} y no contesta{cuando}. Prendela y probá de nuevo: si lo abriera acá, "
                  "quedarían dos mundos distintos")


def traer(mid, log=print, tomar=True, otra=True):
    """Deja el mundo aca igual al ultimo y, con tomar, se queda con el testigo. Sin tomar es una copia: sirve para que el
    proximo pase tarde segundos. Vale el pase mas alto entre lo que se sabe aca, lo que dice Drive y lo que dicen las vecinas."""
    with candado(mid):
        aca = e = leer(mid)
        if e["partido"]:
            raise Confirmar(PARTIDO, "partido")
        if _listo(e):
            return
        sin = None if N.cfg() else "esta máquina todavía no entra a Drive"
        if N.cfg():
            try:
                aca = e = _segun_drive(mid, e)
            except N.SinNube as x:
                sin = str(x)
        contestan = {v["casa"]: r["mundos"] for v in casa().get("vecinas", []) if (r := mirar(v["casa"]))}
        vistas = {v: ms[mid] for v, ms in contestan.items() if mid in ms}
        for s in vistas.values():
            if s.get("roto"):
                raise M.Error(s["roto"])
            if s["pase"] > e["pase"]:
                e = dict(s)
        if e["para"] == NUBE or (e["para"] == yo() and e.get("huella")):
            return _de_la_nube(mid, e, sin, vistas, tomar, log)
        v, s = _duena(mid, e, vistas, contestan)
        if s["prendido"]:
            raise M.Error(f"ya está prendido en {nombre_de(v)}")
        pedido = {"a": yo(), "pase": aca["pase"], "para": aca["para"], "turno": aca["turno"], "huella": None}

        def se_movio():   # la vecina lo solto (lo termino de guardar en Drive) despues de que la mire: hay que mirar de nuevo
            return otra and ((mirar(v) or {}).get("mundos", {}).get(mid) or {}).get("pase", 0) > s["pase"]
        if s["pase"] < aca["pase"] and aca["para"] == v:
            if not tomar:
                return   # lo ultimo esta aca: no hay nada que copiar
            log(f"{nombre_de(v)} nunca lo llegó a tomar: vuelve acá")
            if aca["huella"]:   # lo habia reclamado en Drive: lo ultimo es lo que esta alla
                _contenido(mid, aca["huella"], sin, vistas, log)
        else:
            log(f"trayendo el mundo de {nombre_de(v)}")
            try:
                man = _copiar(_hosts[v], mid, log)
            except M.Error:   # N0, 2026-12-24: justo entre mirarla y pedirselo
                if not se_movio():
                    raise
                log("lo acaba de guardar en Drive: lo tomo de ahí")
                return traer(mid, log, tomar, otra=False)
            if not tomar:
                escribir(mid, max(man["pase"], aca["pase"]), man["para"], man["turno"], man["huella"] if man["para"] == NUBE else None)
                log("copia al día (el testigo sigue allá)")
                return
            pedido.update(turno=man["turno"], huella=man["huella"])
        code, r = _pedir(_hosts[v], f"/api/relevo/{mid}/ceder", pedido, tope=600)
        if code != 200 and se_movio():
            log("mientras se copiaba lo guardó en Drive: lo tomo de ahí")   # la vecina lo solto en el medio: se mira de nuevo
            return traer(mid, log, tomar, otra=False)
        if code != 200:
            raise M.Error(r.get("motivo") or f"la otra Casa contestó {code}")
        if r["pase"] <= aca["pase"]:
            raise M.Error(f"{nombre_de(v)} mandó un pase viejo ({r['pase']}, acá ya había {aca['pase']}): no lo tomo")
        escribir(mid, r["pase"], yo(), r["turno"])
        log(f"el testigo es de {nombre_de(yo())} (pase {r['pase']}, turno {r['turno']})")


# ============================== Drive como tercero (nube.py; L1-58) ==============================

PARTIDO = "este mundo se abrió en las dos máquinas sin internet: hay dos versiones y hay que elegir con cuál seguir"
_anotado = {}     # mundo -> el ultimo pase que se vio anotado en Drive
_subiendo = {}    # mundo -> (MB subidos, MB en total)
_sin_nube = {}    # mundo -> por que no se pudo guardar
_espera = {}      # mundo -> no antes de esta hora
REINTENTO_S, REINTENTO_ERROR_S = 60, 600   # sin internet; con un error que no se arregla solo (no entra en Drive)
despertar = threading.Event()


def _contenido(mid, h, sin, vistas, log):
    """La carpeta de aca con ESA version del mundo: ya esta, la tiene una vecina prendida, o se baja de Drive."""
    propia = next((m for m in (M.leer() if os.path.exists(M.REGISTRO) else []) if m["id"] == mid), None)
    if propia:
        if en_uso(propia):
            raise M.Error(f"{propia['nombre']} está prendido acá")
        if manifiesto(propia)[1] == h:
            return
    for v in vistas:
        try:
            _copiar(_hosts[v], mid, log, h)
            return
        except (M.Error, OSError) as x:
            log(f"de {nombre_de(v)} no: {x}")
    if sin:
        raise M.Error(f"lo último del mundo está en Drive y no llego: {sin}")
    man = N.manifiesto(mid, h)
    if huella(man["archivos"]) != h:
        raise M.Error("la lista de archivos de Drive llegó distinta: no toco nada")

    def bajar(faltan):
        d = os.path.join(DIR, f"{mid}-entrante")
        os.makedirs(d, exist_ok=True)
        quiero = {a["sha1"]: a for a in faltan}

        def malos():
            return [s for s, a in quiero.items() if not (os.path.exists(f := os.path.join(d, s)) and os.path.getsize(f) == a["bytes"] and _sha1(f) == s)]
        if VACIO in quiero:
            open(os.path.join(d, VACIO), "wb").close()
        faltan = malos()   # si se corto, sigue donde quedo
        mb = sum(quiero[s]["bytes"] for s in faltan) / 1e6
        log(f"bajo de Drive {len(faltan)} archivos ({mb:.0f} MB)")
        if faltan:
            N.bajar(mid, faltan, d)
        if faltan := malos():
            raise M.Error(f"{len(faltan)} archivos llegaron distintos de Drive: probá de nuevo. El mundo de acá no se tocó")
        return d
    _poner(mid, dict(man, para=NUBE), bajar, log)


VACIO = hashlib.sha1(b"").hexdigest()   # un archivo vacio no viaja: se crea


def _de_la_nube(mid, e, sin, vistas, tomar, log):
    """El mundo esta estacionado en Drive (o ya reclamado por esta maquina y a medio traer): primero lo ultimo aca, despues
    el testigo."""
    _contenido(mid, e["huella"], sin, vistas, log)
    if e["para"] == yo():   # el reclamo ya habia ganado: se corto antes de terminar
        if tomar:
            escribir(mid, e["pase"], yo(), e["turno"])
        return
    if not tomar:
        if leer(mid)["pase"] < e["pase"]:
            escribir(mid, e["pase"], NUBE, e["turno"], e["huella"])
        return
    if not sin:
        try:
            t = N.reclamar(mid, e, yo())
            if not t:
                e = _segun_drive(mid, leer(mid))
                raise M.Error(f"{M.uno(mid)['nombre']} lo tomó {nombre_de(e['para'])} en este mismo momento")
            escribir(mid, t["pase"], yo(), t["turno"])
            log(f"el testigo es de {nombre_de(yo())} (pase {t['pase']}, turno {t['turno']})")
            return
        except N.SinNube as x:   # quiza llego a anotarlo: si es asi, la proxima vez se completa
            sin = str(x)
    for v in vistas:   # sin Drive pero viendose: las dos son todas las que lo pueden reclamar
        code, r = _pedir(_hosts[v], f"/api/relevo/{mid}/soltar", {"a": yo(), "pase": e["pase"], "turno": e["turno"], "huella": e["huella"]}, tope=120)
        if code != 200:
            raise M.Error(r.get("motivo") or f"{nombre_de(v)} contestó {code}")
        escribir(mid, r["pase"], yo(), r["turno"])
        log(f"el testigo es de {nombre_de(yo())}, de acuerdo con {nombre_de(v)} (pase {r['pase']})")
        return
    otras = " o ".join(nombre_de(v["casa"]) for v in casa().get("vecinas", []))
    raise Confirmar(f"no puedo saber si este mundo se abrió en {otras} después del {(e.get('fecha') or '?')[:16]}: {sin}, y {otras} no contesta", "ciegas")


def abrir_a_ciegas(mid, log=print):
    """La persona dijo que nadie lo abrio en otro lado. Queda anotado, y al volver internet se comprueba (aclarar)."""
    with candado(mid):
        e = leer(mid)
        if e["para"] != NUBE or manifiesto(M.uno(mid))[1] != e["huella"]:
            raise M.Error("acá no está lo último del mundo: hace falta internet para traerlo")
        escribir(mid, e["pase"] + 1, yo(), e["turno"], e["huella"], ciegas=True)
        log("abierto sin poder preguntar: se comprueba cuando vuelva internet")


def aclarar(mid, log=print):
    """Lo abierto a ciegas: apenas contesta Drive (o la vecina) se ve si alguien mas lo abrio. Si no, queda en regla; si si,
    'partido': no se pisa ninguno de los dos y lo resuelve la persona (resolver)."""
    with candado(mid):
        e = leer(mid)
        if not e["ciegas"] or e["partido"] or e["para"] != yo():
            return
        base = {"pase": e["pase"] - 1, "turno": e["turno"], "huella": e["huella"]}
        n = None
        if N.cfg():
            n = N.testigo(mid)
            if n is None or n["pase"] < e["pase"]:
                n = N.reclamar(mid, base, yo()) or N.testigo(mid)
        else:
            for v in casa().get("vecinas", []):
                s = ((mirar(v["casa"]) or {}).get("mundos") or {}).get(mid)
                if s and s["para"] == NUBE and s["pase"] == base["pase"]:
                    code, r = _pedir(_hosts[v["casa"]], f"/api/relevo/{mid}/soltar", dict(base, a=yo()), tope=120)
                    n = {"pase": r["pase"], "para": yo()} if code == 200 else None
                elif s and s["pase"] >= e["pase"]:
                    n = s
        if not n:
            return
        if n["pase"] == e["pase"] and n["para"] == yo():
            escribir(mid, e["pase"], yo(), e["turno"])
            log(f"{mid}: nadie más lo había abierto, sigue siendo uno solo")
        else:
            escribir(mid, e["pase"], yo(), e["turno"], e["huella"], True, {k: n.get(k) for k in ("pase", "para", "turno", "huella")})
            log(f"{mid}: PARTIDO, también lo abrió {nombre_de(n['para'])} (pase {n['pase']})")


def resolver(mid, con, log=print):
    """El mundo se partio: la persona elige. El que no se elige se guarda, no se borra: el de aca en respaldos\\, el de la
    otra maquina en Drive (conservados/)."""
    with candado(mid):
        e, m = leer(mid), M.uno(mid)
        if not e["partido"]:
            return
        if en_uso(m):
            raise M.Error(f"primero apagá el server de {m['nombre']}")
        n = N.testigo(mid) if N.cfg() else e["partido"]
        if con == "alla":
            M.respaldar(m, log, tipo="partido")
            escribir(mid, n["pase"], n["para"], n["turno"], n["huella"])
            log(f"seguimos con el de la otra máquina; el de acá quedó en {M.RESPALDOS}")
            return
        if not N.cfg() or n["para"] != NUBE:
            raise M.Error(f"para quedarte con el de acá, primero apagá el server en {nombre_de(n['para'])} y esperá que lo guarde en Drive")
        N.conservar(mid, n["huella"])
        t = N.reclamar(mid, n, yo())
        if not t:
            raise M.Error("la otra máquina lo acaba de tomar: probá de nuevo")
        escribir(mid, t["pase"], yo(), t["turno"])
        log("seguimos con el de esta máquina; el otro quedó guardado en Drive")


def dejar(mid, log=print):
    """El mundo y su testigo a Drive: la maquina se puede apagar y lo abre cualquiera. True si quedo. La subida va SIN el
    candado (prender no la espera: la corta). Recien con todo arriba se vuelve a mirar que nada cambio, se anota aca y
    despues en Drive: en ese orden un corte lo deja sin duena y se completa solo; al reves quedarian dos."""
    with candado(mid):
        e, m = leer(mid), M.uno(mid)
        if not _listo(e) or e["ciegas"] or e["partido"] or not quieto(m):
            return False
        archivos, h = manifiesto(m)
    n = N.testigo(mid)
    if n and n["pase"] > e["pase"]:
        with candado(mid):
            escribir(mid, e["pase"], yo(), e["turno"], h, True, {k: n[k] for k in ("pase", "para", "turno", "huella")})
        raise M.Error(PARTIDO)
    donde = {a["sha1"]: a for a in archivos if a["sha1"] != VACIO}
    if n is None:
        N.preparar(mid)
    hay = N.objetos(mid)
    faltan = [s for s, a in donde.items() if hay.get(s) != a["bytes"]]
    mb = sum(donde[s]["bytes"] for s in faltan) / 1e6
    if faltan:
        libre = N.libre_gb()
        if libre is not None and libre - mb / 1074 < N.RESERVA_GB:
            raise M.Error(f"no entra en Drive: quedan {libre:.1f} GB y hacen falta {mb / 1074 + N.RESERVA_GB:.1f}")
        log(f"{mid}: subo a Drive {len(faltan)} archivos ({mb:.0f} MB)")
        _subiendo[mid] = (0, mb)
        try:
            if not N.subir(mid, {s: local(m, donde[s]["ruta"]) for s in faltan}, os.path.join(DIR, f"{mid}-saliente"),
                           lambda b: _subiendo.__setitem__(mid, (b / 1e6, mb)), lambda: en_uso(m) or leer(mid) != e):
                log(f"{mid}: lo prendieron o se fue a otra máquina, dejo de subir")
                return False
            hay = N.objetos(mid)
        finally:
            _subiendo.pop(mid, None)
        mal = [s for s in faltan if hay.get(s) != donde[s]["bytes"]]
        if mal:
            raise N.SinNube(f"{len(mal)} archivos no llegaron iguales a Drive")
    if leer(mid) != e:   # la limpieza la hace solo quien lo tiene: en el medio lo pudo pedir la otra
        return False
    man = {"turno": e["turno"], "huella": h, "mundo": m, "archivos": archivos}
    N.guardar_manifiesto(mid, e["pase"] + 1, dict(man, pase=e["pase"] + 1))
    N.limpiar(mid, hay, man)
    with candado(mid):
        if leer(mid) != e or M.uno(mid) != m or not quieto(m) or manifiesto(m)[1] != h:
            return False
        escribir(mid, e["pase"] + 1, NUBE, e["turno"], h)
        N.anotar(mid, e["pase"] + 1, NUBE, e["turno"], h)
        _anotado[mid] = e["pase"] + 1
    log(f"{mid}: guardado en Drive (pase {e['pase'] + 1}, {len(archivos)} archivos)")
    return True


def como_va(mid, e=None):
    """Lo que ve Fran: si esta maquina se puede apagar. None si el mundo no usa Drive."""
    if not N.cfg():
        return None
    e = e or leer(mid)
    aca = nombre_de(yo())
    if mid in _subiendo:
        b, t = _subiendo[mid]
        return {"fase": "subiendo", "texto": f"Subiendo el mundo a Drive, {min(99, int(100 * b / max(t, 0.001)))} %: no apagues {aca}"}
    if e["partido"]:
        return {"fase": "partido", "texto": "Se abrió en las dos máquinas: hay que elegir con cuál seguir"}
    if e["para"] == NUBE and _anotado.get(mid, 0) >= e["pase"]:
        dia, hora = (e["fecha"] or " ").split(" ")[:2]
        cuando = hora[:5] if dia == time.strftime("%Y-%m-%d") else f"el {dia[8:10]}/{dia[5:7]}"
        return {"fase": "guardado", "texto": f"Guardado en Drive {cuando}: ya podés apagar {aca}"}
    if e["para"] == yo() and en_uso(M.uno(mid)):   # la subida arranca al apagarlo: decir «guardando» hacia esperar algo que no pasaba
        return {"fase": "prendido", "texto": "Se guarda en Drive cuando apagues el server"}
    if e["para"] in (NUBE, yo()):
        return {"fase": "pendiente", "texto": f"Falta guardarlo en Drive ({_sin_nube[mid]}): si apagás {aca}, no se abre en otra" if mid in _sin_nube
                else f"Guardando el mundo en Drive: no apagues {aca}"}
    return None


def _vuelta(mid, log):
    _sin_nube.pop(mid, None)   # se esta probando de nuevo: el motivo de la vez pasada ya no vale
    e = leer(mid)
    if e["ciegas"] and not e["partido"]:
        aclarar(mid, log)
    if _listo(e):
        dejar(mid, log)
    elif e["para"] == NUBE and _anotado.get(mid, 0) < e["pase"]:
        with candado(mid):
            _segun_drive(mid, leer(mid))


def cuidar_nube(log, cada=15):
    """El hilo de la Casa que deja en Drive lo que nadie usa, y completa lo que se corto. Si falla, prueba de nuevo solo."""
    nuevos = 0
    while True:
        despertar.wait(cada)
        despertar.clear()
        for m in (M.leer() if os.path.exists(M.REGISTRO) else []):
            if not activo(m) or not N.cfg() or time.time() < _espera.get(m["id"], 0):
                continue
            try:
                _vuelta(m["id"], log)
            except Exception as x:
                log(f"{m['id']}: sin guardar en Drive: {x}")
                _sin_nube[m["id"]] = "no hay internet" if isinstance(x, N.SinNube) else str(x)
                _espera[m["id"]] = time.time() + (REINTENTO_S if isinstance(x, N.SinNube) else REINTENTO_ERROR_S)
        if N.cfg() and not publica() and time.time() > nuevos:   # la PC conoce los mundos que nunca tuvo
            nuevos = time.time() + 600
            try:
                for mid in N.mundos():
                    conocer(mid, log)
            except Exception as x:
                log(f"mundos de Drive: {x}")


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


def prender(mid, en="auto", log=print, a_ciegas=False):
    """Lo que pide el programa. en: 'auto' (la primera de la lista que conteste y tenga lugar) o el id de una Casa.
    a_ciegas: la persona confirmo que no se abrio en otro lado (solo vale si de verdad no se puede preguntar)."""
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
    motivos, confirmar = [], None
    for destino in orden:
        if destino == yo():
            try:
                conocer(mid, log)
                try:
                    r = M.prender(mid, log)
                except Confirmar as e:
                    if not a_ciegas or e.que != "ciegas":
                        raise
                    abrir_a_ciegas(mid, log)
                    r = M.prender(mid, log)
            except M.Error as e:
                r = {"ok": False, "motivo": str(e), "confirmar": getattr(e, "que", None)}
        elif vista(destino) is None and mirar(destino) is None:
            r = {"ok": False, "motivo": f"{nombre_de(destino)} no contesta"}
        else:
            log(f"lo prende {nombre_de(destino)}")
            code, r = _pedir(_hosts[destino], f"/api/server/{mid}/prender", {"en": destino, "a_ciegas": a_ciegas}, tope=900)
            for l in r.get("log", []):
                log(f"{nombre_de(destino)}: {l}")
        if r.get("ok"):
            return {"ok": True, "motivo": r.get("motivo", ""), "en": destino}
        motivos.append(r.get("motivo") or "sin motivo")
        if r.get("confirmar") and not confirmar:   # hay algo que solo la persona puede decir: se le pregunta y se insiste ahi
            confirmar = {"que": r["confirmar"], "en": destino}
    # en automatico, que la segunda opcion este apagada no agrega nada a por que no pudo la primera
    utiles = [x for x in dict.fromkeys(motivos) if not x.endswith(" no contesta")] or motivos[:1]
    return dict({"ok": False, "motivo": ". ".join(utiles)}, **({"confirmar": confirmar["que"], "en": confirmar["en"]} if confirmar else {}))


def apagar(mid, log=print):
    propio = next((m for m in (M.leer() if os.path.exists(M.REGISTRO) else []) if m["id"] == mid), None)
    if not (propio and M.escucha(propio["puerto"])):
        v, _ = _vecina_prendida(mid)
        if v:
            log(f"lo apaga {nombre_de(v)}")
            _, r = _pedir(_hosts[v], f"/api/server/{mid}/apagar", {}, tope=330)
            return {"ok": bool(r.get("ok")), "motivo": r.get("motivo", "")}
    import siempre
    with siempre.a_mano(mid):
        r = M.apagar(mid, log)
    if r["ok"] and propio and activo(propio):
        _espera.pop(mid, None)
        despertar.set()   # a Drive ahora, no en la proxima vuelta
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
            m["nube"] = como_va(m["id"], e)
            for v in c.get("vecinas", []):
                s = ((vista(v["casa"]) or {}).get("mundos") or {}).get(m["id"]) or {}
                if (s.get("nube") or {}).get("fase") == "subiendo":
                    m["nube"] = s["nube"]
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
        if sys.argv[1:2] == ["dejar"]:
            print("guardado en Drive" if dejar(sys.argv[2]) else "no se subió: está en uso, o el testigo no está acá")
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
