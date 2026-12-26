"""El indice de juegos de la casa (fase 1 de juegos-casa): L1-01, L1-02, L1-03, L1-07, L1-11, L1-12, L2-*.

  python indice.py inventario --maquina note|pc|ambas   mide la maquina (scripts/inventario.ps1) y lo guarda
  python indice.py plan       --maquina ...             que haria el generador, sin tocar nada
  python indice.py generar    --maquina ...             arma Escritorio\\Juegos desde el catalogo (L2-GEN-01)
  python indice.py verificar  --maquina ...             0 = el indice esta completo; 1 = falta algo, nombrado (L2-VER-01)
  python indice.py sabotaje   --maquina ...             saca un juego del indice a proposito y exige el rojo con su nombre

Como queda Escritorio\\Juegos de cada maquina:
  1 - Todos los juegos\\   un acceso por juego (o una carpeta si tiene varias formas de arrancar)
  2 - De a dos\\           una carpeta por juego de a dos, con sus accesos y «Como jugar de a dos.txt» (L1-07)
  3 - Por modo\\, 4 - Por tipo\\, 5 - Por version\\   los ejes de clasificacion (L1-02, L1-11)
  Minecraft\\              destacado: los accesos de Minecraft juntos
  BLACK, Emuladores, Utilidades, Mods, Juegos de PC, Juegos instalados, Juegos de emulador: NO se tocan
  (son de otros proyectos o tienen juegos instalados adentro).

Los accesos del indice viejo (los sueltos de Juegos\\, «Juegos de a dos», «Sega - los dos en la PC», «Juegos de
PC\\Accesos» y «Minecraft») se MUEVEN al almacen de lanzadores C:\\Games\\_indice\\accesos\\ con su ruta, y el
indice los copia de ahi (L2-GEN-03/04): nada se borra. Lo que el generador mismo genero (carpetas con la marca
.indice-generado) lo regenera.

Las rutas de cada maquina viven en inventario/ (ignorado por git): el catalogo del repo no las lleva.
"""
import base64, csv, datetime, json, os, re, subprocess, sys, tempfile

AQUI = os.path.dirname(os.path.abspath(__file__))
PROY = os.path.dirname(AQUI)
CATALOGO = os.path.join(AQUI, "catalogo.json")
INVENTARIO_PS1 = os.path.join(AQUI, "inventario.ps1")
DATOS = os.path.join(PROY, "inventario")          # ignorado por git
LLAVE = os.path.expanduser(r"~\.ssh\pc-cable")
PC = "Fran@10.147.20.3"
ALMACEN = r"C:\Games\_indice\accesos"
PCSX2 = r"C:\Games\PCSX2-2.8.2\pcsx2-qt.exe"
RPCS3 = r"C:\Games\RPCS3\rpcs3.exe"
MARCA = ".indice-generado"
# La forma del indice. 2026-11-25: juegos de PC sueltos en Juegos\, una carpeta por consola, Minecraft, y la
# clasificacion junta. 2026-12-12 (orden del Escritorio, metodo /ordenar): las PUERTAS numeradas arriba (de donde
# se juega: PC, cada consola, Friv, Minecraft; y las dos formas de buscar: de a dos, por tipo y modo) y las TRIPAS
# sin numero abajo (Emuladores, Juegos de emulador, Mods, Utilidades: las usan BLACK y los scripts por su ruta).
# Nada suelto en la raiz salvo el LEEME. Los numeros son fijos: la note no tiene Android y su 05 falta a proposito,
# para que la misma carpeta se llame igual en las dos maquinas.
PC_CARPETA = "01 - Juegos de PC"
CARPETA_SISTEMA = {"Mega Drive": "02 - Sega", "PlayStation 2": "03 - PS2", "PlayStation 3": "04 - PS3", "Android": "05 - Android"}
CARPETA_DESTACADO = {"friv-2010": "06 - Friv 2010", "minecraft": "07 - Minecraft"}
DE_A_DOS = "08 - De a dos"
CLASIF = "09 - Por tipo y modo"
# 2026-12-26: Steam, Epic, los emuladores: lo que no es un juego y se abre para jugar. Estaban sueltos en el Escritorio
TIENDAS = "10 - Tiendas y emuladores"
RAICES = [PC_CARPETA, *CARPETA_SISTEMA.values(), DE_A_DOS, CLASIF, TIENDAS]
RAICES_VIEJAS = ["1 - Todos los juegos", "2 - De a dos", "3 - Por modo", "4 - Por tipo", "5 - Por version",
                 "Sega", "PS2", "PS3", "Android", "Clasificados", "Friv 2010", "Minecraft"]
ICONOS = r"C:\Games\_indice\iconos"
MANIFIESTO = r"C:\Games\_indice\generado-raiz.txt"     # los accesos sueltos de Juegos\ que genero el indice
EMULADORES = re.compile(r"retroarch|pcsx2|rpcs3|HD-Player", re.I)
EN_RED = re.compile(r"ser anfitrion|unirse a", re.I)
MIGRAR = ["Juegos", r"Juegos\Juegos de a dos", r"Juegos\Sega - los dos en la PC", r"Juegos\Juegos de PC\Accesos", r"Juegos\Minecraft"]
MODOS_DE_A_DOS = {"dos jugadores", "cooperativo", "pantalla dividida", "cada uno en su pantalla"}
INVALIDOS = re.compile(r'[\\/:*?"<>|]')


# ---------------------------------------------------------------- correr en una maquina
def correr_ps(maquina, texto, nombre):
    """Corre un script de PowerShell en la maquina y devuelve stdout. La PC, por scp + ssh (nunca cmd: el SSH de
    la PC abre PowerShell; leccion de juegos-casa del 2026-11-25)."""
    with tempfile.NamedTemporaryFile("w", suffix=".ps1", delete=False, encoding="utf-8-sig") as f:
        f.write(texto)
        tmp = f.name
    try:
        if maquina == "note":
            r = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", tmp],
                               capture_output=True, text=True, encoding="utf-8", errors="replace")
        else:
            remoto = f"C:/Games/_scripts/{nombre}"
            c = subprocess.run(["scp", "-q", "-i", LLAVE, tmp, f"{PC}:{remoto}"], capture_output=True, text=True)
            if c.returncode != 0:
                raise SystemExit(f"la PC no contesta (scp exit {c.returncode}): {c.stderr.strip()[:200]}")
            r = subprocess.run(["ssh", "-o", "ConnectTimeout=15", "-i", LLAVE, PC,
                                f"powershell -NoProfile -ExecutionPolicy Bypass -File {remoto}"],
                               capture_output=True, text=True, encoding="utf-8", errors="replace")
    finally:
        os.remove(tmp)
    if r.returncode != 0:
        raise SystemExit(f"[{maquina}] el script {nombre} fallo (exit {r.returncode}): {r.stderr.strip()[:500]}")
    return r.stdout


def json_de(salida):
    i = salida.find("{")
    return json.loads(salida[i:])


