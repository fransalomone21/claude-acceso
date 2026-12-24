

# ============================== las reglas de juego (level.dat), los monstruos y la memoria: la pestana Mundo (docs/28 §3) ==============================
# Con el server prendido van por la consola y valen ya. Apagado, quedan en la entrada del mundo ("pendientes"), viajan con el, y se
# mandan solas al prender (M.prender -> al_prender): level.dat es del juego y no se escribe de afuera.

_sabidas = {}   # mundo -> (cuando, {regla: valor}): lo que contesto la consola o lo que esta Casa acaba de poner


def _nbt(b):
    """level.dat entero a diccionarios. Lo justo para leer."""
    import struct
    i = 0

    def tomar(f):
        nonlocal i
        v = struct.unpack_from(">" + f, b, i)[0]
        i += struct.calcsize(f)
        return v

    def texto():
        nonlocal i
        n = tomar("H")
        i += n
        return b[i - n:i].decode("utf-8", "replace")

    def carga(t):
        nonlocal i
        if t in (1, 2, 3, 4, 5, 6):
            return tomar("bhiqfd"[t - 1])
        if t in (7, 11, 12):
            n = tomar("i") * {7: 1, 11: 4, 12: 8}[t]
            i += n
            return None
        if t == 8:
            return texto()
        if t == 9:
            de, n = tomar("b"), tomar("i")
            return [carga(de) for _ in range(n)]
        if t == 10:
            d = {}
            while (h := tomar("b")) != 0:
                k = texto()
                d[k] = carga(h)
            return d
        raise ValueError(f"NBT {t}")
    t = tomar("b")
    texto()
    return carga(t)


def del_nivel(m):
    """{regla: valor} como quedaron la ultima vez que el server guardo; {} si el mundo todavia no se abrio nunca."""
    import gzip
    try:
        with gzip.open(os.path.join(M.carpeta(m), m["nivel"], "level.dat")) as f:
            return dict(_nbt(f.read())["Data"]["GameRules"])
    except (OSError, KeyError, ValueError, EOFError):
        return {}


def _lo_que_dijo(m, desde, claves, tope):
    """Las respuestas de la consola a esas reglas, en el log del server a partir de 'desde'."""
    f, t0, r = os.path.join(M.carpeta(m), "logs", "latest.log"), time.time(), {}
    while time.time() - t0 < tope:
        try:
            with open(f, "rb") as h:
                h.seek(desde)
                r = {k: v for k, v in re.findall(r"Gamerule (\S+) is (?:currently|now) set to: (\S+)", h.read().decode("utf-8", "replace")) if k in claves}
        except OSError:
            pass
        if len(r) == len(claves):
            break
        time.sleep(0.15)
    return r


def _tamano_log(m):
    try:
        return os.path.getsize(os.path.join(M.carpeta(m), "logs", "latest.log"))
    except OSError:
        return 0


def vigentes(m, preguntar=()):
    """Las reglas de juego de hoy: level.dat, mas lo que contesta la consola si el server anda, mas lo pendiente si esta apagado."""
    r = del_nivel(m)
    if not M.escucha(m["puerto"]):
        r.update((m.get("pendientes") or {}).get("reglas", {}))
        return r
    cuando, sabe = _sabidas.get(m["id"], (0, {}))
    p = M._procesos.get(m["id"])
    if time.time() - cuando > 20 and p and p.poll() is None:   # por su entrada es al instante; por la ventana seria un segundo por regla
        desde = _tamano_log(m)
        for k in preguntar:
            M.consola(m["id"], f"gamerule {k}")
        sabe = dict(sabe, **_lo_que_dijo(m, desde, set(preguntar), 4))
        _sabidas[m["id"]] = (time.time(), sabe)
    r.update(sabe)
    return r


def _mandar(m, reglas, manda, tope=8):
    """Por la consola, y comprobado: el server contesta cada regla con el valor que quedo."""
    desde = _tamano_log(m)
    for k, v in reglas.items():
        if not M.consola(m["id"], f"gamerule {k} {v}"):
            raise M.Error("no pude escribirle al server")
    for c in manda:
        M.consola(m["id"], c)
    dijo = _lo_que_dijo(m, desde, set(reglas), tope)
    mal = [k for k, v in reglas.items() if dijo.get(k) != v]
    if mal:
        raise M.Error(f"el server no tomó {', '.join(mal)}")
    _sabidas[m["id"]] = (_sabidas.get(m["id"], (0, {}))[0], dict(_sabidas.get(m["id"], (0, {}))[1], **dijo))


def al_prender(mid, log=print, tope=300):
    """Lo que quedo pendiente con el server apagado: se manda cuando termino de abrir y se borra recien cuando el server lo contesto."""
    m = M.uno(mid)
    _sabidas.pop(mid, None)
    p = m.get("pendientes")
    if not p:
        return
    f, t0 = os.path.join(M.carpeta(m), "logs", "latest.log"), time.time()
    while time.time() - t0 < tope and M.escucha(m["puerto"]):
        try:
            if re.search(r"\]: Done \(", open(f, encoding="utf-8", errors="replace").read()):
                break
        except OSError:
            pass
        time.sleep(1)
    try:
        _mandar(m, p.get("reglas", {}), p.get("manda", []), 30)
        m = dict(M.uno(mid))
        m.pop("pendientes", None)
        M.actualizar(m)
        log(f"{m['nombre']}: puse {len(p.get('reglas', {}))} reglas que esperaban al server")
    except M.Error as e:   # quedan pendientes: se prueba en el proximo prendido
        log(f"{m['nombre']}: las reglas que esperaban no entraron: {e}")


