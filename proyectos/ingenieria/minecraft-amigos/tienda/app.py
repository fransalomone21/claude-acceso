"""Lo que piden las cinco pestanas de Minecraft.exe (docs/28; L0-23, L1-63 a L1-78): /api/app/<mundo>/<que>.

  GET   reglas comoes guia respaldos diario album foto novedades estilo
  POST  reglas respaldos album foto invitar estilo entrada          {"quien": el jugador elegido, ...}

Quien manda (docs/28 §1.2): los duenos estan en casa.json ("duenios"). Lo que cambia el mundo sin un dueno en 'quien' levanta
Negado (403). No es una clave: el que ponga una cuenta con ese nombre entra como el. Si el server anda en la otra maquina, lo que
depende de el (reglas, diario, respaldos) se lo pregunta a ella.

Las partes nuevas viven cada una en su archivo y se enganchan en PARTES. Cada modulo tiene:
  get(m, que, q)          m: la entrada del mundo (None si es «nuevo»); q: lo que va despues del ? . Devuelve un dict
  post(mid, que, p, log)  p: el cuerpo, con «quien». Devuelve el texto que ve la persona, o un dict con «motivo»
  LIBRES                  los «que» de post que puede el que no es dueno
Un error que la persona tiene que leer es M.Error (409) o Negado (403); el texto se muestra tal cual.
"""
import hashlib, importlib, json, os, re, shutil, threading, time, urllib.parse

import mundos as M
import opciones as O
import relevo as R

ALBUM = os.path.join(M.RAIZ, "album")
ALLA = ("reglas", "diario", "respaldos")          # se contestan donde corre el server
LIBRES = ("invitar", "foto")                      # lo unico que puede el que no es dueno
PARTES = {"mods": "app_mods", "ficha": "app_mods", "buscar": "app_mods", "traer": "app_mods", "maquinas": "app_maquinas", "paquete": "app_maquinas",
          "hoy": "app_vida", "notas": "app_vida", "semana": "app_vida", "recuerdo": "app_vida", "mapa": "app_vida"}
FOTO_MAX = 30_000_000
_llave = threading.Lock()


class Negado(M.Error):
    pass


def duenios():
    return (R.casa() or {}).get("duenios") or ["fran"]


def es_duenio(quien):
    return (quien or "").strip().lower() in [d.lower() for d in duenios()]


def exigir_duenio(quien, que="esto"):
    if not es_duenio(quien):
        raise Negado(f"{que[0].upper() + que[1:]} lo cambia {' o '.join(d.capitalize() for d in duenios())}: vos podés mirarlo.")


# ============================== quien tiene la app abierta, y los carteles ==============================

_vistas, _avisos, _n = {}, [], [int(time.time())]   # compu -> {quien, cuando, ...}; los avisos de los ultimos 90 s


def latido(q):
    """Cada programa pasa cada 5 s por /api/mundos y dice quien es. Devuelve los avisos que todavia no vio."""
    compu, quien = (q.get("compu") or "")[:40], (q.get("quien") or "")[:16]
    if not compu:
        return []
    ahora = time.time()
    with _llave:
        antes = _vistas.get(compu, {})
        _vistas[compu] = {"compu": compu, "quien": quien, "cuando": ahora, "version": q.get("version"), "aldia": q.get("aldia"), "mundo": q.get("mundo"), "guardado": antes.get("guardado", 0)}
        if ahora - antes.get("guardado", 0) > 60 or antes.get("aldia") != q.get("aldia"):
            _vistas[compu]["guardado"] = ahora
            _guardar_compus()
        desde = int(q.get("avisos") or 0)
        return [a for a in _avisos if ahora - a["cuando"] < 90 and a["n"] > desde and a["de"].lower() != quien.lower()]


def _guardar_compus():
    f = os.path.join(M.RAIZ, "compus.json")
    todas = {c["compu"]: c for c in _leer_json(f, [])}
    todas.update({c: {k: v[k] for k in ("compu", "quien", "cuando", "version", "aldia", "mundo")} for c, v in _vistas.items()})
    _escribir_json(f, list(todas.values()))


