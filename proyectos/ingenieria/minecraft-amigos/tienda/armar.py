"""El corazon de la tienda: de una seleccion (cartas o combo) a un pack publicado y probado.

  seleccion -> resolver (nucleo + cartas + dependencias)            L0-02
            -> bloquear castigos (frio, calor, sed)                 L1-10
            -> bajar los jars al cache con su SHA-1
            -> server de prueba: arranca la seleccion hasta "Done"  L1-05, L1-06
            -> publicar: lista.json (lo que leen las instancias) y el server de la tienda al dia

Uso por consola (la pagina usa las mismas funciones):
  python armar.py --combo aventura
  python armar.py --cartas yung,lootr --nombre "mi prueba"
  python armar.py --combo liviana --solo-resolver
"""
import argparse, hashlib, json, os, re, shutil, subprocess, sys, threading, time, urllib.request, zipfile

import red   # noqa: F401  IPv4 primero para las descargas (la red de casa no saca IPv6)
from perfil import P, VERSION   # 1.21.1 NeoForge o 1.21.4 Fabric, por TIENDA_VERSION (L1-01, L1-20)

AQUI = os.path.dirname(os.path.abspath(__file__))
DATOS = os.path.join(AQUI, P["datos"])
RAIZ = os.environ.get("TIENDA_RAIZ", P["raiz"])
CACHE = os.path.join(RAIZ, "cache")
PUBLICADO = os.path.join(RAIZ, "publicado")
PRUEBA = os.path.join(RAIZ, "prueba")
SERVER = os.path.join(RAIZ, "server")
BMC5_SERVER = r"C:\Users\frans\MinecraftServer\bmc5"
NEOFORGE_LIBS = os.path.join(RAIZ, "neoforge", "libraries")
# Fabric: el lanzador (fabric-server-launch.jar, del instalador de Fabric: trae fijos el cargador y la version de
# Minecraft) baja el server de Mojang y sus librerias la primera vez. Eso se guarda una sola vez en RAIZ\fabric y
# el server de prueba y el de la tienda lo usan por union, como las librerias de NeoForge. .fabric/processedMods
# NO se comparte: lo arma cada server con SUS mods, y dos servers a la vez lo pisarian.
FABRIC = os.path.join(RAIZ, "fabric")
FABRIC_COMPARTIDO = ("libraries", "versions", ".fabric/server", ".fabric/remappedJars")
BMC5_MODS = os.path.join(os.environ.get("APPDATA", ""), "PrismLauncher", "instances", "Better MC 5 (1.21.1)", ".minecraft", "mods")
JAVA = os.path.join(os.environ.get("APPDATA", ""), "PrismLauncher", "java", "java-runtime-delta", "bin", "java.exe")
CARGADOR = P["cargador"]
NEOFORGE = P["cargador_version"] if CARGADOR == "neoforge" else None   # 21.1.267: los extras piden >= 21.1.195
FABRIC_LOADER = P["cargador_version"] if CARGADOR == "fabric" else None
MC = P["mc"]
ARGS_NEOFORGE = f"@libraries/net/neoforged/neoforge/{NEOFORGE}/win_args.txt"
TOPE_PRUEBA_S = 280          # hasta el Done; L1-02 pide publicar o rechazar en 360 s con las dos pruebas (v0.4)
PUERTO_PRUEBA = P["puerto_prueba"]
PUERTO_SERVER = P["puerto_server"]


def comando_server():
    """Lo que arranca el server en su carpeta: NeoForge por su archivo de argumentos, Fabric por su lanzador."""
    if CARGADOR == "neoforge":
        return [JAVA, "@user_jvm_args.txt", ARGS_NEOFORGE, "nogui"]
    return [JAVA, "-Xms2G", "-Xmx8G", "-jar", "fabric-server-launch.jar", "nogui"]


def _union(enlace, destino):
    if os.path.exists(enlace) and os.path.realpath(enlace) != os.path.realpath(destino):
        os.rmdir(enlace)   # una union vieja (rmdir de una union no toca el destino; una carpeta llena da error)
    if not os.path.exists(enlace):
        os.makedirs(destino, exist_ok=True)
        os.makedirs(os.path.dirname(enlace), exist_ok=True)
        subprocess.run(["cmd", "/c", "mklink", "/J", enlace, destino], check=True, capture_output=True)


class Bloqueado(Exception):
    pass


def cargar():
    cat = json.load(open(os.path.join(DATOS, "catalogo.json"), encoding="utf-8-sig"))
    cur = json.load(open(os.path.join(DATOS, "curado.json"), encoding="utf-8-sig"))
    t = traidas()   # lo que se trajo desde la app; si despues entra al catalogo a mano, manda el catalogo
    cur["cartas"] = cur["cartas"] + [dict(c, traida=True) for c in t["cartas"] if not any(c["mods"][0] in x["mods"] for x in cur["cartas"])]
    cat["proyectos"], cat["versiones"] = {**t["proyectos"], **cat["proyectos"]}, {**t["versiones"], **cat["versiones"]}
    return cat, cur


def traidas():
    """MinecraftServer\\tienda\\traidas.json: los mods que el dueno trajo de Modrinth con «Traer» (app_mods.py)."""
    try:
        return json.load(open(os.path.join(RAIZ, "traidas.json"), encoding="utf-8"))
    except (OSError, ValueError):
        return {"proyectos": {}, "versiones": {}, "cartas": []}


