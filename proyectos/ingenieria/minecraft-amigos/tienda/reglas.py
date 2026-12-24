"""Las reglas de un mundo desde el programa (docs/26; L1-63, L1-64, L1-69 a L1-71): dificultad, modo, PvP, cuantos entran,
distancia de vision, quien puede usar comandos, un aviso y sacar a alguien.

El dueno del dato es la entrada del mundo en mundos.json ("reglas"): armar.preparar_server las vuelve a escribir en cada
prendido (antes pisaba lo cambiado a mano) y viajan con el mundo. Se cambian donde esta el testigo (docs/25): con el server
apagado, primero se trae. Lo que Minecraft acepta en vivo se aplica en el momento; el resto, en el proximo prendido.
"""
import json, os, re, time, uuid

import mundos as M

# clave de server.properties -> (valores que se aceptan, comando que lo aplica con el server prendido o None)
REGLAS = {"difficulty": (("peaceful", "easy", "normal", "hard"), "difficulty {}"),
          "gamemode": (("survival", "creative", "adventure"), "defaultgamemode {}"),
          "pvp": (("true", "false"), None),
          "max-players": (range(1, 31), None),
          "view-distance": (range(4, 17), None),
          "simulation-distance": (range(4, 13), None)}
DE_FABRICA = {"difficulty": "easy", "gamemode": "survival", "pvp": "true", "max-players": "8", "view-distance": "10", "simulation-distance": "6"}
NOMBRE = re.compile(r"[!-~]{1,16}")   # la regla del server 1.21.1, medida con probar_nombre.py


def para_server(m):
    """Lo que va a server.properties. El modo elegido vale para todos al entrar, no solo para los nuevos."""
    r = {k: str(v) for k, v in (m.get("reglas") or {}).items() if k in REGLAS}
    if "gamemode" in r:
        r["force-gamemode"] = "true"
    return r


def _lineas(m):
    f = os.path.join(M.carpeta(m), "server.properties")
    return f, open(f, encoding="utf-8", errors="replace").read().splitlines() if os.path.exists(f) else []


def escribir_properties(m, pon):
    f, ls = _lineas(m)
    hechas = set()
    for i, l in enumerate(ls):
        k = l.split("=", 1)[0]
        if k in pon:
            ls[i] = f"{k}={pon[k]}"; hechas.add(k)
    ls += [f"{k}={v}" for k, v in pon.items() if k not in hechas]
    with open(f, "w", encoding="utf-8") as h:
        h.write("\n".join(ls) + "\n")


def _json(m, archivo):
    try:
        return json.load(open(os.path.join(M.carpeta(m), archivo), encoding="utf-8"))
    except (OSError, ValueError):
        return []


def leer(mid):
    """Lo que rige hoy y a quien se conoce, para la pagina."""
    m = M.uno(mid)
    tiene = dict(l.split("=", 1) for l in _lineas(m)[1] if "=" in l and not l.startswith("#"))
    ops = [o["name"] for o in _json(m, "ops.json")]
    conocidos = [u["name"] for u in _json(m, "usercache.json")]
    prendido = M.escucha(m["puerto"])
    return {"mundo": mid, "nombre": m["nombre"], "congelado": m["estado"] != "vivo", "prendido": prendido,
            "reglas": {k: tiene.get(k, v) for k, v in DE_FABRICA.items()},
            "jugadores": [{"nombre": n, "comandos": n in ops, "adentro": prendido and n in M.jugadores(m)} for n in dict.fromkeys(conocidos + ops + (M.jugadores(m) if prendido else []))]}


def leer_donde_este(mid):
    """Lo mismo, de la maquina donde corre el server si no es esta."""
    import relevo as R
    v, _ = R._vecina_prendida(mid, fresco=False)
    if v and not M.escucha(M.uno(mid)["puerto"]):
        code, r = R._pedir(R._hosts[v], f"/api/mundos/{mid}/reglas", tope=10)
        if code == 200:
            return r
    return leer(mid)


def _en_su_lugar(mid, log):
    """El mundo aca y sin nadie que lo pueda mover: se llama con el candado puesto."""
    import relevo as R
    m = M.uno(mid)
    if m["estado"] != "vivo":
        raise M.Error(f"{m['nombre']} está congelado: se juega como está")
    if R.activo(m):
        R.traer(mid, log)
    return M.uno(mid)