def compus():
    with _llave:
        todas = {c["compu"]: c for c in _leer_json(os.path.join(M.RAIZ, "compus.json"), [])}
        todas.update(_vistas)
    ahora = time.time()
    return sorted(({"compu": c["compu"], "quien": c["quien"], "ultima": time.strftime("%Y-%m-%d %H:%M", time.localtime(c["cuando"])), "abierta": ahora - c["cuando"] < 20,
                    "version": int(c.get("version") or 0), "mundo": c.get("mundo"), "aldia": {"si": True, "no": False}.get(c.get("aldia"))} for c in todas.values()), key=lambda c: c["ultima"], reverse=True)


def invitar(mid, quien):
    m = M.uno(mid)
    ahora = time.time()
    with _llave:
        abiertas = {c["quien"].lower(): c["quien"] for c in _vistas.values() if ahora - c["cuando"] < 20 and c["quien"]}
        _n[0] += 1
        _avisos[:] = [a for a in _avisos if ahora - a["cuando"] < 90] + [{"n": _n[0], "que": "invita", "de": quien or "alguien", "mundo": mid, "nombre": m["nombre"], "cuando": ahora}]
    abiertas.pop((quien or "").lower(), None)
    conocidos = {j["name"] for j in _json(m, "usercache.json")}
    faltan = sorted(c for c in conocidos if c.lower() not in abiertas and c.lower() != (quien or "").lower())
    llego = f"Le llegó a {_y(sorted(abiertas.values()))}. " if abiertas else "No le llegó a nadie: "
    return llego + (f"{_y(faltan)} no {'tiene' if len(faltan) == 1 else 'tienen'} la app abierta." if faltan else "" if abiertas else "ninguno tiene la app abierta.")


# ============================== utiles ==============================

def _y(xs):
    xs = list(xs)
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " y " + xs[-1]


def _leer_json(f, si_no):
    try:
        with open(f, encoding="utf-8") as h:
            return json.load(h)
    except (OSError, ValueError):
        return si_no


def _escribir_json(f, x):
    os.makedirs(os.path.dirname(f), exist_ok=True)
    with open(f + ".nuevo", "w", encoding="utf-8") as h:
        json.dump(x, h, ensure_ascii=False, indent=1)
    os.replace(f + ".nuevo", f)


def _json(m, archivo):
    return _leer_json(os.path.join(M.carpeta(m), archivo), [])


def _cartas(m):
    import armar as A
    cat, cur = A.cargar()
    return cat, cur, A.cartas_de(cur, m.get("cartas", []), m.get("combo"))


# ============================== Como es, y la Guia ==============================

def comoes(m):
    import aspectos as S
    cat, cur, ids = _cartas(m)
    tabla = S.cargar()[0]
    p = S.puntajes(ids, tabla, cur, cat["proyectos"])
    slugs = [s for c in cur["cartas"] if c["id"] in ids for s in c["mods"]] + list(cur.get("nucleo", []))
    return {"barras": [dict(b, **p[b["id"]]) for b in S.para_pagina(tabla, cur)["barras"]],
            "ayudas": [dict(a, nombre=cat["proyectos"].get(a["slug"], {}).get("titulo", a["slug"])) for a in S.ayudas(list(dict.fromkeys(slugs)))]}


_fichas = {}


def fichas_de(m):
    """fichas.de_mundo, guardado mientras no cambie lo publicado de ese mundo."""
    import fichas as F
    k = (m["id"], M.sello(m["id"]), tuple(m.get("cartas", [])))
    if k not in _fichas:
        for v in [x for x in _fichas if x[0] == m["id"]]:
            _fichas.pop(v)
        _fichas[k] = F.de_mundo(_cartas(m)[2], mundo=m["id"])
    return _fichas[k]


def guia(m):
    r = fichas_de(m)
    return {"dimensiones": r["dimensiones"], "linea": r["linea"]}