def locales():
    """Los jars de Better MC 5 que no estan en Modrinth (CurseForge): se sirven desde la notebook."""
    p = os.path.join(DATOS, "locales.json")
    return json.load(open(p, encoding="utf-8-sig")) if os.path.exists(p) else {}


def es_castigo(texto, cur):
    t = texto.lower().replace("_", "-")
    return next((c for c in cur["castigos"] if c in t), None)


def resolver(cat, cur, cartas=(), combo=None, slugs_extra=()):
    """Devuelve (nombre, lista de slugs con dependencias, incluye_locales)."""
    todo_bmc5 = False
    nombre = "seleccion"
    cartas = list(cartas)
    if combo:
        c = next(x for x in cur["combos"] if x["id"] == combo)
        nombre, todo_bmc5 = c["nombre"], bool(c.get("todo_bmc5"))
        cartas += c["cartas"]
    por_carta = {x["id"]: x for x in cur["cartas"]}
    pedidos = list(cat["base"]) if todo_bmc5 else list(cur["nucleo"])
    for cid in cartas:
        pedidos += por_carta[cid]["mods"]
    pedidos += list(slugs_extra)
    # castigos: se miran ANTES de resolver, sobre lo pedido (L1-10)
    for s in pedidos:
        c = es_castigo(s, cur)
        if c:
            raise Bloqueado(f"'{s}' es de la lista de castigos ({c}): la seleccion no se publica")
    out, cola = [], list(pedidos)
    while cola:
        s = cola.pop(0)
        if s in out:
            continue
        if s not in cat["versiones"]:
            raise Bloqueado(f"'{s}' no esta en el catalogo")
        out.append(s)
        # deps_faltan: las que el mod pide al arrancar y Modrinth no declara (medido 2026-11-26: irons_lib, patchouli, fzzy_config)
        # sin_dep: Modrinth la declara pero el jar no la pide, y no abre sin Reese's, que choca (2026-11-30)
        cola += [d for d in cat["versiones"][s]["deps"] + cur.get("deps_faltan", {}).get(s, [])
                 if d not in out and d not in cur.get("sin_dep", [])]
    for s in out:   # y sobre lo resuelto (una dependencia tambien cuenta)
        c = es_castigo(s, cur) or es_castigo(cat["versiones"][s]["archivo"], cur)
        if c:
            raise Bloqueado(f"'{s}' es de la lista de castigos ({c}): la seleccion no se publica")
    return nombre, out, todo_bmc5


def entradas(cat, slugs, con_locales):
    es = []
    for s in slugs:
        v, p = cat["versiones"][s], cat["proyectos"][s]
        # tipo: mod, shader o resourcepack -- la instancia lo guarda en mods/, shaderpacks/ o resourcepacks/ (2026-11-29)
        es.append({"slug": s, "nombre": p["titulo"], "archivo": v["archivo"], "sha1": v["sha1"], "url": v["url"],
                   "lado": p["lado"], "bytes": v["bytes"], "tipo": p.get("tipo", "mod")})
    if con_locales:
        for archivo, l in sorted(locales().items()):
            es.append({"slug": "local:" + archivo, "nombre": archivo, "archivo": archivo, "sha1": l["sha1"],
                       "url": "archivos/" + archivo, "lado": l["lado"], "bytes": l["bytes"]})
    return es