# ---------------------------------------------------------------- inventario
def inventario(maquina):
    texto = open(INVENTARIO_PS1, encoding="utf-8-sig").read()
    inv = json_de(correr_ps(maquina, texto, "inventario.ps1"))
    os.makedirs(DATOS, exist_ok=True)
    json.dump(inv, open(os.path.join(DATOS, f"{maquina}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return inv


def cargar_inventario(maquina):
    p = os.path.join(DATOS, f"{maquina}.json")
    if not os.path.exists(p):
        return inventario(maquina)
    return json.load(open(p, encoding="utf-8"))


# ---------------------------------------------------------------- plan
def nombre_ok(s):
    # 2026-12-12: un Flash de Friv («Pushy Elephant…») pasaba los 260 caracteres de ruta y su acceso no se creaba.
    # 90 alcanza para leerlo entero en el Explorador y deja ~150 para la carpeta más honda del índice.
    s = INVALIDOS.sub(" -", s).strip().rstrip(".")
    return s if len(s) <= 90 else s[:89].rstrip(" -.,") + "…"


def es_de(rel, carpeta):
    """rel (relativo al Escritorio) esta en la carpeta a migrar? 'Juegos' = solo los sueltos de Juegos\\."""
    d = os.path.dirname(rel).lower()
    if carpeta == "Juegos":
        return d == "juegos"
    return d == carpeta.lower() or d.startswith(carpeta.lower() + "\\")


def accesos_de(inv):
    """Los accesos utilizables: los del almacen, los de carpetas que se migran (con su ruta futura en el almacen) y
    los de carpetas que se dejan como estan. Los que estan adentro de lo generado no cuentan (son copias)."""
    out, migrar = [], []
    for it in inv["items"]:
        if it["clase"] not in ("acceso", "texto"):
            continue
        rel = it.get("rel") or ""
        if it.get("almacen"):
            out.append(dict(it, src=it["ruta"], origen="almacen"))
            continue
        top = rel.split("\\")
        if it.get("generado") or (len(top) > 2 and top[0].lower() == "juegos" and top[1] in RAICES):
            continue
        if rel.lower().startswith("juegos\\") and any(es_de(rel, c) for c in MIGRAR):
            if os.path.basename(rel).lower() == "leeme.txt":
                continue
            dst = os.path.join(ALMACEN, rel)
            migrar.append({"origen": it["ruta"], "destino": dst, "rel": rel})
            out.append(dict(it, src=dst, origen="migrar"))
            continue
        if rel.lower().startswith("juegos\\"):
            out.append(dict(it, src=it["ruta"], origen="queda"))
    return out, migrar


def detecciones(inv, cat):
    """Lo que el inventario detecta como juego instalado (el universo de L1-01)."""
    nos = cat["no_son_juegos"]
    muertos = ps3_muertos(inv)
    out = []
    for it in inv["items"]:
        c = it["clase"]
        if c == "carpeta":
            if any(re.search(p, it["nombre"], re.I) for p in nos["carpeta"]):
                continue
        elif c == "steam":
            if any(re.search(p, it.get("appid", ""), re.I) for p in nos["steam"]):
                continue
        elif c == "ps3":
            if any(re.search(p, it.get("id") or "", re.I) for p in nos["ps3"]):
                continue
            if (it.get("categoria") or "") not in ("GD", "HG", "DISC", "DG") or it.get("id") in muertos:
                continue
        elif c not in ("rom", "iso", "iso3", "epic"):
            continue
        out.append(it)
    return out


def ps3_muertos(inv):
    """Los ID de PS3 que un RPCS3 nombra y no se pueden arrancar: la carpeta o el ISO de games.yml no esta y en
    dev_hdd0 queda, a lo sumo, la actualizacion (GD). 2026-12-26: los tres God of War borrados de la PC el 14/12
    seguian en el indice, porque el acceso apunta a rpcs3.exe, que existe."""
    discos, digitales = {}, set()
    for it in inv["items"]:
        if it["clase"] == "ps3" and it.get("categoria") == "DISC":
            discos[it["id"]] = discos.get(it["id"], False) or it.get("existe") is not False
        elif it["clase"] == "ps3" and it.get("categoria") in ("HG", "DG"):
            digitales.add(it["id"])
    return {i for i, vivo in discos.items() if not vivo and i not in digitales}


def marcar_muertos(inv):
    """destino_ok = False para el acceso cuyo programa existe y lo que abre no: un juego de PS3 borrado, el archivo que
    nombra en los argumentos, un juego de Steam desinstalado."""
    ps3, steam = ps3_muertos(inv), {it["appid"] for it in inv["items"] if it["clase"] == "steam"}
    for it in inv["items"]:
        if it["clase"] != "acceso":
            continue
        m = re.search(r"RPCS3_GAMEID%:(\w{4}\d{5})", it.get("args") or "")
        s = re.match(r"steam://rungameid/(\d{1,9})$", it.get("destino") or "")
        if (m and m[1] in ps3) or it.get("falta") or (s and s[1] not in steam):
            it["destino_ok"] = False
    return ps3


def coincide(regla, it):
    if regla["clase"] != it["clase"]:
        return False
    if "appid" in regla:
        return bool(re.search(regla["appid"], it.get("appid", ""), re.I))
    if "id" in regla:
        return bool(re.search(regla["id"], it.get("id") or "", re.I))
    if "titulo" in regla:
        return bool(re.search(regla["titulo"], it.get("nombre") or "", re.I))
    return bool(re.search(regla["nombre"], it.get("nombre") or "", re.I))


def clave(a):
    d = (a.get("destino") or "").strip().lower()
    return (d, (a.get("args") or "").strip()) if d else ("src", a["src"].lower())


def lanzadores_de(j, dets, accesos, usados, inv):
    out, claves = [], set()

    def agregar(l, k):
        if k in claves:
            return
        claves.add(k)
        out.append(l)

    reglas = j.get("lanzadores")
    if reglas is None:
        reglas = [{"auto": True}]
    hay_acceso = False
    for r in reglas:
        if r.get("solo") not in (None, inv["maquina"]):
            continue
        if "acceso" in r or "texto" in r:
            clase = "texto" if "texto" in r else "acceso"
            if r.get("si_no_hay") and out:
                # ya hay con que abrirlo: el acceso viejo queda en el almacen, sin contar como "sin lugar"
                usados.update(id(a) for a in accesos if a["clase"] == clase and re.search(r.get("acceso") or r.get("texto"), a["nombre"], re.I))
                continue
            ms = [a for a in accesos if a["clase"] == clase and re.search(r.get("acceso") or r.get("texto"), a["nombre"], re.I)
                  and id(a) not in usados]
            if r.get("uno"):
                ms = ms[:1]
            for a in ms:
                usados.add(id(a))
                if a.get("destino_ok") is False:
                    # el juego se desinstalo: su acceso queda en el almacen, pero no se copia al indice
                    continue
                nombre =r.get("nombre") if (r.get("nombre") and len(ms) == 1) else a["nombre"]
                agregar({"tipo": "copiar" if clase == "acceso" else "texto-copiar", "src": a["src"], "ext": a["ext"],
                         "nombre": nombre, "destino_orig": a.get("destino") or "", "sub": r.get("sub"),
                         "icono": r.get("icono")}, clave(a))
                hay_acceso = hay_acceso or clase == "acceso"
        elif "iso" in r:
            if r.get("si_no_hay") and hay_acceso:
                continue
            for d in dets:
                if d["clase"] == "iso" and re.search(r["iso"], d["ruta"], re.I):
                    agregar({"tipo": "lnk", "destino": PCSX2, "args": f'-fullscreen -- "{d["ruta"]}"',
                             "dir": os.path.dirname(PCSX2), "nombre": r.get("nombre") or j["nombre"], "ext": ".lnk"},
                            (PCSX2.lower(), d["ruta"].lower()))
        elif "exe" in r:
            if r.get("si_no_hay") and hay_acceso:
                continue
            for d in dets:
                if d["clase"] != "carpeta":
                    continue
                for e in d.get("exes") or []:
                    if re.search(r["exe"], e, re.I):
                        p = os.path.join(d["ruta"], e)
                        agregar({"tipo": "lnk", "destino": p, "args": "", "dir": os.path.dirname(p),
                                 "nombre": r.get("nombre") or j["nombre"], "ext": ".lnk"}, (p.lower(), ""))
                        break
        elif "iso3" in r:
            if r.get("si_no_hay") and hay_acceso:
                continue
            for d in dets:
                if d["clase"] == "iso3" and re.search(r["iso3"], d["nombre"], re.I):
                    agregar({"tipo": "lnk", "destino": RPCS3, "args": f'--no-gui "{d["ruta"]}"', "dir": os.path.dirname(RPCS3),
                             "nombre": r.get("nombre") or j["nombre"], "ext": ".lnk"}, (RPCS3.lower(), d["ruta"].lower()))
        elif "ps3" in r:
            if r.get("si_no_hay") and hay_acceso:
                continue
            vistos = set()
            for d in dets:
                if d["clase"] == "ps3" and d.get("categoria") in ("HG", "GD", "DG", "DISC") and d["id"] not in vistos \
                        and re.search(r["ps3"], f"{d['id']} {d.get('nombre') or ''}", re.I):
                    vistos.add(d["id"])
                    exe = os.path.join(d["rpcs3"], "rpcs3.exe")
                    agregar({"tipo": "lnk", "destino": exe, "args": f'--no-gui "%RPCS3_GAMEID%:{d["id"]}"', "dir": d["rpcs3"],
                             "nombre": r.get("nombre") or j["nombre"], "ext": ".lnk"}, (exe.lower(), d["id"]))
        elif "programa" in r:
            if isinstance(r.get("sub"), dict):
                r = dict(r, sub=r["sub"][inv["maquina"]])      # la carpeta de cada maquina (Friv no es igual en las dos)
            if r.get("si_no_hay_nombre") and any(l["nombre"] == r["si_no_hay_nombre"] for l in out):
                continue
            agregar({"tipo": "lnk", "destino": r["programa"], "args": r.get("args", ""), "dir": r.get("dir", ""),
                     "nombre": r["nombre"], "ext": ".lnk", "opcional": r.get("opcional", True), "sub": r.get("sub"), "icono": r.get("icono")},
                    (r["programa"].lower(), r.get("args", "")))
        elif "flashpoint_lista" in r:
            # Friv 2010: un acceso por juego de la lista (scripts/era-flash.json), que lo abre por CLIFp (lo baja si
            # falta); el icono es el logo del juego en Flashpoint (era-flash.py iconos), si esta en la maquina
            # 2026-12-26: cada maquina puede tener su lista (Fran, 2026-12-24: la limpieza de Friv, "Dejalo en la note")
            archivo = r["flashpoint_lista"]
            if isinstance(archivo, dict):
                archivo = archivo[inv["maquina"]]
            lista = json.load(open(os.path.join(AQUI, archivo), encoding="utf-8"))
            for g in lista["juegos"]:
                if inv.get("maquina") not in ("note", "pc"):
                    raise SystemExit(f"maquina sin traducir: {inv.get('maquina')} (el 'solo' de la lista dice note o pc)")
                if g.get("solo") and g["solo"] != inv["maquina"]:
                    continue
                # una version alternativa (premium, trucos, castellano) se abre por el id de su app adicional
                # "puesto": los mas jugados de cada carpeta llevan numero adelante para verse primero (Fran, 2026-12-24);
                # "tambien": {grupo: puesto}, ademas van repetidos en esas carpetas (los mas jugados, los stickman)
                lugares = [(g["grupo"], g.get("puesto"), "")] + [(k, p, "|" + k) for k, p in g.get("tambien", {}).items()]
                for grupo, puesto, marca in lugares:
                    agregar({"tipo": "lnk", "destino": r["clifp"], "args": f'play -f -i {g.get("app") or g["id"]}', "dir": os.path.dirname(r["clifp"]),
                             "nombre": (f"{puesto:02d} - " if puesto else "") + g["nombre"], "ext": ".lnk", "opcional": True, "sub": lista["grupos"][grupo],
                             "icono": os.path.join(ICONOS, "fp-" + g["id"] + ".ico")}, (r["clifp"].lower(), (g.get("app") or g["id"]) + marca))
            for g in lista.get("enlaces", []):
                # lo que Flashpoint no tiene y sigue en la pagina oficial: un acceso a la web (2026-12-24)
                for grupo, puesto in [(g["grupo"], g.get("puesto"))] + list(g.get("tambien", {}).items()):
                    agregar({"tipo": "url", "url": g["url"], "nombre": (f"{puesto:02d} - " if puesto else "") + g["nombre"], "ext": ".url",
                             "opcional": True, "sub": lista["grupos"][grupo], "icono": os.path.join(ICONOS, g["icono"] + ".ico")},
                            (g["url"], grupo))
        elif "carpeta" in r:
            agregar({"tipo": "carpeta", "destino": r["carpeta"], "nombre": r["nombre"], "ext": ".lnk", "opcional": True},
                    (r["carpeta"].lower(), "carpeta"))
        elif r.get("auto"):
            for d in dets:
                if d["clase"] == "steam":
                    url = f"steam://rungameid/{d['appid']}"
                    viejo = [a for a in accesos if (a.get("destino") or "").strip() == url]
                    if viejo:
                        usados.update(id(a) for a in viejo)
                        a = viejo[0]
                        agregar({"tipo": "copiar", "src": a["src"], "ext": a["ext"], "nombre": j["nombre"]}, (url, ""))
                    else:
                        agregar({"tipo": "url", "url": url, "nombre": j["nombre"], "ext": ".url"}, (url, ""))
                elif d["clase"] == "iso":
                    agregar({"tipo": "lnk", "destino": PCSX2, "args": f'-fullscreen -- "{d["ruta"]}"',
                             "dir": os.path.dirname(PCSX2), "nombre": j["nombre"], "ext": ".lnk"}, (PCSX2.lower(), d["ruta"].lower()))
    if j.get("carpeta_propia"):
        out = [{"tipo": "carpeta", "destino": os.path.join(inv["escritorio"], "Juegos", j["carpeta_propia"]),
                "nombre": j["nombre"], "ext": ".lnk"}]
    return out


def texto_de_a_dos(j, cat):
    d = dict(j["de_a_dos"])
    if "plantilla" in d:
        base = cat["plantillas"][d["plantilla"]]
        d = dict(base, **{k: v for k, v in d.items() if k != "plantilla"})
    lineas = [f"{j['nombre']} — de a dos", "", f"Cómo: {d['forma']}", f"Estado: {d['estado']}"]
    if d.get("nota"):
        lineas.append(f"Nota: {d['nota']}")
    lineas += ["", "Paso a paso:"] + [f"{i}. {p}" for i, p in enumerate(d["pasos"], 1)]
    return "\r\n".join(lineas) + "\r\n", d


def plan(maquina, cat, inv):
    # el inventario trae el nombre de Windows (MSI, PCFRAN) y las listas dicen note o pc: comparados tal cual, los
    # Fireboy 1 a 4 ("solo": "note") no aparecieron nunca en la note (2026-12-03 a 2026-12-24)
    inv = dict(inv, maquina=maquina)
    ps3_mal = marcar_muertos(inv)
    accesos, migrar = accesos_de(inv)
    dets = detecciones(inv, cat)
    juegos_det = {}          # id -> detecciones
    sin_catalogar = []
    for d in dets:
        j = next((j for j in cat["juegos"] if any(coincide(r, d) for r in j.get("detectar", []))), None)
        if j is None:
            sin_catalogar.append(d)
        else:
            juegos_det.setdefault(j["id"], []).append(d)
    # los que se detectan solo por un acceso (no cuentan para L1-01, pero entran al indice)
    for j in cat["juegos"]:
        for r in j.get("detectar", []):
            if r["clase"] == "acceso" and any(re.search(r["nombre"], a["nombre"], re.I) for a in accesos if a["clase"] == "acceso"):
                juegos_det.setdefault(j["id"], [])
    # los que se detectan solo por accesos muertos (el destino no existe en la maquina): desinstalados, se informan
    desinstalados = []
    for j in cat["juegos"]:
        if j["id"] in juegos_det and not juegos_det[j["id"]]:
            vivos = [a for a in accesos if a["clase"] == "acceso" and a.get("destino_ok") is not False
                     and any(r["clase"] == "acceso" and re.search(r["nombre"], a["nombre"], re.I) for r in j.get("detectar", []))]
            if not vivos:
                desinstalados.append(j["nombre"])
    usados, items, presentes, sin_lanzador = set(), [], [], []
    ejes = cat["ejes"]
    J = "Juegos"

    def item(dest, l, juego):
        items.append(dict(l, dest=os.path.join(J, dest), juego=juego))

    for j in cat["juegos"]:
        if j["id"] not in juegos_det:
            continue
        if j["nombre"] in desinstalados:
            lanzadores_de(j, [], accesos, usados, inv)   # marca sus accesos muertos como usados (no son "sin lugar")
            continue
        ls = lanzadores_de(j, juegos_det[j["id"]], accesos, usados, inv)
        lanz = [l for l in ls if l["tipo"] != "texto-copiar"]
        if not lanz:
            sin_lanzador.append(j["nombre"])
            continue
        presentes.append(j)
        n = nombre_ok(j["nombre"])
        discos = [d for d in juegos_det[j["id"]] if d["clase"] == "ps3" and d.get("categoria") == "DISC"]
        if discos and all(d.get("usb") for d in discos) and "(disco USB)" not in n:
            n += " (disco USB)"      # sin enchufarlo, el doble clic no abre nada: que lo diga el nombre
        # el icono del juego (iconos.py) va en los accesos que arrancan un emulador: el del emulador no dice nada
        ico = os.path.join(ICONOS, j["id"] + ".ico")
        for l in ls:
            objetivo = l.get("destino") or l.get("destino_orig") or ""
            if l["tipo"] != "texto-copiar" and not l.get("icono") and (EMULADORES.search(objetivo) or not objetivo or l["tipo"] == "carpeta"):
                l["icono"] = ico
        sistema = j.get("sistema")
        carpeta = CARPETA_SISTEMA.get(sistema)
        en_red = [l for l in lanz if EN_RED.search(l["nombre"])]
        locales = [l for l in lanz if l not in en_red]
        # el acceso principal: el que se usa en la clasificacion (los dos en esta maquina, si hay)
        ref = next((l for l in locales if re.search(r"los dos en esta maquina", l["nombre"], re.I)), (locales or lanz)[0])
        ref = dict(ref, nombre=n)
        carpeta_dest = CARPETA_DESTACADO.get(j["id"], n)     # la puerta de un destacado (Friv, Minecraft)
        if j.get("carpeta_propia") or j.get("destacado"):
            dest_carpeta = j.get("carpeta_propia") or carpeta_dest
            ref = {"tipo": "carpeta", "destino": os.path.join(inv["escritorio"], J, dest_carpeta), "ext": ".lnk",
                   "icono": lanz[0].get("icono") if j.get("carpeta_propia") else
                   j.get("icono_carpeta", "%LOCALAPPDATA%\\Programs\\PrismLauncher\\prismlauncher.exe"), "nombre": n}
        if j.get("destacado"):
            # Minecraft: su carpeta con todo, ordenado en subcarpetas (Servidores, Otros launchers)
            for l in ls:
                item(os.path.join(carpeta_dest, l.get("sub") or "", nombre_ok(l["nombre"]) + l["ext"]), l, j["id"])
            if j.get("de_a_dos"):
                item(os.path.join(carpeta_dest, "Cómo jugar de a dos.txt"), {"tipo": "texto", "texto": texto_de_a_dos(j, cat)[0]}, j["id"])
            if j.get("leeme"):
                # un texto del repo copiado a la carpeta (Friv 2010: el inventario de lo que hay y lo que falta)
                fuente = j["leeme"]["fuente"]
                fuente = fuente[maquina] if isinstance(fuente, dict) else fuente
                t = open(os.path.join(PROY, fuente), encoding="utf-8").read().replace("\n", "\r\n")
                item(os.path.join(carpeta_dest, j["leeme"]["nombre"]), {"tipo": "texto", "texto": t}, j["id"])
        elif j.get("carpeta_propia"):
            if carpeta:
                item(os.path.join(carpeta, n + ".lnk"), ref, j["id"])
        elif carpeta is None:
            # juego de PC: en su puerta «01 - Juegos de PC» (uno por acceso; si es uno solo, con el nombre del juego).
            # Hasta el 2026-12-12 iban sueltos en la raiz de Juegos\, mezclados con las carpetas.
            # Los que llevan "sub" (las otras versiones del GTA VI) van en su subcarpeta, y no le cambian el nombre al bueno.
            directos = [l for l in lanz if not l.get("sub")]
            for l in lanz:
                nom = n if len(directos) == 1 and l is directos[0] else nombre_ok(l["nombre"])
                item(os.path.join(PC_CARPETA, l.get("sub") or "", nom + l["ext"]), l, j["id"])
        else:
            # juego de consola: en su carpeta; las formas en red, aparte
            for l in locales:
                nom = n if len(locales) == 1 else nombre_ok(l["nombre"])
                item(os.path.join(carpeta, nom + l["ext"]), l, j["id"])
            for l in en_red:
                item(os.path.join(carpeta, "Jugar en red (cada uno en su pantalla)", nombre_ok(l["nombre"]) + l["ext"]), l, j["id"])
            for l in ls:
                if l["tipo"] == "texto-copiar":
                    item(os.path.join(carpeta, nombre_ok(l["nombre"]) + l["ext"]), l, j["id"])
        de_a_dos = bool(MODOS_DE_A_DOS & set(j["modo"]))
        if de_a_dos and j.get("de_a_dos"):
            txt, _ = texto_de_a_dos(j, cat)
            base = os.path.join(DE_A_DOS, n)     # 2026-12-12: la forma de buscar de las juntadas, como puerta propia
            if j.get("carpeta_propia") or j.get("destacado"):
                item(os.path.join(base, n + ".lnk"), ref, j["id"])
            else:
                for l in ls:
                    item(os.path.join(base, nombre_ok(l["nombre"]) + l["ext"]), l, j["id"])
            item(os.path.join(base, "Como jugar de a dos.txt"), {"tipo": "texto", "texto": txt}, j["id"])
        for eje, raiz, valores in (("modo", "Por modo", j["modo"]), ("tipo", "Por tipo", j["tipo"]), ("version", "Por version", [j["version"]])):
            for v in valores:
                item(os.path.join(CLASIF, raiz, ejes[eje][v], n + ref["ext"]), ref, j["id"])
    # herramientas (no son juegos): a su carpeta, sin regenerarla
    for h in cat.get("herramientas", []):
        for a in accesos:
            if a["clase"] == "acceso" and re.search(h["acceso"], a["nombre"], re.I) and id(a) not in usados:
                usados.add(id(a))
                if h.get("solo") in (None, maquina):
                    item(os.path.join(h["carpeta"], h["nombre"] + a["ext"]), {"tipo": "copiar", "src": a["src"], "ext": a["ext"]}, "herramienta")
    # las tiendas y los emuladores (2026-12-26): opcionales, cada maquina muestra los que tiene
    for h in cat.get("tiendas_y_emuladores", []):
        item(os.path.join(TIENDAS, h["nombre"] + ".lnk"),
             {"tipo": "lnk", "destino": h["programa"], "args": h.get("args", ""), "dir": h.get("dir", ""), "ext": ".lnk", "opcional": True}, "tienda")
    # un acceso guardado que no abre nada y es de un juego del catalogo: desinstalado, no "sin lugar"
    for j in cat["juegos"]:
        ids = [r["appid"] for r in j.get("detectar", []) if "appid" in r]
        for a in accesos:
            s = re.match(r"steam://rungameid/(\d+)$", a.get("destino") or "")
            if s and id(a) not in usados and a.get("destino_ok") is False and any(re.search(x, s[1]) for x in ids):
                usados.add(id(a))
                desinstalados.append(j["nombre"])
        # y lo mismo con uno de PS3 (el RPCS3 esta, el juego no)
        reglas = [r["acceso"] for r in j.get("lanzadores") or [] if "acceso" in r]
        for a in accesos:
            if a["clase"] == "acceso" and id(a) not in usados and a.get("destino_ok") is False and any(re.search(x, a["nombre"], re.I) for x in reglas):
                usados.add(id(a))
                desinstalados.append(j["nombre"])
    desinstalados = sorted(set(desinstalados))
    sin_lugar = [a for a in accesos if a["origen"] in ("almacen", "migrar") and id(a) not in usados]
    destacadas = [CARPETA_DESTACADO.get(j["id"], nombre_ok(j["nombre"])) for j in presentes if j.get("destacado")]
    # una carpeta de consola existe solo si esa maquina tiene juegos de esa consola (la note no tiene Android)
    con_algo = {it["dest"].split("\\")[1] for it in items if it["dest"].count("\\") >= 2}
    raices = [r for r in RAICES + destacadas if r in con_algo]
    return {"maquina": maquina, "escritorio": inv["escritorio"], "items": items, "migrar": migrar,
            "raices": raices, "viejas": RAICES_VIEJAS + [r for r in RAICES if r not in raices],
            "presentes": [j["id"] for j in presentes],
            "sin_catalogar": [f"{d['clase']}: {d.get('nombre')} ({d.get('id') or d.get('appid') or os.path.basename(d['ruta'])})" for d in sin_catalogar],
            "sin_lanzador": sin_lanzador, "ps3_mal": sorted(ps3_mal),
            "steam": sorted(it["appid"] for it in inv["items"] if it["clase"] == "steam"),
            "desinstalados": desinstalados,
            "sin_lugar": [a.get("rel") or a["ruta"] for a in sin_lugar]}


def chequear_catalogo(cat):
    """L2-CAT-01: entre 1 y 3 modos y entre 1 y 2 tipos, valores del glosario; de a dos con 1-5 pasos (L1-07)."""
    malos = []
    ids = set()
    for j in cat["juegos"]:
        if j["id"] in ids:
            malos.append(f"{j['id']}: id repetido")
        ids.add(j["id"])
        if not 1 <= len(j["modo"]) <= 3 or any(m not in cat["ejes"]["modo"] for m in j["modo"]):
            malos.append(f"{j['nombre']}: modo {j['modo']}")
        if not 1 <= len(j["tipo"]) <= 2 or any(t not in cat["ejes"]["tipo"] for t in j["tipo"]):
            malos.append(f"{j['nombre']}: tipo {j['tipo']}")
        if j["version"] not in cat["ejes"]["version"]:
            malos.append(f"{j['nombre']}: version {j['version']}")
        if MODOS_DE_A_DOS & set(j["modo"]):
            if not j.get("de_a_dos"):
                malos.append(f"{j['nombre']}: es de a dos y no dice como (L1-07)")
            else:
                _, d = texto_de_a_dos(j, cat)
                if not 1 <= len(d["pasos"]) <= 5 or d["estado"] not in ("probado", "probable", "sin probar"):
                    malos.append(f"{j['nombre']}: pasos {len(d['pasos'])} o estado '{d['estado']}'")
    return malos


# ---------------------------------------------------------------- aplicar
APLICAR = r'''
$ErrorActionPreference = 'Continue'
$plan = [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String('@@PLAN@@')) | ConvertFrom-Json
$escr = $plan.escritorio
$juegos = Join-Path $escr 'Juegos'
$res = [ordered]@{ migrados = 0; creados = 0; vistas = 0; omitidos = @(); errores = @(); planilla = @() }
# 1. el indice viejo al almacen de lanzadores (L2-GEN-03, L2-GEN-04)
foreach ($m in $plan.migrar) {
    if (-not (Test-Path -LiteralPath $m.origen)) { continue }
    New-Item -ItemType Directory -Force (Split-Path $m.destino) | Out-Null
    $dst = $m.destino
    if (Test-Path -LiteralPath $dst) { $dst = [IO.Path]::ChangeExtension($dst, $null).TrimEnd('.') + ' (2)' + [IO.Path]::GetExtension($m.destino) }
    try { Move-Item -LiteralPath $m.origen -Destination $dst -ErrorAction Stop; $res.migrados++; $res.planilla += [ordered]@{ origen = $m.origen; destino = $dst } }
    catch { $res.errores += "migrar $($m.origen): $($_.Exception.Message)" }
}
foreach ($c in @('Juegos de a dos', 'Sega - los dos en la PC', 'Juegos de PC\Accesos', 'Minecraft')) {
    $p = Join-Path $juegos $c
    if ((Test-Path $p) -and -not (Test-Path (Join-Path $p '@@MARCA@@'))) {
        Get-ChildItem $p -Recurse -Directory | Sort-Object { $_.FullName.Length } -Descending | Where-Object { -not (Get-ChildItem $_.FullName -Force) } | Remove-Item
        if (-not (Get-ChildItem $p -Force)) { Remove-Item $p }
    }
}
# 2. lo generado antes se regenera (solo carpetas con la marca; solo accesos y textos). Las carpetas de la forma
#    vieja del indice (1 - Todos ... 5 - Por version) se vacian y se sacan; los sueltos de Juegos\ que genero el
#    indice estan en el manifiesto y se rehacen.
foreach ($r in $plan.viejas) {
    $p = Join-Path $juegos $r
    if (-not (Test-Path (Join-Path $p '@@MARCA@@'))) { continue }
    Get-ChildItem $p -Recurse -File -Force -Include *.lnk, *.url, *.txt, '@@MARCA@@', desktop.ini | Remove-Item -Force
    # (-Force: las carpetas del indice son de solo lectura para que Explorer lea su desktop.ini; sin -Force no se borran)
    Get-ChildItem $p -Recurse -Directory | Sort-Object { $_.FullName.Length } -Descending | Where-Object { -not (Get-ChildItem $_.FullName -Force) } | Remove-Item -Force
    if (-not (Get-ChildItem $p -Force)) { Remove-Item $p -Force } else { $res.errores += "quedo algo que no genero el indice en '$r': no se borra" }
}
$man = '@@MANIFIESTO@@'
if (Test-Path $man) { foreach ($n in Get-Content $man -Encoding UTF8) { $f = Join-Path $juegos $n; if ($n -and (Test-Path -LiteralPath $f)) { Remove-Item -LiteralPath $f -Force } } }
$raizNueva = @()
foreach ($r in $plan.raices) {
    $p = Join-Path $juegos $r
    if (-not (Test-Path $p)) { continue }
    if (-not (Test-Path (Join-Path $p '@@MARCA@@'))) { $res.errores += "la carpeta '$r' existe y no la genero el indice: no se toca"; continue }
    Get-ChildItem $p -Recurse -File -Force -Include *.lnk, *.url, *.txt, desktop.ini | Where-Object { $_.Name -ne '@@MARCA@@' } | Remove-Item -Force
    Get-ChildItem $p -Recurse -Directory | Sort-Object { $_.FullName.Length } -Descending | Where-Object { -not (Get-ChildItem $_.FullName -Force) } | Remove-Item -Force
}
foreach ($r in $plan.raices) {
    $p = Join-Path $juegos $r
    if ((Test-Path $p) -and -not (Test-Path (Join-Path $p '@@MARCA@@'))) { continue }
    New-Item -ItemType Directory -Force $p | Out-Null
    $mk = Join-Path $p '@@MARCA@@'
    if (-not (Test-Path $mk)) { Set-Content -LiteralPath $mk -Value 'Carpeta generada por juegos-casa/scripts/indice.py: se regenera sola.' ; (Get-Item $mk -Force).Attributes = 'Hidden' }
}
# 3. el indice nuevo
$ws = New-Object -ComObject WScript.Shell
# 2026-12-26: el icono de cada juego de PC, sacado del .exe a un archivo propio (256 px). Apuntando al .exe, Explorer
# se quedaba con la hoja en blanco que guardo mientras el indice se reescribia, y no la soltaba.
Add-Type -AssemblyName System.Drawing
Add-Type -TypeDefinition 'using System; using System.Runtime.InteropServices; public static class Ico { [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern uint PrivateExtractIcons(string f, int i, int w, int h, IntPtr[] p, uint[] id, uint n, uint fl); [DllImport("user32.dll")] public static extern bool DestroyIcon(IntPtr h); }'
$icosPropios = @{}
function Get-IconoPropio($origen) {
    # C:\Games\X\y.exe -> C:\Games\_indice\iconos\exe-x-y.ico; vacio si no se pudo (queda el del programa)
    if ($icosPropios.ContainsKey($origen)) { return $icosPropios[$origen] }
    $r = 'C:\Games\_indice\iconos\exe-' + ((Split-Path (Split-Path $origen) -Leaf) + '-' + [IO.Path]::GetFileNameWithoutExtension($origen) -replace '[^A-Za-z0-9]+', '-').ToLower() + '.ico'
    if (-not (Test-Path -LiteralPath $r)) {
        $h = New-Object IntPtr[] 1; $q = New-Object 'uint32[]' 1
        if ([Ico]::PrivateExtractIcons($origen, 0, 256, 256, $h, $q, 1, 0) -ne 1 -or $h[0] -eq [IntPtr]::Zero) { $icosPropios[$origen] = ''; return '' }
        $m = New-Object IO.MemoryStream; $b = [Drawing.Icon]::FromHandle($h[0]).ToBitmap(); $b.Save($m, [Drawing.Imaging.ImageFormat]::Png); $b.Dispose(); [void][Ico]::DestroyIcon($h[0])
        $d = $m.ToArray()
        [IO.File]::WriteAllBytes($r, [byte[]](0, 0, 1, 0, 1, 0, 0, 0, 0, 0, 1, 0, 32, 0) + [BitConverter]::GetBytes([int]$d.Length) + [BitConverter]::GetBytes([int]22) + $d)
    }
    $icosPropios[$origen] = $r; return $r
}
foreach ($it in $plan.items) {
    $dst = Join-Path $escr $it.dest
    $raiz = ($it.dest -split '\\')[1]
    if (($plan.raices -contains $raiz) -and -not (Test-Path (Join-Path (Join-Path $juegos $raiz) '@@MARCA@@'))) { continue }
    New-Item -ItemType Directory -Force (Split-Path $dst) | Out-Null
    # 2026-12-12: WScript.Shell no guarda un .lnk cuyo nombre tiene letras fuera de Latin-1 (chino, coreano: 11 del
    # megapack de Friv). Se guarda con un nombre ASCII y se renombra al final, que .NET si hace.
    $real = $dst
    if ($dst -match '[^\u0000-ÿ]') { $dst = Join-Path (Split-Path $real) ('_tmp_' + [guid]::NewGuid().ToString('N') + [IO.Path]::GetExtension($real)) }
    $omitido = $false
    try {
        switch ($it.tipo) {
            'copiar' { if (-not (Test-Path -LiteralPath $it.src)) { throw "falta el original $($it.src)" }; Copy-Item -LiteralPath $it.src -Destination $dst -Force }
            'texto-copiar' { Copy-Item -LiteralPath $it.src -Destination $dst -Force }
            'url' { Set-Content -LiteralPath $dst -Value @('[InternetShortcut]', "URL=$($it.url)") -Encoding ascii }
            'texto' { [IO.File]::WriteAllText($dst, $it.texto, (New-Object Text.UTF8Encoding $true)) }
            'lnk' {
                $t = [Environment]::ExpandEnvironmentVariables($it.destino)
                if (-not (Test-Path -LiteralPath $t)) { if ($it.opcional) { $res.omitidos += $it.dest; $omitido = $true; break }; throw "no existe $t" }
                $l = $ws.CreateShortcut($dst); $l.TargetPath = $t; $l.Arguments = $it.args
                $l.WorkingDirectory = $(if ($it.dir) { $it.dir } else { Split-Path $t }); $l.IconLocation = "$t,0"; $l.Save()
            }
            'carpeta' {
                if (-not (Test-Path -LiteralPath $it.destino)) { if ($it.opcional) { $res.omitidos += $it.dest; $omitido = $true; break }; throw "no existe $($it.destino)" }
                $l = $ws.CreateShortcut($dst); $l.TargetPath = $it.destino; $l.Save()
            }
        }
        # (un 'continue' adentro de un switch de PowerShell solo sale del switch: por eso la bandera)
        if ($omitido) { continue }
        # el icono del juego (iconos.py), si esta en esta maquina
        if ($it.icono -and $it.tipo -ne 'texto' -and $it.tipo -ne 'texto-copiar') {
            $ic = [Environment]::ExpandEnvironmentVariables($it.icono)
            if (Test-Path -LiteralPath $ic) {
                if ($dst -like '*.lnk') { $l = $ws.CreateShortcut($dst); $l.IconLocation = "$ic,0"; $l.Save() }
                elseif ($dst -like '*.url') { $u = @(Get-Content -LiteralPath $dst | Where-Object { $_ -notmatch '^Icon(File|Index)=' }); $u += "IconFile=$ic"; $u += 'IconIndex=0'; Set-Content -LiteralPath $dst -Value $u -Encoding ascii }
            }
        }
        elseif ($dst -like '*.url' -and $it.src) {
            # el de Steam, tambien copiado a un archivo propio
            $u = @(Get-Content -LiteralPath $dst); $f = ($u -match '^IconFile=')[0] -replace '^IconFile=', ''
            if ($f -like '*.ico' -and (Test-Path -LiteralPath $f)) { $r = 'C:\Games\_indice\iconos\steam-' + (Split-Path $f -Leaf); Copy-Item -LiteralPath $f $r -Force; Set-Content -LiteralPath $dst -Encoding ascii -Value ($u -replace '^IconFile=.*', "IconFile=$r") }
        }
        elseif ($dst -like '*.lnk' -and $it.tipo -ne 'carpeta' -and $raiz -notlike '06*') {
            $l = $ws.CreateShortcut($dst); $deDonde = ($l.IconLocation -replace ',-?\d+$', ''); if (-not $deDonde) { $deDonde = $l.TargetPath }
            if ($deDonde -like '*.exe' -and $deDonde -notlike "$env:WINDIR\*" -and (Test-Path -LiteralPath $deDonde)) { $ic = Get-IconoPropio $deDonde; if ($ic) { $l.IconLocation = "$ic,0"; $l.Save() } }
        }
        if ($real -ne $dst) { Move-Item -LiteralPath $dst -Destination $real -Force; $dst = $real }
        if ($it.raiz) { $raizNueva += (Split-Path $dst -Leaf) }
        $res.creados++
    } catch { $res.errores += "$($it.dest): $($_.Exception.Message)" }
}
# 4. cada carpeta del indice abre en iconos grandes, para que se vean las caratulas: un desktop.ini con la
#    plantilla Imagenes (medido 2026-11-25 en la note: sin el, Detalles; con el, iconos grandes, aun en una
#    carpeta ya abierta). Explorer solo lo lee si la carpeta es de solo lectura. Uno ajeno no se pisa.
$vista = "; juegos-casa indice.py: abre en iconos grandes`r`n[ViewState]`r`nMode=`r`nVid=`r`nFolderType=Pictures`r`n"
$dirs = @(Get-Item -LiteralPath $juegos)
foreach ($r in $plan.raices) {
    $p = Join-Path $juegos $r
    if (Test-Path (Join-Path $p '@@MARCA@@')) { $dirs += Get-Item -LiteralPath $p; $dirs += @(Get-ChildItem -LiteralPath $p -Recurse -Directory) }
}
foreach ($d in $dirs) {
    $ini = Join-Path $d.FullName 'desktop.ini'
    try {
        if (Test-Path -LiteralPath $ini) {
            if ((Get-Content -LiteralPath $ini -Raw -Force) -notmatch 'juegos-casa indice\.py') { continue }
            (Get-Item -LiteralPath $ini -Force).Attributes = 'Normal'
        }
        # 2026-12-26: Juegos y sus puertas llevan su icono (iconos-carpetas.py), si esta en esta maquina
        $k = if ($d.FullName -eq $juegos) { 'juegos' } elseif ((Split-Path $d.FullName) -eq $juegos) { $d.Name.Substring(0, 2) } else { '' }
        $ic = "C:\Games\_indice\iconos\carpeta-$k.ico"
        $conIcono = if ($k -and (Test-Path -LiteralPath $ic)) { "[.ShellClassInfo]`r`nIconResource=$ic,0`r`n" } else { '' }
        [IO.File]::WriteAllText($ini, $vista + $conIcono, (New-Object Text.UnicodeEncoding $false, $true))
        (Get-Item -LiteralPath $ini -Force).Attributes = 'Hidden, System'
        $d.Attributes = $d.Attributes -bor [IO.FileAttributes]::ReadOnly
        $res.vistas++
    } catch { $res.errores += "vista de $($d.FullName): $($_.Exception.Message)" }
}
New-Item -ItemType Directory -Force (Split-Path $man) | Out-Null
[IO.File]::WriteAllLines($man, [string[]]$raizNueva, (New-Object Text.UTF8Encoding $false))
$j = $res | ConvertTo-Json -Depth 4 -Compress
$sb = New-Object Text.StringBuilder
foreach ($ch in $j.ToCharArray()) { if ([int]$ch -gt 127) { [void]$sb.AppendFormat('\u{0:x4}', [int]$ch) } else { [void]$sb.Append($ch) } }
$sb.ToString()
'''

LISTAR = r'''
$escr = [Environment]::GetFolderPath('Desktop'); $juegos = Join-Path $escr 'Juegos'
$out = @(); $rotos = @(); $ps3Mal = @(@@PS3MAL@@); $steam = @(@@STEAM@@)
$ws = New-Object -ComObject WScript.Shell
foreach ($r in @('.', @@RAICES@@)) {
    $p = Join-Path $juegos $r
    if (-not (Test-Path $p)) { continue }
    $fs = if ($r -eq '.') { Get-ChildItem "$juegos\*" -File -Include *.lnk, *.url } else { Get-ChildItem $p -Recurse -File -Include *.lnk, *.url, *.txt }
    foreach ($f in $fs) {
        $rel = $f.FullName.Substring($escr.Length + 1); $out += $rel
        if ($f.Extension -eq '.lnk') {
            # (un nombre fuera de Latin-1 WScript no lo lee: da destino vacio. Se lee una copia con nombre ASCII)
            if ($f.Name -match '[^\u0000-ÿ]') { $c = Join-Path $env:TEMP 'indice-leer.lnk'; Copy-Item -LiteralPath $f.FullName $c -Force; $l = $ws.CreateShortcut($c) }
            else { $l = $ws.CreateShortcut($f.FullName) }
            $t = $l.TargetPath
            # L1-03: el acceso apunta a algo que existe (un destino vacio tambien es roto: 2026-11-25 se colaron dos)
            if (-not $t -or -not (Test-Path -LiteralPath $t)) { $rotos += [ordered]@{ rel = $rel; destino = "$t"; unidad = $(if (-not $t) { $true } else { Test-Path (Split-Path -Qualifier $t) }) } }
            else {
                # 2026-12-26: el programa existe; existe lo que abre? (el ISO o script de los argumentos, el juego de PS3)
                foreach ($m in [regex]::Matches($l.Arguments, '\b[A-Za-z]:[\\/](?!/)[^"|<>*?]+?\.(iso|ps1|cmd|bat|exe|vbs|swf|md|zip|gen|bin|smd|dll|cfg)(?=["\s]|$)')) {
                    if (-not (Test-Path -LiteralPath $m.Value)) { $rotos += [ordered]@{ rel = $rel; destino = $m.Value; unidad = (Test-Path ((Split-Path -Qualifier $m.Value) + '\')) }; break }
                }
                if ($l.Arguments -match 'RPCS3_GAMEID%:(\w{4}\d{5})' -and $ps3Mal -contains $matches[1]) { $rotos += [ordered]@{ rel = $rel; destino = "juego de PS3 $($matches[1]), que no esta en el disco"; unidad = $true } }
            }
        }
        elseif ($f.Extension -eq '.url') {
            if ((Get-Content -LiteralPath $f.FullName -Raw) -match 'URL=steam://rungameid/(\d{1,9})\s' -and $steam -notcontains $matches[1]) { $rotos += [ordered]@{ rel = $rel; destino = "juego de Steam $($matches[1]), que no esta instalado"; unidad = $true } }
        }
    }
}
$j = @{ archivos = $out; rotos = $rotos } | ConvertTo-Json -Depth 3 -Compress
$sb = New-Object Text.StringBuilder
foreach ($ch in $j.ToCharArray()) { if ([int]$ch -gt 127) { [void]$sb.AppendFormat('\u{0:x4}', [int]$ch) } else { [void]$sb.Append($ch) } }
$sb.ToString()
'''


def aplicar(maquina, p):
    datos = {"escritorio": p["escritorio"], "items": p["items"], "migrar": p["migrar"], "raices": p["raices"],
             "viejas": p.get("viejas", [])}
    b64 = base64.b64encode(json.dumps(datos, ensure_ascii=False).encode("utf-8")).decode()
    texto = APLICAR.replace("@@PLAN@@", b64).replace("@@MARCA@@", MARCA).replace("@@MANIFIESTO@@", MANIFIESTO)
    res = json_de(correr_ps(maquina, texto, "indice-aplicar.ps1"))
    if res.get("planilla"):
        os.makedirs(DATOS, exist_ok=True)
        f = os.path.join(DATOS, f"planilla-{maquina}-{datetime.datetime.now():%Y-%m-%d-%H%M}.csv")
        with open(f, "w", newline="", encoding="utf-8-sig") as fh:
            w = csv.writer(fh)
            w.writerow(["origen", "destino"])
            for m in res["planilla"]:
                w.writerow([m["origen"], m["destino"]])
        res["planilla_archivo"] = f
    return res


def listar(maquina, p):
    """Lo que hay de verdad en las carpetas del indice, y los accesos que apuntan a algo que no existe."""
    raices = ", ".join("'" + r.replace("'", "''") + "'" for r in p["raices"])
    texto = LISTAR.replace("@@RAICES@@", raices)
    for marca, k in (("@@PS3MAL@@", "ps3_mal"), ("@@STEAM@@", "steam")):
        texto = texto.replace(marca, ", ".join(f"'{x}'" for x in p.get(k, [])))
    r = json_de(correr_ps(maquina, texto, "indice-listar.ps1"))
    rotos = r.get("rotos") or []
    if isinstance(rotos, dict):
        rotos = [rotos]
    return [a.lower() for a in (r["archivos"] or [])], rotos


# ---------------------------------------------------------------- verificar
def verificar(maquina, cat, p, hay=None):
    rojo = []
    rojo += [f"catalogo: {m}" for m in chequear_catalogo(cat)]
    rojo += [f"sin catalogar (L1-01): {s}" for s in p["sin_catalogar"]]
    rojo += [f"sin lanzador: {s}" for s in p["sin_lanzador"]]
    rojo += [f"lanzador viejo sin lugar en el indice: {s}" for s in p["sin_lugar"]]
    rotos = []
    if hay is None:
        hay, rotos = listar(maquina, p)
    hay = set(hay)
    for x in rotos:
        if x.get("unidad"):
            rojo.append(f"acceso roto (L1-03): {x['rel']} -> {x['destino']}")
        else:
            print(f"  aviso: {x['rel']} apunta a un disco que no esta enchufado ({x['destino'][:3]})")
    esperados = {}
    for it in p["items"]:
        if it.get("opcional") or not (it.get("raiz") or any(it["dest"].split("\\")[1] == r for r in p["raices"])):
            continue
        esperados.setdefault(it["dest"].lower(), it["juego"])
    faltan = {}
    for d, jid in esperados.items():
        if d not in hay:
            faltan.setdefault(jid, []).append(d)
    nombres = {j["id"]: j["nombre"] for j in cat["juegos"]}
    for jid, ds in sorted(faltan.items()):
        rojo.append(f"falta en el indice (L2-VER-01): {nombres.get(jid, jid)} -- {len(ds)} acceso(s), p. ej. {ds[0]}")
    todos = [d for d in esperados if d.startswith("juegos\\" + RAICES[0].lower() + "\\")]
    print(f"[{maquina}] juegos en el indice: {len(p['presentes'])}; accesos esperados {len(esperados)}, en el disco "
          f"{len(hay & set(esperados))}; sin catalogar {len(p['sin_catalogar'])}; sin lugar {len(p['sin_lugar'])}")
    for s in p.get("desinstalados", []):
        print(f"  aviso: {s} tiene accesos guardados que apuntan a la nada (desinstalado en esta maquina): no va al indice")
    for r in rojo:
        print("  ROJO", r)
    print(f"[{maquina}] " + ("VERDE: el indice esta completo" if not rojo else f"ROJO: {len(rojo)} problema(s)"))
    return 0 if not rojo else 1


# ---------------------------------------------------------------- main
def maquinas(args):
    m = args[args.index("--maquina") + 1] if "--maquina" in args else "ambas"
    return ["note", "pc"] if m == "ambas" else [m]


def main(argv):
    if not argv or argv[0] not in ("inventario", "plan", "generar", "verificar", "sabotaje"):
        print(__doc__)
        return 2
    cmd = argv[0]
    cat = json.load(open(CATALOGO, encoding="utf-8"))
    rc = 0
    for m in maquinas(argv):
        if cmd == "inventario":
            inv = inventario(m)
            print(f"[{m}] {inv['maquina']}: {len(inv['items'])} cosas medidas")
            continue
        inv = inventario(m) if cmd in ("generar", "verificar", "sabotaje") else cargar_inventario(m)
        p = plan(m, cat, inv)
        if cmd == "plan":
            print(f"[{m}] juegos {len(p['presentes'])}, accesos a crear {len(p['items'])}, a migrar {len(p['migrar'])}")
            for k in ("sin_catalogar", "sin_lanzador", "sin_lugar"):
                for s in p[k]:
                    print(f"  {k}: {s}")
            json.dump(p, open(os.path.join(DATOS, f"plan-{m}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        elif cmd == "generar":
            res = aplicar(m, p)
            print(f"[{m}] migrados al almacen {res['migrados']}, creados {res['creados']}, omitidos {len(res['omitidos'])}"
                  + f", carpetas en iconos grandes {res.get('vistas', 0)}"
                  + (f"; planilla: {res['planilla_archivo']}" if res.get("planilla_archivo") else ""))
            for e in res["errores"]:
                print("  ERROR", e)
            # el plan despues de migrar (las rutas del almacen ya existen)
            p = plan(m, cat, inventario(m))
            rc |= verificar(m, cat, p) | (1 if res["errores"] else 0)
        elif cmd == "verificar":
            rc |= verificar(m, cat, p)
        elif cmd == "sabotaje":
            rc |= sabotaje(m, cat, p)
    return rc


def sabotaje(m, cat, p):
    """Dos sabotajes con su control: (1) un juego sacado del indice -> rojo que lo nombra; (2) un juego sacado del
    catalogo -> rojo 'sin catalogar' con su deteccion. El dato sale del plan, no se copia."""
    unico = next(it for it in p["items"] if it["dest"].split("\\")[1] == RAICES[0] and it["dest"].count("\\") == 2)
    nombre = next(j["nombre"] for j in cat["juegos"] if j["id"] == unico["juego"])
    print(f"--- sabotaje 1: se borra del disco '{unico['dest']}' (lo generado se regenera)")
    ruta = os.path.join(p["escritorio"], unico["dest"]).replace("'", "''")
    correr_ps(m, f"Remove-Item -LiteralPath '{ruta}' -Force", "indice-sabotaje.ps1")
    rc1 = verificar(m, cat, p)
    ok1 = rc1 == 1
    res = aplicar(m, p)
    print(f"  regenerado: creados {res['creados']}, errores {len(res['errores'])}")
    hay, _ = listar(m, p)
    print(f"--- sabotaje 2: se saca '{nombre}' del catalogo")
    cat2 = dict(cat, juegos=[j for j in cat["juegos"] if j["id"] != unico["juego"]])
    inv = cargar_inventario(m)
    p2 = plan(m, cat2, inv)
    det = [s for s in p2["sin_catalogar"]]
    ok2 = bool(det) or not any(r["clase"] != "acceso" for r in next(j for j in cat["juegos"] if j["id"] == unico["juego"])["detectar"])
    print(f"  sin catalogar: {det}")
    print("--- control: el indice real")
    rc0 = verificar(m, cat, p, hay=hay)
    print(f"[{m}] sabotaje 1 {'ROJO como debe' if ok1 else 'VERDE: EL VERIFICADOR ESTA CIEGO'}; "
          f"sabotaje 2 {'ROJO como debe' if ok2 else 'VERDE: EL VERIFICADOR ESTA CIEGO'}; control {'VERDE' if rc0 == 0 else 'ROJO'}")
    return 0 if (ok1 and ok2 and rc0 == 0) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