# ============================== Novedades: lo que dicen las listas guardadas, no una nota aparte ==============================

def novedades(m, tope=10):
    """Que mods entraron y salieron en cada cambio: cada respaldo de cambio guarda la lista de antes, asi que la diferencia entre
    una y la siguiente es el cambio. Por mod y no por carta: partir una carta en tres no es una novedad."""
    listas = [_leer_json(os.path.join(r, "lista.json"), None) for r in M.respaldos(m["id"])] + [_leer_json(M.lista_de(m["id"]), None)]
    listas = [l for l in listas if l]
    cat, cur, _ = _cartas(m)
    f = fichas_de(m)["cartas"]
    base, out = set(cur.get("nucleo", [])), []
    for a, b in zip(listas, listas[1:]):
        antes, ahora = ({e["slug"]: e["nombre"] for e in l["mods"] if e.get("tipo", "mod") == "mod" and e.get("slug")} for l in (a, b))
        entran, salen = set(ahora) - set(antes), set(antes) - set(ahora)
        sumo = []
        for c in cur["cartas"]:
            if c["mods"] and c["mods"][0] in entran and c["id"] in f:
                x = f[c["id"]]
                sumo.append({"id": c["id"], "nombre": c["nombre"], "desc": c["desc"], "familia": c["familia"], "impacto": x["impacto"], "donde": x["toca_texto"] if x["toca"] != "no" else None,
                             "empieza": (x["empieza"] or {}).get("texto")})
        cubiertos = {s for c in cur["cartas"] for s in c["mods"][1:]}   # una libreria que se fue con su mod no es noticia
        saco = [{"nombre": antes[s], "desc": None} for s in sorted(salen) if s not in cubiertos and s not in base and not _es_libreria(cat, s)]
        if sumo or saco:
            out.append({"fecha": b.get("publicado", ""), "sumo": sumo, "saco": saco})
    return {"novedades": out[::-1][:tope]}


def _es_libreria(cat, slug):
    return "library" in cat["proyectos"].get(slug, {}).get("categorias", [])


# ============================== Respaldos ==============================

TIPOS = {"diario": "Del día", "forzado": "Antes de cerrar un server trabado", "partido": "La otra versión"}


def respaldos(m):
    d = os.path.join(M.RESPALDOS, m["id"])
    out = []
    for x in sorted(os.listdir(d) if os.path.isdir(d) else [], reverse=True):
        r = os.path.join(d, x)
        f = re.search(r"(\d{4})(\d\d)(\d\d)(?:-(\d\d)(\d\d))?", x)
        if not os.path.isdir(r) or not f:
            continue
        i = _leer_json(os.path.join(r, "respaldo.json"), {})
        t = i.get("tipo") or "cambio"
        resto = re.sub(r"^\D*\d{8}(-\d{4,6})?-?", "", x).replace("-", " ").strip()
        motivo = f"Guardado por vos: {i['nombre']}" if t == "mano" and i.get("nombre") else "Guardado por vos" if t == "mano" else TIPOS.get(t) or (resto.capitalize() if resto else "Antes de cambiar mods")
        out.append({"id": x, "fecha": f"{f[1]}-{f[2]}-{f[3]} {f[4] or '00'}:{f[5] or '00'}", "motivo": motivo, "mb": _mb(r, i), "sirve": os.path.isdir(os.path.join(r, "mundo")) and os.path.exists(os.path.join(r, "lista.json"))})
    return {"lista": sorted(out, key=lambda c: c["fecha"], reverse=True)}


def _mb(r, i):
    """El tamano se mide una vez y queda anotado al lado: un respaldo no cambia."""
    if "mb" not in i:
        i["mb"] = round(sum(os.path.getsize(os.path.join(a, f)) for a, _, fs in os.walk(r) for f in fs) / 1e6)
        try:
            _escribir_json(os.path.join(r, "respaldo.json"), i)
        except OSError:
            pass
    return i["mb"]