def sha1(ruta):
    h = hashlib.sha1()
    with open(ruta, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def al_cache_todos(es, log, hilos=6):
    """Las descargas en paralelo (S1): cada una con su SHA-1 verificado igual que de a una; el primer error corta."""
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(hilos) as ex:
        list(ex.map(lambda e: al_cache(e, log), es))


CHOQUES = os.path.join(AQUI, "datos", "choques.json")
# las incompatibilidades investigadas (Modrinth, CurseForge, los jars y los conflictos clasicos): las genera compat.py
INCOMPATIBLES = os.path.join(AQUI, "datos", "incompatibles.json")


def reglas_de_choque():
    """choques.json (a mano, con evidencia de una falla) + incompatibles.json (generado por compat.py), en un formato."""
    rs = list(json.load(open(CHOQUES, encoding="utf-8"))["choques"])
    if os.path.exists(INCOMPATIBLES):
        for r in json.load(open(INCOMPATIBLES, encoding="utf-8")).get("reglas", []):
            rs.append({"mods": r["mods"], "minecraft": r.get("minecraft", MC), "bloquea": r.get("bloquea", True),
                       "tipo": r.get("fuente", "investigado"), "motivo": r["motivo"], "fecha": r.get("fecha", ""),
                       "evidencia": r.get("evidencia", "")})
    return rs


def cartas_de(cur, cartas=(), combo=None):
    c = next((x for x in cur["combos"] if x["id"] == combo), None) if combo else None
    return list(cartas) + (c["cartas"] if c else [])


def choques_de(cat, slugs, cartas, combo):
    """Barrera 2 (L1-22): la lista de choques conocidos. Devuelve (los que bloquean, avisos), cada uno con su motivo."""
    bloquea, avisos = [], []
    for c in reglas_de_choque():
        if c.get("minecraft") not in (None, MC):
            continue
        if "mods" in c:
            if not all(m in slugs for m in c["mods"]):
                continue
            if any(v not in cat["versiones"][m]["version"] for m, v in (c.get("version") or {}).items()):
                continue
        elif not (all(x in cartas for x in c["cartas"]) and (not c.get("combos") or combo not in c["combos"])):
            continue
        texto = f"choque conocido {' + '.join(c.get('mods') or c['cartas'])}: {c['motivo']} ({c['fecha']}; {c['evidencia']})"
        (bloquea if c.get("bloquea") else avisos).append(texto)
    return bloquea, avisos


def barrera_jars(cat, es, log, sin_proveedor=()):
    """Barrera 1 (L1-21, L1-23): lo que declara cada jar. Devuelve (slugs a sumar, motivo de bloqueo o '')."""
    import jars as J
    idx = J.Indice(CACHE, CARGADOR)
    carg = {"minecraft": MC, ("neoforge" if CARGADOR == "neoforge" else "fabricloader"): P["cargador_version"]}
    r = J.revisar(es, idx, carg)
    tengo = {e["slug"] for e in es}
    sumar, sin = [], []
    for a, de, mid, rango in r["faltan"]:
        s = None if mid in sin_proveedor else J.quien_da(mid, cat, idx, CACHE)
        if s and s not in tengo:
            if s not in sumar:
                sumar.append(s)
                log(f"lectura de jars: {a} pide {mid} {rango} y Modrinth no lo declara: se suma {s}")
        else:
            sin.append(f"{a} ({de}) pide {mid} {rango} y no esta en la seleccion ni en el catalogo")
    for x in r["fuera_rango"] + r["avisos"]:   # rango: aviso, no bloqueo -- 12 falsos en el Todo que anda (2026-11-30)
        log(f"lectura de jars, aviso: {x}")
    if sin:
        return [], "lectura de jars (L1-21): " + " | ".join(sin[:6])
    if r["incompatibles"]:
        return [], "lectura de jars (L1-23): " + " | ".join(
            f"{de} ({a}) se declara incompatible con {otro} {rango} {mot}".strip() for a, de, otro, rango, mot in r["incompatibles"][:6])
    return sumar, ""


def al_cache(e, log):
    os.makedirs(CACHE, exist_ok=True)
    dst = os.path.join(CACHE, e["archivo"])
    if os.path.exists(dst) and sha1(dst) == e["sha1"]:
        return dst
    if e["url"].startswith("archivos/"):
        src = os.path.join(BMC5_MODS, e["archivo"])
        shutil.copy2(src, dst)
    else:
        req = urllib.request.Request(e["url"], headers={"User-Agent": "claude-acceso/minecraft-amigos (tienda de mods)"})
        with urllib.request.urlopen(req, timeout=120) as r, open(dst + ".part", "wb") as f:
            shutil.copyfileobj(r, f)
        os.replace(dst + ".part", dst)
    if sha1(dst) != e["sha1"]:
        os.remove(dst)
        raise Bloqueado(f"SHA-1 distinto al bajar {e['archivo']}")
    log(f"bajado {e['archivo']}")
    return dst


def _leer_jar(ruta):
    """(modIds que da el jar, modIds que pide obligatorios del lado del cliente), leidos del propio jar."""
    import tomllib
    da, pide = set(), set()
    try:
        with zipfile.ZipFile(ruta) as z:
            nombres = set(z.namelist())
            for t in ("META-INF/neoforge.mods.toml", "META-INF/mods.toml"):
                if t in nombres:
                    d = tomllib.loads(z.read(t).decode("utf-8", "replace"))
                    for m in d.get("mods", []):
                        da.add(m.get("modId"))
                    for deps in (d.get("dependencies") or {}).values():
                        for x in deps if isinstance(deps, list) else []:
                            obligatorio = x.get("type", "required" if x.get("mandatory", True) else "optional") == "required"
                            if obligatorio and str(x.get("side", "BOTH")).upper() in ("BOTH", "CLIENT"):
                                pide.add(x.get("modId"))
            if "fabric.mod.json" in nombres:
                d = json.loads(z.read("fabric.mod.json").decode("utf-8", "replace"), strict=False)
                da.add(d.get("id")); da.update(d.get("provides", []))
                pide.update((d.get("depends") or {}).keys())
    except Exception:
        pass
    return da, pide


def lado_por_jar(es, log):
    """Modrinth a veces marca de server una libreria que un mod de cliente pide (lithostitched, biolith, Oh The
    Trees: 2026-11-29). Se mira lo que piden los jars de verdad y toda dependencia obligatoria de un mod que va al
    cliente pasa a 'both', hasta que no cambie nada. Asi no depende de acordarse de lado_forzado ni de catalogar."""
    info = {e["archivo"]: _leer_jar(os.path.join(CACHE, e["archivo"])) for e in es if e.get("tipo", "mod") == "mod"}
    quien = {}
    for e in es:
        for mid in info.get(e["archivo"], (set(), set()))[0]:
            quien[mid] = e
    # Un mod 'server' que trae sonidos o bichos propios registra contenido: sin el jar, el cliente es rechazado al
    # entrar ("registries with unknown keys": luminous-monsters, 2026-11-30)
    for e in es:
        if e["lado"] == "server" and e["archivo"] in info:
            with zipfile.ZipFile(os.path.join(CACHE, e["archivo"])) as z:
                if any(n.startswith("assets/") and (n.endswith(".ogg") or "/textures/entity/" in n) for n in z.namelist()):
                    e["lado"] = "both"
                    log(f"al cliente tambien: {e['archivo']} (registra contenido propio)")
    cambio = True
    while cambio:
        cambio = False
        for e in es:
            if e["lado"] == "server" or e["archivo"] not in info:
                continue
            for mid in info[e["archivo"]][1]:
                d = quien.get(mid)
                if d is not None and d["lado"] == "server":
                    d["lado"] = "both"; cambio = True
                    log(f"al cliente tambien: {d['archivo']} (lo pide {e['archivo']})")


def preparar_server(dir_, es, puerto, nivel, log, ram_gb=8, reglas=None):
    """Deja un server (NeoForge o Fabric, segun la version) en dir_ con exactamente los mods de lado server/both. reglas: las
    del mundo (reglas.py), que mandan sobre las de aca (L1-64)."""
    os.makedirs(dir_, exist_ok=True)
    if CARGADOR == "neoforge":   # las librerias del NeoForge de la tienda, por union (no se copian)
        _union(os.path.join(dir_, "libraries"), NEOFORGE_LIBS)
    else:
        lanzador = os.path.join(FABRIC, "fabric-server-launch.jar")
        if not os.path.exists(lanzador):
            raise Bloqueado(f"falta {lanzador}: correr 'python armar.py --preparar-fabric' una vez")
        shutil.copy2(lanzador, os.path.join(dir_, "fabric-server-launch.jar"))
        for d in FABRIC_COMPARTIDO:
            _union(os.path.join(dir_, *d.split("/")), os.path.join(FABRIC, *d.split("/")))
    mods = os.path.join(dir_, "mods")
    os.makedirs(mods, exist_ok=True)
    quiero = {e["archivo"]: e for e in es if e["lado"] != "client"}
    for f in os.listdir(mods):
        if f not in quiero:
            os.remove(os.path.join(mods, f))
    for a, e in quiero.items():
        dst = os.path.join(mods, a)
        if not (os.path.exists(dst) and sha1(dst) == e["sha1"]):
            shutil.copy2(os.path.join(CACHE, a), dst)
    open(os.path.join(dir_, "eula.txt"), "w").write("eula=true\n")
    open(os.path.join(dir_, "user_jvm_args.txt"), "w").write(f"-Xms2G\n-Xmx{ram_gb}G\n")
    props = os.path.join(dir_, "server.properties")
    lineas = open(props, encoding="utf-8").read().splitlines() if os.path.exists(props) else []
    pon = {"server-port": str(puerto), "level-name": nivel, "online-mode": "false", "motd": f"Tienda - {nivel}",
           "enable-rcon": "false", "max-players": "8", "spawn-protection": "0",
           # el lag de Apretundo (docs/21 §3): tirones al generar terreno; simular menos chunks alivia el hilo del server
           "simulation-distance": "6",
           # sin esto el server expulsa por «floating too long» al que cae atrasado o planea (Agus, 2026-12-16)
           "allow-flight": "true"}
    pon.update(reglas or {})
    hechas = set()
    for i, l in enumerate(lineas):
        k = l.split("=", 1)[0]
        if k in pon:
            lineas[i] = f"{k}={pon[k]}"; hechas.add(k)
    lineas += [f"{k}={v}" for k, v in pon.items() if k not in hechas]
    open(props, "w", encoding="utf-8").write("\n".join(lineas) + "\n")
    log(f"server en {dir_}: {len(quiero)} mods de lado server")


TICK_MS = 30          # L1-37 [TBR]: 50 ms es el limite de 20 TPS; 30 deja margen para jugadores y generacion
TICK_S = 60


def _spark(log):
    """El jar de spark, solo para el server de prueba (no se publica)."""
    cat, _ = cargar()
    if "spark" not in cat["versiones"]:
        return None
    e = entradas(cat, ["spark"], False)[0]
    e["lado"] = "both"
    al_cache(e, log)
    return e


def _mediana_tick(lineas):
    """De la salida de 'spark tps': 'Tick durations (min/med/95%ile/max ms) from last 10s, 1m:' y en el renglon
    siguiente 'a/b/c/d; e/f/g/h'. Devuelve la mediana del ultimo minuto (spark no da promedio: da min, mediana, 95 % y
    max; la mediana es el valor tipico, que es lo que pide L1-37)."""
    for i, l in enumerate(lineas):
        if "Tick durations" in l:
            for sig in lineas[i + 1:i + 4]:
                grupos = re.findall(r"([\d.]+)/([\d.]+)/([\d.]+)/([\d.]+)", sig)
                if grupos:
                    g = grupos[-1]
                    return float(g[1]), float(g[2])
    return None


def probar(es, log, tope=TOPE_PRUEBA_S, tick=True, datapack=None):
    """L1-05/L1-06: arranca la seleccion en un server efimero; True solo si llega a 'Done ('.
    L1-37 (tick=True): con el mundo de prueba cargado corre spark TICK_S segundos; si la mediana del tick pasa de
    TICK_MS, no se publica. datapack: carpeta que se copia al mundo de prueba (SOLO para el sabotaje)."""
    mundo = os.path.join(PRUEBA, "prueba-mundo")
    shutil.rmtree(mundo, ignore_errors=True)
    if datapack:
        shutil.copytree(datapack, os.path.join(mundo, "datapacks", os.path.basename(datapack)))
    spark = _spark(log) if tick else None
    if spark and spark["archivo"] not in {e["archivo"] for e in es}:
        es = list(es) + [spark]
    preparar_server(PRUEBA, es, PUERTO_PRUEBA, "prueba-mundo", log)
    t0 = time.time()
    p = subprocess.Popen(comando_server(), cwd=PRUEBA, stdin=subprocess.PIPE,
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
    ultimas, todas, done = [], [], None
    def leer():
        nonlocal done
        for l in p.stdout:
            todas.append(l.rstrip())
            ultimas.append(l.rstrip()); del ultimas[:-40]
            if "Done (" in l and "For help" in l and done is None:
                done = time.time() - t0
                # se sigue leyendo: si nadie lee, el cano se llena con el 'stop' y el server se traba al guardar
    hilo = threading.Thread(target=leer, daemon=True); hilo.start()
    while done is None and hilo.is_alive() and p.poll() is None and time.time() - t0 < tope:
        time.sleep(1)
    ok = done is not None
    motivo_tick = ""
    if ok and spark:   # L1-37: el mundo de prueba cargado, TICK_S segundos, y spark dice cuanto tarda cada tick
        hasta = time.time() + TICK_S
        while time.time() < hasta and p.poll() is None:
            time.sleep(1)
        desde = len(todas)
        try:
            p.stdin.write("spark tps\n"); p.stdin.flush()
        except Exception:
            pass
        med = None
        for _ in range(60):   # un tick muy largo demora la respuesta: hasta 60 s
            time.sleep(1)
            med = _mediana_tick(todas[desde:])
            if med or p.poll() is not None:
                break
        if med is None:
            ok, motivo_tick = False, "presupuesto de tick (L1-37): spark no respondio 'spark tps'"
        elif med[0] > TICK_MS:
            ok, motivo_tick = False, f"presupuesto de tick (L1-37): mediana {med[0]:.1f} ms por tick en {TICK_S} s (95 %: {med[1]:.1f} ms), tope {TICK_MS} ms"
        else:
            log(f"server de prueba: tick mediana {med[0]:.1f} ms (95 %: {med[1]:.1f} ms) en {TICK_S} s, tope {TICK_MS} ms")
    if p.poll() is None:
        try:
            p.stdin.write("stop\n"); p.stdin.flush(); p.wait(60)
        except Exception:
            pass
        if p.poll() is None:
            p.kill()
    shutil.rmtree(mundo, ignore_errors=True)
    if ok:
        log(f"server de prueba: arranco en {done:.0f} s")
        return True, ""
    if motivo_tick:
        log(f"server de prueba: arranco en {done:.0f} s, pero {motivo_tick}")
        return False, motivo_tick
    open(os.path.join(PRUEBA, "ultimo-fallo.log"), "w", encoding="utf-8").write("\n".join(todas))
    # el detalle de NeoForge viene DESPUES de "Loading errors encountered:", en renglones "\t- ..."
    detalle = []
    for i, l in enumerate(todas):
        if "Loading errors encountered" in l:
            detalle = [x.strip() for x in todas[i + 1:i + 40] if x.strip().startswith("- ")]
            break
        if "Immediate reason:" in l:   # Fabric: el resolvedor dice en ingles que mod pide que (2026-11-27)
            detalle = [l.split("Immediate reason:", 1)[1].strip()]
            break
        if "Feature order cycle found" in l:   # arranca, y se cae al generar el primer terreno (Mega pack, 2026-12-26)
            de = sorted({b for b in re.findall(r"worldgen/biome / ([a-z0-9_.-]+):", l)} - {"minecraft"})
            detalle = [f"los biomas de {' y '.join(de) or 'dos mods'} se pisan: ponen las mismas plantas en distinto orden y el mundo se cae al generar terreno nuevo. Sacá uno"]
            break
    if not detalle:   # el final de un informe de caida no dice nada: lo que dice el Doctor, si reconoce al culpable
        import doctor
        detalle = [f"{m}: {q}" for m, q in doctor.diagnosticar("\n".join(todas))[:1]]
    motivo =" | ".join(detalle[:6]) if detalle else next((l for l in reversed(ultimas) if any(k in l for k in ("Missing or unsupported", "requires", "Exception", "ERROR", "Error"))), ultimas[-1] if ultimas else "sin salida")
    log(f"server de prueba: NO arranco en {time.time() - t0:.0f} s -- {motivo}")
    return False, motivo


_SABOTAJE_TOCAR = None   # SOLO probar_tienda.py (L1-49): un archivo de otro mundo que publicar pisa a proposito


def publicar(nombre, combo, es, log, shader_defecto=None, mundo=None):
    """Escribe lista.json de forma atomica. El server de la tienda se pone al dia al prenderlo (sincronizar_server),
    asi publicar con el server andando no le saca los mods de abajo.
    Con mundo (S2, L1-49): escribe SOLO publicado\\mundo-<id>.json y los archivos 'legado' de ese mundo (lista.json y
    combo-todo.json para Apretundo, combo-granja-bichos.json para conejito); lo de los demas mundos no se toca."""
    os.makedirs(os.path.join(PUBLICADO, "archivos"), exist_ok=True)
    for e in es:
        if e["url"].startswith("archivos/"):
            shutil.copy2(os.path.join(CACHE, e["archivo"]), os.path.join(PUBLICADO, "archivos", e["archivo"]))
    doc = {"nombre": nombre, "combo": combo, "publicado": time.strftime("%Y-%m-%d %H:%M:%S"), "minecraft": MC,
           "cargador": CARGADOR, "cargador_version": P["cargador_version"], "mods": es}
    if NEOFORGE:
        doc["neoforge"] = NEOFORGE   # lo que leia la version de antes
    if shader_defecto:   # el shader que la instancia prende la primera vez (sincronizar.ps1)
        doc["shader_defecto"] = shader_defecto
    if mundo:
        doc["mundo"] = mundo["id"]
        destinos = [f"mundo-{mundo['id']}.json"] + list(mundo.get("legado", []))
        if _SABOTAJE_TOCAR:
            destinos.append(_SABOTAJE_TOCAR)
    else:
        destinos = ["lista.json"] + ([f"combo-{combo}.json"] if combo else [])   # combo-<id>: --activar sin re-probar
    tmp = os.path.join(PUBLICADO, "publicar.json.tmp")
    for d in destinos:
        json.dump(doc, open(tmp, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        os.replace(tmp, os.path.join(PUBLICADO, d))
    log(f"publicado: {nombre}, {len(es)} mods en {', '.join(destinos)} (el server toma el cambio la proxima vez que se prenda)")


def activar(combo, log=print):
    """Cambia de mundo (lo usa Minecraft.exe): deja publicada la combinacion ya probada; si nunca se probo, la arma."""
    copia = os.path.join(PUBLICADO, f"combo-{combo}.json")
    if not os.path.exists(copia):
        return armar(combo=combo, log=log)["ok"]
    shutil.copy2(copia, os.path.join(PUBLICADO, "lista.json.tmp"))
    os.replace(os.path.join(PUBLICADO, "lista.json.tmp"), os.path.join(PUBLICADO, "lista.json"))
    log(f"activada la combinacion {combo}")
    return True


# Combinaciones con server propio (Fran, 2026-11-30: Mundo conejito): carpeta y puerto; leen combo-<id>.json, asi
# publicar otra cosa en la tienda no las cambia. Desde S2 los mundos viven en mundos.json (mundos.py); esto queda para
# iniciar-server-conejito.bat hasta que la S3 lo reemplace por el programa.
PROPIOS = {"granja-bichos": ("server-conejito", 25570)}


def sincronizar_server(log=print, propio=None, mundo=None):
    """Lo corre iniciar-server-tienda.bat antes de prender el server: lo deja igual a lo publicado, un mundo por combo.
    Con propio=<combo> pone al dia el server propio de esa combinacion (iniciar-server-conejito.bat).
    Con mundo=<id> (S2): la carpeta, el puerto, el nivel y la memoria salen de mundos.json y la lista de mundo-<id>.json."""
    if mundo:
        import mundos as M, reglas, relevo as R
        R.exigir(mundo)   # docs/25: sin el testigo aca, el server no se prepara ni se prende (tampoco por los .bat)
        m = M.uno(mundo)
        d = json.load(open(M.lista_de(mundo), encoding="utf-8"))
        for e in d["mods"]:
            al_cache(e, log)
        preparar_server(M.carpeta(m), d["mods"], m["puerto"], m["nivel"], log, m.get("ram_gb", 8), reglas.para_server(m))
        # camino b (docs/22-camino-b.md), EN PAUSA por pedido de Fran (2026-12-05 22:45: va al final): doble bandera,
        # el mundo con "amp": true Y la Casa prendida con CASA_AMP=1. Sin las dos, el prender no lo toca.
        if m.get("amp") and os.environ.get("CASA_AMP") == "1":
            import automodpack
            automodpack.preparar(M.carpeta(m), d["mods"], m["nombre"], log)
        log(f"server de {m['nombre']}: '{d['nombre']}' ({d['publicado']}), mundo {m['nivel']}, :{m['puerto']}")
        return
    d = json.load(open(os.path.join(PUBLICADO, f"combo-{propio}.json" if propio else "lista.json"), encoding="utf-8"))
    for e in d["mods"]:
        al_cache(e, log)
    nivel = "mundo-" + (d.get("combo") or "seleccion-" + "".join(ch for ch in d["nombre"].lower() if ch.isalnum()))
    carpeta, puerto = (os.path.join(RAIZ, PROPIOS[propio][0]), PROPIOS[propio][1]) if propio else (SERVER, PUERTO_SERVER)
    import mundos as M, relevo as R
    for m in (M.leer() if os.path.exists(M.REGISTRO) else []):   # los .bat de antes: la misma puerta
        if os.path.normcase(M.carpeta(m)) == os.path.normcase(carpeta):
            if R.activo(m) and R.casa().get("nube"):
                raise M.Error(f"{m['nombre']} se comparte por Drive: prendelo desde Minecraft.exe")
            R.exigir(m["id"])
    preparar_server(carpeta, d["mods"], puerto, nivel, log)
    log(f"server de la tienda: '{d['nombre']}' ({d['publicado']}), mundo {nivel}")


def preparar_fabric(origen=None, log=print):
    """Deja RAIZ\\fabric listo: el lanzador oficial de Fabric para MC + el cargador de la tienda (meta.fabricmc.net,
    con su version verificada adentro), y si se da un server Fabric que ya anda, lo que ese server bajo de Mojang
    (el jar del server y sus librerias), asi la primera prueba no baja 70 MB. Del origen solo se lee."""
    if CARGADOR != "fabric":
        raise SystemExit("--preparar-fabric es de la version 1.21.4 (TIENDA_VERSION=1.21.4)")
    import io, zipfile
    url = f"https://meta.fabricmc.net/v2/versions/loader/{MC}/{FABRIC_LOADER}/{P['instalador_fabric']}/server/jar"
    req = urllib.request.Request(url, headers={"User-Agent": "claude-acceso/minecraft-amigos (tienda de mods)"})
    jar = urllib.request.urlopen(req, timeout=120).read()
    props = zipfile.ZipFile(io.BytesIO(jar)).read("install.properties").decode()
    if f"game-version={MC}" not in props or f"fabric-loader-version={FABRIC_LOADER}" not in props:
        raise SystemExit(f"el lanzador bajado no es {MC} + Fabric {FABRIC_LOADER}: {props!r}")
    os.makedirs(FABRIC, exist_ok=True)
    open(os.path.join(FABRIC, "fabric-server-launch.jar"), "wb").write(jar)
    if origen:
        for d in ("libraries", "versions", ".fabric/server"):
            src, dst = os.path.join(origen, *d.split("/")), os.path.join(FABRIC, *d.split("/"))
            if os.path.isdir(src):
                shutil.copytree(src, dst, dirs_exist_ok=True)
    log(f"fabric listo en {FABRIC}: {props.strip()}")


def pruebas(es, log, cliente=True, tick=True, datapack=None):
    """Barreras 3 y 4 a la vez (L1-02): el server de prueba (con el presupuesto de tick, L1-37) y el cliente (L1-24).
    Devuelve la lista de motivos (vacia = bien). La usan armar y operar.py (las cartas nuevas sueltas)."""
    res = {}
    def _server():
        res["server"] = probar(es, log, tick=tick, datapack=datapack)
    def _cliente():
        import cliente as C
        res["cliente"] = C.probar(es, CACHE, log) if cliente else (True, "")
    hilos = [threading.Thread(target=_server), threading.Thread(target=_cliente)]
    for h in hilos:
        h.start()
    for h in hilos:
        h.join()
    return [res[k][1] or f"la prueba de {k} fallo sin motivo" for k in ("server", "cliente") if not res.get(k, (False,))[0]]


def armar(cartas=(), combo=None, nombre=None, slugs_extra=(), saltear_dep=None, log=print, solo_resolver=False,
          saltear_choques=False, sin_curado_deps=False, sin_proveedor=(), hasta=None, cliente=True, tick=True, datapack=None, saltear_jars=False,
          mundo=None, nuevo=None, reemplazar=False, antes_de_publicar=None):
    """Todo el camino. Devuelve dict con ok, motivo, segundos.
    mundo=<id> (S2, L1-49): arma y prueba SOLO ese mundo (su combo y sus cartas, o las cartas nuevas que se den),
    respalda antes de publicar (L1-38) y publica en su mundo-<id>.json. nuevo={'nombre', 'combo', 'ram_gb'?} (L1-51):
    un mundo nuevo con carpeta y puerto propios; se registra en mundos.json solo si las pruebas pasan.
    SOLO para los sabotajes: saltear_dep (saca una dependencia), saltear_choques (salta la barrera 2 para llegar a la
    1 o al cliente), sin_curado_deps (ignora deps_faltan: la barrera 1 tiene que encontrarlas sola), sin_proveedor
    (modIds que se hacen no hallables), hasta='jars' (corta despues de las barreras 1 y 2, sin servers)."""
    t0 = time.time()
    cat, cur = cargar()
    if sin_curado_deps:
        cur = dict(cur, deps_faltan={})
    fin = lambda ok, motivo="", **k: dict(ok=ok, motivo=motivo, segundos=time.time() - t0, **k)
    m_obj = None
    if nuevo or mundo:
        import mundos as M
        try:
            if nuevo:
                m_obj = M.nuevo(nuevo["nombre"], nuevo.get("combo") or combo, M.leer(), nuevo.get("ram_gb", 8),
                                nuevo.get("concepto", ""), nuevo.get("icono"))
                combo = m_obj["combo"]
            else:
                m_obj = M.uno(mundo)
                if m_obj["estado"] != "vivo":
                    return fin(False, f"{m_obj['nombre']} esta congelado: se juega como esta, no recibe mods (R-05)")
                if reemplazar:   # la tienda manda la lista entera (sacaron una carta del combo): sin combo de base
                    combo = None
                else:
                    if not cartas and not combo:
                        cartas = m_obj.get("cartas", [])
                    combo = combo or m_obj.get("combo")
        except M.Error as e:
            log(f"BLOQUEADO: {e}")
            return fin(False, str(e))
        if combo and not any(x["id"] == combo for x in cur["combos"]):
            return fin(False, f"no existe el combo '{combo}'")
        log(f"mundo {m_obj['nombre']} ({m_obj['id']}, :{m_obj['puerto']}): {'nuevo' if nuevo else 'cambio de mods'}, solo este mundo")
    elegidas = cartas_de(cur, cartas, combo)
    sumados = []
    for _vuelta in range(6):   # la barrera 1 puede sumar dependencias que el jar pide y Modrinth no declara
        try:
            n, slugs, todo = resolver(cat, cur, cartas, combo, list(slugs_extra) + sumados)
        except Bloqueado as e:
            log(f"BLOQUEADO: {e}")
            return fin(False, str(e))
        if saltear_dep:
            slugs = [s for s in slugs if s != saltear_dep]
        malos, avisos = choques_de(cat, slugs, elegidas, combo)
        for a in avisos:
            log(f"aviso: {a}")
        if malos and not saltear_choques:
            log(f"BLOQUEADO: {malos[0]}")
            return fin(False, " | ".join(malos))
        es = entradas(cat, slugs, todo)
        log(f"seleccion: {len(es)} mods ({sum(e['bytes'] for e in es) / 1e6:.0f} MB)")
        if solo_resolver:
            return fin(True, mods=len(es))
        try:
            al_cache_todos(es, log)
        except Exception as ex:
            log(f"BLOQUEADO: {ex}")
            return fin(False, str(ex))
        nuevos, motivo = ([], "") if saltear_jars else barrera_jars(cat, es, log, sin_proveedor)
        if motivo:
            log(f"BLOQUEADO: {motivo}")
            return fin(False, motivo)
        if not nuevos:
            break
        sumados += nuevos
    log(f"barreras 1 y 2 (jars y choques): bien en {time.time() - t0:.0f} s")
    if hasta == "jars":
        return fin(True, mods=len(es), sumados=sumados, es=es)
    lado_por_jar(es, log)
    malos = pruebas(es, log, cliente=cliente, tick=tick, datapack=datapack)
    if malos:
        log(f"NO SE PUBLICA: {' | '.join(malos)}")
        return fin(False, " | ".join(malos), fallo="pruebas")
    log(f"pruebas de server y de cliente: bien, {time.time() - t0:.0f} s desde la confirmacion")
    if antes_de_publicar:   # operar.py: avisa a los de adentro y apaga el server, asi el respaldo es con el mundo quieto
        antes_de_publicar()
    sh = next((x.get("shader") for x in cur["combos"] if x["id"] == combo), None) if combo else None
    shader = cat["versiones"][sh]["archivo"] if sh in cat["versiones"] else None
    if m_obj:
        if not nuevo:
            M.respaldar(m_obj, log)   # L1-38: la lista y el mundo de antes, para volver al de ayer
        m_obj = dict(m_obj, combo=combo, cartas=list(cartas))
        publicar(nombre or m_obj["nombre"], combo, es, log, shader, mundo=m_obj)
        (M.registrar if nuevo else M.actualizar)(m_obj)
    else:
        publicar(nombre or n, combo, es, log, shader)
    s = time.time() - t0
    log(f"listo en {s:.0f} s")
    return {"ok": True, "motivo": "", "segundos": s, "mundo": m_obj["id"] if m_obj else None}


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--combo")
    a.add_argument("--cartas", default="")
    a.add_argument("--nombre")
    a.add_argument("--activar", metavar="COMBO", help="dejar publicada una combinacion ya probada")
    a.add_argument("--solo-resolver", action="store_true")
    a.add_argument("--server", action="store_true", help="solo poner al dia el server de la tienda con lo publicado")
    a.add_argument("--arrancar", action="store_true", help="con --server: despues lo arranca en esta consola")
    a.add_argument("--preparar-fabric", metavar="SERVER_FABRIC", nargs="?", const="",
                   help="1.21.4: baja el lanzador de Fabric; si se da un server Fabric que anda, copia lo que ya bajo de Mojang")
    a.add_argument("--propio", choices=sorted(PROPIOS), help="con --server: el server propio de esa combinacion")
    a.add_argument("--mundo", help="S2: armar y publicar solo ese mundo de mundos.json; con --server, poner al dia su server")
    a.add_argument("--nuevo", metavar="NOMBRE", help="S2: crear un mundo nuevo con --combo (carpeta y puerto propios)")
    o = a.parse_args()
    if o.server and o.mundo:
        sincronizar_server(mundo=o.mundo); sys.exit(0)
    if o.mundo or o.nuevo:
        r = armar([c for c in o.cartas.split(",") if c], o.combo, o.nombre, mundo=o.mundo,
                  nuevo={"nombre": o.nuevo, "combo": o.combo} if o.nuevo else None)
        sys.exit(0 if r["ok"] else 1)
    if o.preparar_fabric is not None:
        preparar_fabric(o.preparar_fabric or None); sys.exit(0)
    if o.activar:
        sys.exit(0 if activar(o.activar) else 1)
    if o.server:
        sincronizar_server(propio=o.propio)
        if o.arrancar:  # la consola queda en el server: se cierra escribiendo stop
            sys.exit(subprocess.call(comando_server(), cwd=SERVER))
        sys.exit(0)
    r = armar([c for c in o.cartas.split(",") if c], o.combo, o.nombre, solo_resolver=o.solo_resolver)
    sys.exit(0 if r["ok"] else 1)
