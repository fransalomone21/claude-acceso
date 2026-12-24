"""Las reglas de un mundo desde el programa (docs/26; L1-63, L1-64, L1-69 a L1-71): dificultad, modo, PvP, cuantos entran,
distancia de vision, quien puede usar comandos, un aviso y sacar a alguien.

El dueno del dato es la entrada del mundo en mundos.json ("reglas"): armar.preparar_server las vuelve a escribir en cada
prendido (antes pisaba lo cambiado a mano) y viajan con el mundo. Se cambian donde esta el testigo (docs/25): con el server
apagado, primero se trae. Lo que Minecraft acepta en vivo se aplica en el momento; el resto, en el proximo prendido.
"""
import json, os, re, uuid

import mundos as M

# clave de server.properties -> (valores que se aceptan, comando que lo aplica con el server prendido o None)
REGLAS = {"difficulty": (("peaceful", "easy", "normal", "hard"), "difficulty {}"),
          "gamemode": (("survival", "creative", "adventure"), "defaultgamemode {}"),
          "pvp": (("true", "false"), None),
          "max-players": (range(1, 31), None),
          "view-distance": (range(4, 17), None)}
DE_FABRICA = {"difficulty": "easy", "gamemode": "survival", "pvp": "true", "max-players": "8", "view-distance": "10"}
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
            "jugadores": [{"nombre": n, "comandos": n in ops, "adentro": prendido and n in M.jugadores(m)} for n in dict.fromkeys(conocidos + ops)]}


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
    if "reglas" in p:
        return poner(mid, p["reglas"], log)
    if "comandos" in p:
        return comandos(mid, p["comandos"], bool(p.get("puede")), log)
    if "aviso" in p:
        return avisar(mid, p["aviso"])
    if "sacar" in p:
        return sacar(mid, p["sacar"])
    raise M.Error("no entiendo el pedido")