def respaldar(mid, nombre, log):
    with R.candado(mid):
        m = M.uno(mid)
        if R.activo(m):
            R.traer(mid, log)
        M.respaldar_quieto(M.uno(mid), "mano", log, re.sub(r"\s+", " ", nombre or "").strip()[:40])
    return "Copia guardada."


def volver(mid, cual, log):
    if cual not in [c["id"] for c in respaldos(M.uno(mid))["lista"] if c["sirve"]]:
        raise M.Error("Esa copia ya no está, o no se puede usar.")
    M.volver(mid, log, cual)
    return "Listo: el mundo quedó como en esa copia. Lo de antes está apartado en la notebook."


# ============================== Diario ==============================

def diario(m):
    nivel = os.path.join(M.carpeta(m), m["nivel"])
    textos = _leer_json(os.path.join(O.WEB, "juego_es.json"), {})
    nombres = {u["uuid"]: u["name"] for u in _json(m, "usercache.json")}
    out = []
    d = os.path.join(nivel, "stats")
    for f in os.listdir(d) if os.path.isdir(d) else []:
        uid, ruta = f[:-5], os.path.join(d, f)
        s = _leer_json(ruta, {}).get("stats", {})
        c = s.get("minecraft:custom", {})
        logros = [(v.get("criteria") or {}, k) for k, v in _leer_json(os.path.join(nivel, "advancements", f), {}).items() if isinstance(v, dict) and v.get("done")]
        # los de verdad: ni las recetas, ni la raiz de cada pestana, que se da sola
        logros = sorted(((max(cr.values(), default=""), k) for cr, k in logros if "recipes/" not in k and not k.endswith("root") and k.startswith("minecraft:")), reverse=True)
        titulo = lambda k: textos.get("advancements." + k.split(":")[1].replace("/", ".") + ".title")
        out.append({"nombre": nombres.get(uid, "Alguien"), "horas": round(c.get("minecraft:play_time", 0) / 72000, 1), "muertes": c.get("minecraft:deaths", 0), "bichos": c.get("minecraft:mob_kills", 0),
                    "km": round(sum(v for k, v in c.items() if k.endswith("_one_cm") and "fall" not in k) / 100000, 1), "logros": len(logros), "ultimos": [t for t in (titulo(k) for _, k in logros) if t][:4],
                    "ultima": time.strftime("%Y-%m-%d %H:%M", time.localtime(os.path.getmtime(ruta)))})
    return {"jugadores": sorted(out, key=lambda j: -j["horas"])}


# ============================== Album ==============================

def album(m):
    return {"fotos": [{k: x[k] for k in ("id", "quien", "cuando")} for x in sorted(_leer_json(os.path.join(ALBUM, m["id"], "album.json"), []), key=lambda x: x["cuando"], reverse=True)]}


def foto(m, i):
    x = next((x for x in _leer_json(os.path.join(ALBUM, m["id"], "album.json"), []) if x["id"] == i), None)
    if not x:
        raise M.Error("esa foto no está")
    return os.path.join(ALBUM, m["id"], x["id"] + ".png")


def sumar_foto(m, quien, nombre, b):
    if not b.startswith(b"\x89PNG\r\n\x1a\n") or len(b) > FOTO_MAX:
        raise M.Error("eso no es una foto del juego")
    f = re.match(r"(\d{4}-\d\d-\d\d)_(\d\d)\.(\d\d)", nombre or "")
    i, d = hashlib.sha1(b).hexdigest()[:16], os.path.join(ALBUM, m["id"])
    with _llave:
        l = _leer_json(os.path.join(d, "album.json"), [])
        if any(x["id"] == i for x in l):
            return "Ya estaba."
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, i + ".png"), "wb") as h:
            h.write(b)
        _escribir_json(os.path.join(d, "album.json"), l + [{"id": i, "quien": quien or "alguien", "cuando": f"{f[1]} {f[2]}:{f[3]}" if f else time.strftime("%Y-%m-%d %H:%M")}])
    return "Sumada."