def poner(mid, cambios, log=print):
    """Cambia las reglas. Devuelve el motivo que ve Fran: que ya vale y que espera al proximo prendido."""
    import relevo as R
    pon = {}
    for k, v in cambios.items():
        if k not in REGLAS:
            raise M.Error(f"no conozco la regla '{k}'")
        v = str(v).lower()
        if v not in [str(x) for x in REGLAS[k][0]]:
            raise M.Error(f"'{v}' no va en {k}")
        pon[k] = v
    with R.candado(mid):
        m = _en_su_lugar(mid, log)
        antes = leer(mid)["reglas"]
        pon = {k: v for k, v in pon.items() if antes.get(k) != v}
        if not pon:
            return "No cambió nada."
        m = dict(m, reglas=dict(m.get("reglas") or {}, **pon))
        M.actualizar(m)
        escribir_properties(m, para_server(m))
        if not M.escucha(m["puerto"]):
            return "Guardado: vale desde que se prenda el server."
        espera = []
        for k, v in pon.items():
            orden = REGLAS[k][1]
            if not (orden and M.consola(mid, orden.format(v))):
                espera.append(k)
            elif k == "gamemode":
                for j in M.jugadores(m):
                    M.consola(mid, f'gamemode {v} "{j}"')
        return "Guardado y ya vale." if not espera else "Guardado. " + ("Una parte ya vale; el resto, " if len(espera) < len(pon) else "Vale ") + "desde el próximo prendido."


def comandos(mid, nombre, puede, log=print):
    """Quien puede usar comandos (operador)."""
    import relevo as R
    if not NOMBRE.fullmatch(nombre or ""):
        raise M.Error(f"'{nombre}' no puede ser un nombre: hasta 16 letras, sin espacios ni tildes")
    with R.candado(mid):
        m = _en_su_lugar(mid, log)
        if M.escucha(m["puerto"]):
            if not M.consola(mid, f"{'op' if puede else 'deop'} {nombre}"):
                raise M.Error("no pude escribirle al server")
        else:
            ops = [o for o in _json(m, "ops.json") if o["name"].lower() != nombre.lower()]
            if puede:
                ops.append({"uuid": _uuid(m, nombre), "name": nombre, "level": 4, "bypassesPlayerLimit": False})
            with open(os.path.join(M.carpeta(m), "ops.json"), "w", encoding="utf-8") as h:
                json.dump(ops, h, indent=2)
        return f"{nombre} {'ya puede usar comandos' if puede else 'ya no usa comandos'}."


def _uuid(m, nombre):
    """El de las cuentas sin conexion: MD5 de 'OfflinePlayer:<nombre>', como lo arma el server."""
    conocido = next((u["uuid"] for u in _json(m, "usercache.json") if u["name"] == nombre), None)
    if conocido:
        return conocido
    import hashlib
    b = bytearray(hashlib.md5(("OfflinePlayer:" + nombre).encode("utf-8")).digest())
    b[6], b[8] = b[6] & 0x0F | 0x30, b[8] & 0x3F | 0x80
    return str(uuid.UUID(bytes=bytes(b)))


def avisar(mid, texto):
    texto = re.sub(r"\s+", " ", texto or "").strip()[:200]
    if not texto:
        raise M.Error("escribí el aviso")
    if not M.consola(mid, "say " + texto):
        raise M.Error("el server no está prendido")
    return "Avisado."


def sacar(mid, nombre):
    if not NOMBRE.fullmatch(nombre or ""):
        raise M.Error("no conozco a ese jugador")
    if not M.consola(mid, f'kick "{nombre}"'):
        raise M.Error("el server no está prendido")
    return f"{nombre} salió. Puede volver a entrar."


def pedido(mid, p, log=print):
    """POST /api/mundos/<id>/reglas: {"reglas": {...}} | {"comandos": nombre, "puede": bool} | {"aviso": texto} | {"sacar": nombre}.
    Si el mundo corre en la otra maquina, lo hace ella."""
    import relevo as R
    v, _ = R._vecina_prendida(mid)
    if v and not M.escucha(M.uno(mid)["puerto"]):
        code, r = R._pedir(R._hosts[v], f"/api/mundos/{mid}/reglas", p, tope=120)
        if code != 200:
            raise M.Error(r.get("motivo") or f"{R.nombre_de(v)} contestó {code}")
        return r["motivo"]
    if "opciones" in p or "monstruos" in p:
        return guardar(mid, p.get("opciones"), p.get("monstruos"), log)
    if "reglas" in p:
        return poner(mid, p["reglas"], log)
    if "comandos" in p:
        return comandos(mid, p["comandos"], bool(p.get("puede")), log)
    if "aviso" in p:
        return avisar(mid, p["aviso"])
    if "sacar" in p:
        return sacar(mid, p["sacar"])
    raise M.Error("no entiendo el pedido")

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