def guardar(mid, opciones, monstruos, log=print):
    """Lo que manda la pestana Mundo: {id de opciones.json: valor} y {regla del mod: si o no}."""
    import opciones as O, relevo as R
    conoce, props, reglas, manda, ram = O.del_mundo(), {}, {}, [], None
    try:
        for k, v in (opciones or {}).items():
            if k not in conoce:
                raise M.Error(f"no conozco la opción «{k}»")
            pone, mas = O.traducir(conoce[k], v)
            if conoce[k]["en"] == "server":
                props.update(pone)
            elif conoce[k]["en"] == "juego":
                reglas.update(pone); manda += mas
            else:
                ram = int(pone["ram_gb"])
    except ValueError as e:
        raise M.Error(str(e))
    with R.candado(mid):
        m = _en_su_lugar(mid, log)
        nivel = del_nivel(m)
        for k, v in (monstruos or {}).items():
            if nivel.get(k) not in ("true", "false") or not isinstance(v, bool):
                raise M.Error(f"este mundo no tiene la regla «{k}»")
            reglas[k] = str(v).lower()
        if ram is not None and ram > ram_max():
            raise M.Error(f"{ram} GB no entran en esta compu: hasta {ram_max()}")
        ya, despues = False, False
        if props:
            d = poner(mid, props, log)
            ya, despues = "ya vale" in d.lower() or "Una parte" in d, "próximo prendido" in d or "se prenda" in d
        if ram is not None:
            M.actualizar(dict(M.uno(mid), ram_gb=ram)); despues = True
        if reglas or manda:
            m = M.uno(mid)
            if M.escucha(m["puerto"]):
                _mandar(m, reglas, manda); ya = True
            else:
                p = m.get("pendientes") or {}
                M.actualizar(dict(m, pendientes={"reglas": dict(p.get("reglas", {}), **reglas), "manda": [c for c in p.get("manda", []) if c not in manda] + manda})); despues = True
        if not M.escucha(M.uno(mid)["puerto"]):
            return "Guardado: vale desde que se prenda el server."
        return "Guardado: una parte ya vale; el resto, desde el próximo prendido." if ya and despues else "Guardado, y ya vale." if ya else "Guardado: vale desde el próximo prendido."


def ram_max():
    """Lo que puede usar un server en esta compu: lo que queda sacando Windows y un juego liviano, o el tope de casa.json."""
    import ctypes, relevo as R
    kb = ctypes.c_ulonglong()
    ctypes.windll.kernel32.GetPhysicallyInstalledSystemMemory(ctypes.byref(kb))
    return min((R.casa() or {}).get("ram_max_gb", 99), max(4, round(kb.value / 2**20) - 7))


def properties(m):
    return dict(DE_FABRICA, **dict(l.split("=", 1) for l in _lineas(m)[1] if "=" in l and not l.startswith("#")))


def _monstruos(m, nivel):
    """Las reglas si/no de los mods que traen monstruos: el nombre es el del mod; sin la notebook (que tiene las fichas), el de la regla."""
    import relevo as R
    out = []
    if R.publica() and m["estado"] == "vivo":
        import app
        for f in app.fichas_de(m)["cartas"].values():
            if f["familia"] in ("jefes", "terror", "animales"):
                out += [{"id": r["id"], "nombre": r["nombre"], "mod": f["nombre"]} for r in f["reglas"]]
    else:
        out = [{"id": k, "nombre": re.sub(r"(?<=[a-z])(?=[A-Z])", " ", k[0].upper() + k[1:]), "mod": "Los de los mods"} for k in sorted(nivel) if re.search(r"(Spawn|Event)$", k)]
    vistos = {}
    for x in out:
        if nivel.get(x["id"]) in ("true", "false"):
            vistos.setdefault(x["id"], dict(x, nombre=re.sub(r"^Constant | Spawn$| Event$", "", x["nombre"]).strip(), si=nivel[x["id"]] == "true"))
    return sorted(vistos.values(), key=lambda x: (x["mod"], x["nombre"]))


def para_pagina(mid):
    import opciones as O, relevo as R
    m = M.uno(mid)
    r = leer(mid)
    juego = {k for o in O.del_mundo().values() if o["en"] == "juego" for v in o["valores"] for k in v["pone"]}
    nivel = vigentes(m, sorted(juego))
    fabrica = {k: x for o in O.del_mundo().values() if o["en"] == "juego" for v in o["valores"] if v["v"] == o["fabrica"] for k, x in v["pone"].items()}
    crudo = {k: v for k, v in properties(m).items() if k in REGLAS}
    crudo.update({k: nivel.get(k, fabrica[k]) for k in juego}, ram_gb=m["ram_gb"])
    mods = []
    if m["estado"] == "vivo":
        try:
            mods = [e.get("slug") for e in json.load(open(M.lista_de(mid), encoding="utf-8"))["mods"]]
        except (OSError, ValueError):
            pass
    return dict({k: r[k] for k in ("congelado", "prendido", "jugadores")}, crudo=crudo, monstruos=_monstruos(m, nivel), mods=mods, ram_max=ram_max(), libre_gb=M.libre_gb(),
                donde=R.nombre_de(R.yo()) if R.casa() else "esta compu", espera=bool(m.get("pendientes")))