def borrar_foto(m, i):
    with _llave:
        f = os.path.join(ALBUM, m["id"], "album.json")
        l = _leer_json(f, [])
        if not any(x["id"] == i for x in l):
            raise M.Error("esa foto no está")
        _escribir_json(f, [x for x in l if x["id"] != i])
        os.remove(os.path.join(ALBUM, m["id"], i + ".png"))
    return "Ya no está en el álbum."


# ============================== Estilo: los shaders y texturas de todas las compus ==============================

CARPETA = {"shader": "shaders", "textura": "texturas"}


def estilo(m):
    import reglas
    medido = _leer_json(os.path.join(os.path.dirname(O.WEB), "datos", "fps.json"), {})
    return {"distancia": int(reglas.properties(m).get("view-distance", 10)), "medido": medido.get(m["id"], {}), "publica": R.publica() and m["estado"] == "vivo"}


def sumar_estilo(tipo, nombre, b):
    import io, zipfile
    if tipo not in CARPETA or not R.publica():
        raise M.Error("Se suman con la notebook prendida.")
    nombre = os.path.basename(nombre or "")
    if not re.fullmatch(r"[^\\/:*?\"<>|]{1,100}\.zip", nombre):
        raise M.Error("Tiene que ser un archivo .zip.")
    try:
        ls = zipfile.ZipFile(io.BytesIO(b)).namelist()
    except zipfile.BadZipFile:
        raise M.Error("Ese .zip está roto.")
    if tipo == "shader" and not any(re.search(r"(^|/)shaders/", n) for n in ls):
        raise M.Error("Eso no es un shader: adentro no tiene la carpeta «shaders».")
    if tipo == "textura" and "pack.mcmeta" not in ls:
        raise M.Error("Eso no es un paquete de texturas de Minecraft: le falta «pack.mcmeta».")
    d = os.path.join(M.ESTILOS, CARPETA[tipo])
    os.makedirs(d, exist_ok=True)
    if os.path.exists(os.path.join(d, nombre)):
        raise M.Error("Ya está en la lista.")
    with open(os.path.join(d, nombre), "wb") as h:
        h.write(b)
    return "Sumado. En un minuto les llega solo a todas las compus que tengan la app abierta."


def sacar_estilo(tipo, nombre):
    f = os.path.join(M.ESTILOS, CARPETA.get(tipo, "-"), os.path.basename(nombre or "-"))
    if not os.path.isfile(f):
        raise M.Error("No está en la lista.")
    d = os.path.join(M.APARTADOS, "estilos-" + time.strftime("%Y%m%d-%H%M%S"))
    os.makedirs(d)
    shutil.move(f, d)
    return "Sacado. A cada compu se le va solo; el archivo quedó apartado en la notebook."


# ============================== Este mundo: nombre, cara, donde, apartar ==============================

def entrada(mid, p, log):
    m = M.uno(mid)
    if p.get("apartar"):
        if M.escucha(m["puerto"]):
            raise M.Error("Hay que apagar el server primero.")
        with R.candado(mid):
            if R.activo(m):
                R.traer(mid, log)
            M.apartar(mid, log)
        return f"{m['nombre']} quedó apartado."
    cambia = {}
    if "nombre" in p:
        n = re.sub(r"\s+", " ", str(p["nombre"])).strip()
        if not re.fullmatch(r"[^\\/:*?\"<>|\x00-\x1f=]{1,30}", n):
            raise M.Error("El nombre va de 1 a 30 letras, sin barras, comillas ni signos raros.")
        if any(x["nombre"].lower() == n.lower() and x["id"] != mid for x in M.leer()):
            raise M.Error(f"Ya hay un mundo que se llama {n}.")
        # la carpeta del juego de cada compu se llama como el mundo al nacer: queda fijada, o el cambio la dejaria huerfana
        cambia.update(nombre=n, instancia=m.get("instancia") or m["nombre"])
    if "cara" in p:
        if p["cara"] not in O.CARAS:
            raise M.Error("no conozco esa cara")
        cambia["icono"] = p["cara"]
    if cambia:
        with R.candado(mid):
            if R.activo(m) and not M.escucha(m["puerto"]):
                R.traer(mid, log)
            M.actualizar(dict(M.uno(mid), **cambia))
    if p.get("donde") == "dos" and not m.get("relevo"):
        R.activar(mid)
        return "Guardado. La primera vez tarda unos minutos en subir a Drive: abajo, en Jugar, dice cuándo ya se puede apagar la notebook."
    return "Guardado."


