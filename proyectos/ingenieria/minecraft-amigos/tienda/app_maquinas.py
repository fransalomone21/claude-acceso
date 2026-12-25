"""La pestana Maquinas, del lado de la Casa (docs/28 §7, docs/30 §4; L1-75, L1-77, L1-61): que le falta a cada compu, y el paquete para una
nueva. Lo de ESTA compu lo contesta Minecraft.exe (Lanzador.cs, Maquina). La engancha app.py (PARTES).

El paquete lleva lo justo para que ande el programa: Minecraft.exe, Prism 9.4, el Java 21, las direcciones de la notebook y el id de ZeroTier.
Ni mundos ni mods: el programa crea el juego de cada mundo y baja sus mods al primer JUGAR. Por el id de la red (R-02) no va al repo ni a
Drive: se baja de la notebook con una direccion de una sola tanda, que deja de andar a las 24 horas.
"""
import os, random, shutil, threading, time, zipfile

import app, mundos as M, relevo as R

LIBRES = ()
KIT = os.path.join(os.path.expanduser("~"), "MinecraftServer", "kit-casa")
SALE = os.path.join(M.RAIZ, "paquete")          # Minecraft-casa.zip, el ultimo que se armo
PAQUETE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "paquete")
PRISM_BYTES = 40284279                          # Prism 9.4 oficial, el mismo de todas las compus
DURA = 24 * 3600
_lock = threading.Lock()
_paquete = {"armando": False, "paso": "", "codigo": None, "hasta": 0, "mb": 0, "error": None}


def _falta(c, publicada, mundos):
    """Que hay que hacer en esa compu, en un renglon."""
    if c["version"] and c["version"] < publicada:
        return "aviso", "Tiene la app vieja: abrila ahí una vez y se actualiza sola."
    if c["aldia"] is False:
        return "aviso", f"Le faltan mods de {mundos.get(c.get('mundo'), 'su mundo')}: dejá la app abierta ahí un ratito y los baja sola."
    if c["aldia"] is None:
        return "nada", "No se sabe cómo están sus mods: lo dice cuando la abran ahí."
    return "bien", "No le falta nada."


def get(m, que, q):
    if que == "paquete":
        app.exigir_duenio(q.get("quien"), "el paquete")
        return estado()
    if not app.es_duenio(q.get("quien")):
        return {"compus": None}
    import tienda
    publicada, mundos = tienda.programa()["version"], {x["id"]: x["nombre"] for x in M.leer()}
    out = []
    for c in app.compus():
        luz, texto = _falta(c, publicada, mundos)
        out.append(dict(c, luz=luz, falta=texto))
    return {"compus": out, "publica": R.publica()}


def post(mid, que, p, log):
    if que != "paquete":
        raise M.Error("no existe")
    if not R.publica():
        raise M.Error("Se arma con la notebook prendida.")
    with _lock:
        if _paquete["armando"]:
            return "Ya lo estoy armando."
        _paquete.update(armando=True, paso="Juntando todo…", error=None)
    threading.Thread(target=_armar, daemon=True).start()
    return "Lo estoy armando: tarda un minuto."


def _de(ruta, que):
    if not os.path.exists(ruta):
        raise M.Error(f"Falta {que} en la notebook.")
    return ruta


def _armar():
    try:
        import tienda
        prism = _de(os.path.join(KIT, "prism", "PrismLauncher-9.4.zip"), "Prism 9.4")
        if os.path.getsize(prism) != PRISM_BYTES:
            raise M.Error("El Prism 9.4 de la notebook está incompleto.")
        java = _de(os.path.join(os.environ["APPDATA"], "PrismLauncher", "java", "java-runtime-delta"), "el Java 21")
        archivos = [(_de(tienda.exe(), "la app"), "Minecraft.exe"), (prism, "PrismLauncher-9.4.zip"), (_de(os.path.join(PAQUETE, "red-zerotier.txt"), "el número de la red de ZeroTier"), "red-zerotier.txt")]
        archivos += [(_de(os.path.join(PAQUETE, f), f), f) for f in ("INSTALAR.bat", "instalar-casa.ps1", "invitado-red.ps1")]
        for a, _, fs in os.walk(java):
            archivos += [(os.path.join(a, f), os.path.join("java", "java-runtime-delta", os.path.relpath(os.path.join(a, f), java))) for f in fs]
        os.makedirs(SALE, exist_ok=True)
        nuevo = os.path.join(SALE, "Minecraft-casa.zip.nuevo")
        total = sum(os.path.getsize(f) for f, _ in archivos)
        va = 0
        with zipfile.ZipFile(nuevo, "w", zipfile.ZIP_DEFLATED, compresslevel=5) as z:
            z.writestr("Minecraft-casa/casa-red.txt", "\r\n".join(tienda.ips_casa()) + "\r\n")
            for f, como in archivos:
                z.write(f, "Minecraft-casa/" + como.replace(os.sep, "/"), zipfile.ZIP_STORED if como.endswith(".zip") else None)
                va += os.path.getsize(f)
                _paquete["paso"] = f"Armándolo, {100 * va // total} %"
        os.replace(nuevo, os.path.join(SALE, "Minecraft-casa.zip"))
        with _lock:
            _paquete.update(armando=False, paso="", codigo="".join(random.SystemRandom().choice("abcdefghjkmnpqrstuvwxyz") for _ in range(5)),
                            hasta=time.time() + DURA, mb=round(os.path.getsize(os.path.join(SALE, "Minecraft-casa.zip")) / 1e6))
    except Exception as e:
        with _lock:
            _paquete.update(armando=False, paso="", error=str(e))


def estado():
    import tienda
    with _lock:
        x = dict(_paquete)
    vale = bool(x["codigo"]) and time.time() < x["hasta"]
    return {"armando": x["armando"], "paso": x["paso"], "error": x["error"], "mb": x["mb"], "hasta": time.strftime("%Y-%m-%d %H:%M", time.localtime(x["hasta"])) if vale else None,
            "direcciones": [f"http://{ip}:{tienda.PUERTO}/bajar/{x['codigo']}" for ip in tienda.ips_casa()] if vale else []}


def zip_de(codigo):
    """El archivo de esa direccion, o None si no es la de hoy."""
    with _lock:
        vale = _paquete["codigo"] and codigo == _paquete["codigo"] and time.time() < _paquete["hasta"]
    return os.path.join(SALE, "Minecraft-casa.zip") if vale else None