# ============================== la puerta: GET y POST ==============================

def _alla(mid, que, metodo, cuerpo=None):
    """La otra maquina, si el server anda ahi."""
    if que not in ALLA:
        return None
    v, _ = R._vecina_prendida(mid, fresco=metodo == "POST")
    if not v or M.escucha(M.uno(mid)["puerto"]):
        return None
    code, r = R._pedir(R._hosts[v], f"/api/app/{mid}/{que}", cuerpo, tope=600 if metodo == "POST" else 15)
    if code == 403:
        raise Negado(r.get("motivo") or "no")
    if code != 200:
        raise M.Error(r.get("motivo") or f"{R.nombre_de(v)} contestó {code}")
    return r


def _parte(que):
    """El modulo de esa parte. Si todavia no esta en esta Casa, se dice; no es un 500."""
    try:
        return importlib.import_module(PARTES[que])
    except ModuleNotFoundError as e:
        if e.name != PARTES[que]:
            raise
        raise M.Error("Esto todavía no está en esta compu.")


def get(mid, que, q=None):
    if que in PARTES:
        return dict(_parte(que).get(None if mid == "nuevo" else M.uno(mid), que, q or {}), ok=True)
    m = M.uno(mid)
    r = _alla(mid, que, "GET")
    if r is not None:
        return r
    if que == "reglas":
        import reglas
        return dict(reglas.para_pagina(mid), ok=True)
    f = {"comoes": comoes, "guia": guia, "novedades": novedades, "respaldos": respaldos, "diario": diario, "album": album, "estilo": estilo}.get(que)
    if not f:
        raise M.Error("no existe")
    if que in ("comoes", "guia", "novedades") and not R.publica():
        raise M.Error("Esto se ve con la notebook prendida.")
    return dict(f(m), ok=True)


def post(mid, que, p, log):
    quien = p.get("quien")
    if que in PARTES:
        x = _parte(que)
        if que not in x.LIBRES:
            exigir_duenio(quien, "esto")
        return x.post(mid, que, p, log)
    if que not in LIBRES:
        exigir_duenio(quien, {"respaldos": "los respaldos", "estilo": "lo de todas las compus", "album": "el álbum"}.get(que, "este mundo"))
    r = _alla(mid, que, "POST", p)
    if r is not None:
        return r["motivo"]
    if que == "reglas":
        import reglas
        return reglas.pedido(mid, p, log)
    if que == "respaldos":
        return volver(mid, p["volver"], log) if p.get("volver") else respaldar(mid, p.get("guardar"), log)
    if que == "album":
        return borrar_foto(M.uno(mid), p.get("borrar"))
    if que == "estilo":
        return sacar_estilo(p.get("tipo"), p.get("sacar"))
    if que == "entrada":
        return entrada(mid, p, log)
    if que == "invitar":
        return invitar(mid, quien)
    raise M.Error("no existe")


def subir(mid, que, q, b):
    """Un archivo en el cuerpo: una foto (cualquiera) o un shader o textura (el dueno)."""
    if que == "foto":
        return sumar_foto(M.uno(mid), q.get("quien"), q.get("nombre"), b)
    exigir_duenio(q.get("quien"), "lo de todas las compus")
    return sumar_estilo(q.get("tipo"), q.get("nombre"), b)


def consulta(ruta):
    u = urllib.parse.urlsplit(ruta)
    return u.path, {k: v[0] for k, v in urllib.parse.parse_qs(u.query).items()}
