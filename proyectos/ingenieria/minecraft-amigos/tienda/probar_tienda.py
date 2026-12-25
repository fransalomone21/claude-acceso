"""Sabotajes y controles de la tienda (L1-10, L1-06, L1-03). Cada caso dice QUE LLEGO y POR QUE dio su resultado.

  python probar_tienda.py            (1.21.1: la tienda en :8765; tarda ~2 minutos: arranca servers de prueba)
  TIENDA_VERSION=1.21.4 python probar_tienda.py   (la del mundo con Agus, en :8766; S2 con Mutant Monsters sin Puzzles Lib)

Casos:
  S1  una seleccion con Tough As Nails queda BLOQUEADA por la lista de castigos y lista.json no cambia     (L1-10)
  S2  una seleccion a la que le falta una dependencia (Cataclysm sin lionfish-api) NO arranca y no se publica (L1-06)
  C1  control positivo: la combinacion liviana arranca y se publica                                          (L1-05)
  S3  una instancia con un jar de mas, uno de menos y uno cambiado da ROJO nombrando los tres                 (L1-03)
  C2  despues de sincronizar, la misma instancia da VERDE y el de mas quedo en mods_fuera_de_pack             (L1-03)
  S4  el verificador con el pack inalcanzable no da verde (sale 2)
  -- las cuatro barreras de la compatibilidad (S1 de Minecraft Casa, 2026-11-30); cada una en rojo por SU motivo --
  S5  Cosmicore + Galosphere: frena la lista de choques, sin arrancar nada                                 (L1-22)
  S6  Iron's Spells sin deps_faltan y sin quien de irons_lib: frena la lectura de jars                     (L1-21)
  C6  lo mismo con irons-lib en el catalogo: la lectura de jars la suma sola y pasa                       (L1-21)
  S7  Reese's + Sodium Options API sin la lista de choques: frena el incompatible declarado en el jar      (L1-23)
  S8  Cosmicore + Galosphere sin la lista de choques: el server arranca y frena la prueba de cliente       (L1-24)
  S9  un datapack que recorre 2434 entidades 200 veces por tick (Deeper Dark sin el freno): frena el tick  (L1-37)
  C3  control: Apretundo (combo todo) se publica con las dos pruebas, cronometrado                         (L1-02: 360 s)
  C4  control: Mundo conejito (granja-bichos) se publica con las dos pruebas                               (L1-02)
  -- mundos y servers (S2 de Minecraft Casa, 2026-11-30): python probar_tienda.py --mundos (~10 min) --
  S10 publicar un mundo pisando la lista de otro: el control de los otros mundos da ROJO nombrandolo      (L1-49)
  S11 prender un server con la memoria libre debajo de lo que pide + 2 GB: avisa y no prende            (L1-52)
  C5  crear un mundo nuevo por la API (combo liviana): carpeta y puerto propios, los otros intactos       (L1-51)
  C6m prenderlo por la API y entrar con la prueba de cliente (fran aparece en el server)                  (L1-51)
  S12 volver al de ayer con el server prendido: se niega                                                  (L1-38)
  C7  cambiarle un mod por la API: una sola prueba de server, los otros mundos intactos, respaldo hecho  (L1-49, L1-38)
  C8  volver al de ayer: la lista queda igual (SHA-1) a la de antes del cambio                            (L1-38)
  C9  la lista de conejito sirve tal cual a su instancia de Prism (verificar-instancia en verde)          (L1-50)
  Al final el mundo de prueba se aparta (no se borra) y mundos.json vuelve a como estaba.
  Solo los nuevos: python probar_tienda.py --barreras ; solo los de la tienda: --tienda
"""
import hashlib, json, os, shutil, subprocess, sys, tempfile, time, urllib.request

import armar as A
import mundos as M
from perfil import P, VERSION

TIENDA = os.path.dirname(os.path.abspath(__file__))
PACK = f"http://localhost:{P['puerto_web']}/pack/lista.json"
# S2: una carta y una dependencia obligatoria suya que el server pide al arrancar, por version
S2 = {"1.21.1": ("cataclysm", "lionfish-api", "lionfish"), "1.21.4": ("mutantes", "puzzles-lib", "puzzles")}[VERSION]
resultados = []


def caso(nombre, ok, llego):
    resultados.append((nombre, ok))
    print(f"[{'OK' if ok else 'MAL'}] {nombre} -- {llego}")


def huella():
    p = os.path.join(A.PUBLICADO, "lista.json")
    return hashlib.sha1(open(p, "rb").read()).hexdigest() if os.path.exists(p) else None


def ps(script, *args):
    r = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", os.path.join(TIENDA, script), *args],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout + r.stderr).strip()


def linea_previo(exe, mundo):
    """La linea del comando previo de Prism: la unica fuente es el exe (--linea-previo), que la deja en un archivo al lado."""
    arch = os.path.join(os.path.dirname(exe), "linea-previo.txt")
    if os.path.exists(arch):
        os.remove(arch)
    if os.path.exists(exe):
        subprocess.run([exe, "--linea-previo", mundo], capture_output=True, timeout=60)
    return open(arch, encoding="utf-8").read().strip() if os.path.exists(arch) else ""


def pack_prendido():
    import socket
    try:
        socket.create_connection(("127.0.0.1", P["puerto_web"]), timeout=2).close()
        return True
    except OSError:
        return False


def main():
    """La prueba construye su precondicion (el pack en :8765) y deja todo como estaba: lo publicado se guarda
    antes y se devuelve al final (2026-11-25: dejaba publicada la Liviana encima de la combinacion de Fran)."""
    import time
    copia = tempfile.mkdtemp(prefix="tienda-publicado-")
    habia = os.path.isdir(A.PUBLICADO)   # la 1.21.4 puede no tener nada publicado todavia: se devuelve igual, vacia
    if habia:
        shutil.copytree(A.PUBLICADO, os.path.join(copia, "p"))
    registro = open(M.REGISTRO, "rb").read() if os.path.exists(M.REGISTRO) else None
    servidor = None
    if not pack_prendido():
        servidor = subprocess.Popen([sys.executable, os.path.join(TIENDA, "tienda.py")], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(30):
            if pack_prendido():
                break
            time.sleep(0.5)
    try:
        return casos()
    finally:
        shutil.rmtree(A.PUBLICADO, ignore_errors=True)
        if habia:
            shutil.copytree(os.path.join(copia, "p"), A.PUBLICADO)
        shutil.rmtree(copia, ignore_errors=True)
        if registro is not None:
            open(M.REGISTRO, "wb").write(registro)
        print(f"lo publicado volvio a como estaba: {huella()}; mundos.json {hashlib.sha1(registro).hexdigest()[:12] if registro else 'no habia'}")
        if servidor:
            servidor.kill()


def datapack_sin_freno(dir_):
    """S9: lo que hacia Deeper Dark en Vegeta antes del freno (2434 entidades recorridas ~69 veces por tick), como
    datapack de 1.21.1. Se arma con json.dump y texto plano, no a mano en un .zip."""
    dp = os.path.join(dir_, "sabotaje-tick")
    for d in ("data/minecraft/tags/function", "data/sabotaje/function"):
        os.makedirs(os.path.join(dp, *d.split("/")), exist_ok=True)
    json.dump({"pack": {"pack_format": 48, "description": "sabotaje L1-37"}}, open(os.path.join(dp, "pack.mcmeta"), "w"))
    json.dump({"values": ["sabotaje:cargar"]}, open(os.path.join(dp, "data", "minecraft", "tags", "function", "load.json"), "w"))
    json.dump({"values": ["sabotaje:tick"]}, open(os.path.join(dp, "data", "minecraft", "tags", "function", "tick.json"), "w"))
    f = os.path.join(dp, "data", "sabotaje", "function")
    open(os.path.join(f, "cargar.mcfunction"), "w").write(
        "scoreboard objectives add sab dummy\nforceload add 0 0\n"
        "execute unless score n sab matches 2434.. run function sabotaje:llenar\n")
    open(os.path.join(f, "llenar.mcfunction"), "w").write(
        "summon armor_stand 0 200 0 {NoGravity:1b,Invisible:1b,Tags:[\"s\"]}\nscoreboard players add n sab 1\n"
        "execute if score n sab matches ..2433 run function sabotaje:llenar\n")
    # 69 recorridas (lo que se midio en Vegeta) dan 26,9 ms en la note: debajo del tope, porque Deeper Dark hacia mas
    # por entidad (21 s de atraso en Vegeta). Con 200: 57,2 ms y 'Can't keep up', como en Vegeta (medido 2026-11-30)
    open(os.path.join(f, "tick.mcfunction"), "w").write("execute as @e[tag=s,limit=200] run tag @e[tag=s] add x\n")
    return dp


def barreras():
    """S5-S9, C6, C3, C4: las cuatro barreras de la compatibilidad, cada sabotaje con el motivo que tiene que dar."""
    import time
    log = []
    sin_server = lambda: not any("server de prueba" in l or "prueba de cliente" in l for l in log)
    base = huella()

    log.clear()
    r = A.armar(combo="liviana", slugs_extra=["cosmicore", "galosphere"], log=log.append)
    caso("S5 Cosmicore+Galosphere: frena la lista de choques (L1-22)",
         not r["ok"] and "choque conocido cosmicore + galosphere" in r["motivo"] and sin_server() and huella() == base,
         f"motivo: {r['motivo'][:110]!r}; arranco algo: {not sin_server()}; lista.json {'igual' if huella() == base else 'CAMBIO'}")

    log.clear()
    r = A.armar(cartas=["hechizos"], sin_curado_deps=True, sin_proveedor=("irons_lib",), log=log.append)
    caso("S6 dependencia que Modrinth no declara: frena la lectura de jars (L1-21)",
         not r["ok"] and "L1-21" in r["motivo"] and "irons_lib" in r["motivo"] and sin_server() and huella() == base,
         f"motivo: {r['motivo'][:140]!r}; arranco algo: {not sin_server()}")
    log.clear()
    r = A.armar(cartas=["hechizos"], sin_curado_deps=True, hasta="jars", log=log.append)
    caso("C6 la lectura de jars suma irons-lib sola", r["ok"] and "irons-lib" in (r.get("sumados") or []),
         f"sumados: {r.get('sumados')}")

    log.clear()
    r = A.armar(combo="liviana", slugs_extra=["reeses-sodium-options", "sodium-options-api"], saltear_choques=True, log=log.append)
    caso("S7 incompatible declarado en el jar (L1-23)",
         not r["ok"] and "L1-23" in r["motivo"] and "incompatible con sodiumoptionsapi" in r["motivo"] and sin_server(),
         f"motivo: {r['motivo'][:140]!r}; arranco algo: {not sin_server()}")

    log.clear()
    r = A.armar(combo="liviana", slugs_extra=["cosmicore", "galosphere"], saltear_choques=True, tick=False, log=log.append)
    srv = next((l for l in log if "server de prueba: arranco" in l), "")
    caso("S8 Cosmicore+Galosphere sin la lista: frena la prueba de cliente (L1-24)",
         not r["ok"] and "Caught exception during event" in r["motivo"] and "cosmicore" in r["motivo"].lower() and bool(srv) and huella() == base,
         f"server: {srv or 'NO ARRANCO'}; motivo: {r['motivo'][:160]!r}")

    log.clear()
    tmp = tempfile.mkdtemp(prefix="sabotaje-tick-")
    r = A.armar(combo="liviana", cliente=False, datapack=datapack_sin_freno(tmp), log=log.append)
    shutil.rmtree(tmp, ignore_errors=True)
    caso("S9 datapack sin freno: frena el presupuesto de tick (L1-37)",
         not r["ok"] and "presupuesto de tick (L1-37): mediana" in r["motivo"] and huella() == base,
         f"motivo: {r['motivo'][:160]!r}")

    for nombre, combo, req in (("C3 Apretundo (todo)", "todo", "L1-02: <= 360 s"), ("C4 Mundo conejito (granja-bichos)", "granja-bichos", "L1-02")):
        log.clear()
        r = A.armar(combo=combo, log=log.append)
        lineas = [l for l in log if any(k in l for k in ("server de prueba", "prueba de cliente: cargo", "tick mediana", "listo en"))]
        caso(f"{nombre} se publica con las dos pruebas", r["ok"] and r["segundos"] <= 360,
             f"{r['segundos']:.0f} s ({req}); " + " | ".join(lineas) + (f"; motivo: {r['motivo'][:200]!r}" if not r["ok"] else ""))


def huellas_publicado(salvo=()):
    """SHA-1 de cada lista publicada (lista.json, combo-*, mundo-*), salvo las del mundo que se toca."""
    return {f: hashlib.sha1(open(os.path.join(A.PUBLICADO, f), "rb").read()).hexdigest()
            for f in sorted(os.listdir(A.PUBLICADO)) if f.endswith(".json") and f not in salvo}


def distintos(antes, despues):
    return sorted(f for f in set(antes) | set(despues) if antes.get(f) != despues.get(f))


def api(ruta, cuerpo=None, tope=600):
    url = f"http://127.0.0.1:{P['puerto_web']}{ruta}"
    req = urllib.request.Request(url, data=json.dumps(cuerpo).encode() if cuerpo is not None else None,
                                 headers={"Content-Type": "application/json"}, method="POST" if cuerpo is not None else "GET")
    try:
        with urllib.request.urlopen(req, timeout=tope) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b"{}")


def armar_por_api(pedido, tope=600):
    """POST /api/armar y espera /api/estado; devuelve (resultado, log)."""
    code, _ = api("/api/armar", dict(pedido, quien="fran"))
    if code != 202:
        return {"ok": False, "motivo": f"/api/armar respondio {code}"}, []
    t0 = time.time()
    while time.time() - t0 < tope:
        time.sleep(3)
        _, e = api("/api/estado")
        if e.get("resultado") is not None and not e.get("ocupado"):
            return e["resultado"], e["log"]
    return {"ok": False, "motivo": f"el armado no termino en {tope} s"}, []


def mundos_casos():
    """S10-S12, C5-C9: un server por mundo, crear, entrar, cambiar sin tocar los otros, respaldo y volver."""
    import cliente as C
    code, est = api("/api/mundos")
    if code != 200:   # una tienda.py vieja prendida no tiene la API: se dice, no se simula
        caso("C5 /api/mundos responde", False, f"respondio {code}: hay una tienda.py vieja en :{P['puerto_web']}? cerrarla")
        return
    base = huellas_publicado()

    # S10: publicar el mundo de prueba con el sabotaje que pisa la lista de conejito -> el control lo nombra
    falso = M.nuevo("Sabotaje S10", "liviana", M.leer())
    es = json.load(open(M.lista_de("conejito"), encoding="utf-8"))["mods"][:3]
    guardado = open(M.lista_de("conejito"), "rb").read()
    A._SABOTAJE_TOCAR = "mundo-conejito.json"
    try:
        A.publicar("sabotaje", "liviana", es, lambda m: None, mundo=falso)
    finally:
        A._SABOTAJE_TOCAR = None
    d = distintos(base, huellas_publicado(salvo=(f"mundo-{falso['id']}.json",)))
    caso("S10 publicar pisando otro mundo: el control lo nombra (L1-49)", d == ["mundo-conejito.json"], f"distintos: {d}")
    open(M.lista_de("conejito"), "wb").write(guardado)
    os.remove(M.lista_de(falso["id"]))
    caso("S10b deshecho: los otros mundos volvieron", not distintos(base, huellas_publicado()), "huellas comparadas")

    # S11: memoria insuficiente (libre falsa de 1 GB): avisa y no prende ni toca el server
    mods_antes = sorted(os.listdir(os.path.join(M.carpeta(M.uno("conejito")), "mods")))
    log = []
    r = M.prender("conejito", log.append, libre=1.0)
    caso("S11 sin memoria: avisa y no prende (L1-52)",
         not r["ok"] and "no entra" in r["motivo"] and not M.escucha(25570)
         and sorted(os.listdir(os.path.join(M.carpeta(M.uno("conejito")), "mods"))) == mods_antes,
         f"motivo: {r['motivo'][:120]!r}; escucha :25570: {M.escucha(25570)}")

    # C5: crear un mundo nuevo por la API
    r, log = armar_por_api({"nuevo": True, "nombre": "Prueba S2", "combo": "liviana", "ram_gb": 4})
    mid = r.get("mundo")
    m = M.uno(mid) if mid else None
    pruebas = [l for l in log if "server de prueba: arranco" in l]
    d = distintos(base, huellas_publicado(salvo=(f"mundo-{mid}.json",)))
    caso("C5 mundo nuevo por la API (L1-51)",
         r["ok"] and m and m["puerto"] not in (25565, 25566, 25567, 25568, 25570) and os.path.exists(M.lista_de(mid))
         and len(pruebas) == 1 and not d,
         f"{mid} :{m and m['puerto']} carpeta {m and m['carpeta']}; {r.get('segundos', 0):.0f} s; pruebas de server: {len(pruebas)}; "
         f"otros cambiados: {d}; motivo: {r.get('motivo', '')[:120]!r}")
    if not m:
        return

    try:
        # C6m: prenderlo por la API y entrar
        code, rp = api(f"/api/server/{mid}/prender", {})
        caso("C6m prender por la API", code == 200 and rp["ok"] and M.escucha(m["puerto"]), f"{code} {rp.get('motivo', '')} {rp.get('log')}")
        code, est = api("/api/mundos")
        yo = next((x for x in est.get("mundos", []) if x["id"] == mid), {})
        es = json.load(open(M.lista_de(mid), encoding="utf-8"))["mods"]
        log = []
        ok, motivo = C.probar(es, A.CACHE, log.append, server=f"127.0.0.1:{m['puerto']}", entro=lambda: C.CUENTA in M.jugadores(m))
        caso("C6m entrar con la prueba de cliente (L1-51)", ok and yo.get("prendido"),
             f"/api/mundos prendido={yo.get('prendido')}; {' | '.join(l for l in log if 'entro' in l or 'cargo' in l) or motivo}")

        # S12: volver con el server prendido se niega
        code, rv = api(f"/api/mundos/{mid}/volver", {"quien": "fran"})
        caso("S12 volver con el server prendido se niega (L1-38)", code == 409 and "prendido" in rv.get("motivo", ""), f"{code} {rv.get('motivo')!r}")
    finally:
        code, ra = api(f"/api/server/{mid}/apagar", {})
        caso("C6m apagar por la API", code == 200 and not M.escucha(m["puerto"]), f"{code} {ra.get('motivo', '')} {ra.get('log')}")

    # C7: cambiarle un mod: solo su prueba, los otros intactos, respaldo hecho
    lista_antes = hashlib.sha1(open(M.lista_de(mid), "rb").read()).hexdigest()
    base = huellas_publicado(salvo=(f"mundo-{mid}.json",))
    r, log = armar_por_api({"mundo": mid, "cartas": ["brujula"]})
    pruebas = [l for l in log if "server de prueba: arranco" in l]
    d = distintos(base, huellas_publicado(salvo=(f"mundo-{mid}.json",)))
    nueva = json.load(open(M.lista_de(mid), encoding="utf-8"))
    caso("C7 cambiar un mundo sin re-probar los otros (L1-49) y con respaldo (L1-38)",
         r["ok"] and len(pruebas) == 1 and not d and len(M.respaldos(mid)) == 1
         and any(e["slug"] == "explorers-compass" for e in nueva["mods"]),
         f"{r.get('segundos', 0):.0f} s; pruebas de server: {len(pruebas)}; otros cambiados: {d}; respaldos: {len(M.respaldos(mid))}; motivo: {r.get('motivo', '')[:120]!r}")

    # C8: volver al de ayer
    code, rv = api(f"/api/mundos/{mid}/volver", {"quien": "fran"})
    despues = hashlib.sha1(open(M.lista_de(mid), "rb").read()).hexdigest()
    caso("C8 volver al de ayer deja la lista de antes (L1-38)",
         code == 200 and despues == lista_antes and os.path.isdir(os.path.join(M.carpeta(m), m["nivel"])),
         f"{code}; SHA-1 antes del cambio {lista_antes[:12]}, despues de volver {despues[:12]}")

    # C9: la lista de un mundo es lo que lee su instancia (L1-50: cada instancia trae solo lo de su mundo)
    inst = os.path.join(C.PRISM_DIR, "instances", "Conejito 1.21.1", ".minecraft", "mods")
    # se miden los mods, no el comando previo: la instancia todavia lee combo-granja-bichos.json (legado) hasta la S3, y
    # el verificador da 1 por eso aun con 0 diferencias (2026-11-30, primera corrida)
    rc, out = ps("verificar-instancia.ps1", "-Mundo", "conejito", "-Pack", f"http://localhost:{P['puerto_web']}/pack/mundo-conejito.json", "-Mods", inst)
    caso("C9 /pack/mundo-conejito.json contra la instancia Conejito (L1-50)",
         rc in (0, 1) and "de mas: 0 | faltan: 0 | distintos: 0" in out, out.splitlines()[0] if out else "sin salida")

    aparte = M.apartar(mid)
    caso("C5b el mundo de prueba se aparta, no se borra", os.path.isdir(aparte) and not any(x["id"] == mid for x in M.leer()), aparte)


def casos():
    if "--mundos" in sys.argv:
        mundos_casos()
        mal = [n for n, ok in resultados if not ok]
        print(f"\n{len(resultados) - len(mal)} de {len(resultados)} casos bien" + (f"; MAL: {mal}" if mal else ""))
        return 1 if mal else 0
    if "--barreras" in sys.argv:
        barreras()
        mal = [n for n, ok in resultados if not ok]
        print(f"\n{len(resultados) - len(mal)} de {len(resultados)} casos bien" + (f"; MAL: {mal}" if mal else ""))
        return 1 if mal else 0
    log = []
    # C1 primero: deja publicado un pack conocido (la liviana) sobre el que miden los demas
    r = A.armar(combo="liviana", log=log.append)
    caso("C1 liviana se publica", r["ok"], f"server de prueba: {next((l for l in log if 'server de prueba' in l), 'sin linea')}")
    base = huella()

    log.clear()
    r = A.armar(combo="liviana", slugs_extra=["tough-as-nails"], log=log.append)
    caso("S1 Tough As Nails bloqueado", (not r["ok"]) and "castigos" in r["motivo"] and huella() == base,
         f"motivo: {r['motivo']!r}; lista.json {'igual' if huella() == base else 'CAMBIO'}; corrio server de prueba: {any('server de prueba' in l for l in log)}")

    log.clear()
    carta, dep, clave = S2
    # saltear_jars: la lectura de jars ya frena esto antes (S6); aca se prueba que el SERVER tambien lo frena (L1-06)
    r = A.armar(cartas=[carta], nombre="sabotaje", saltear_dep=dep, saltear_jars=True, cliente=False, tick=False, log=log.append)
    llego = any("server de prueba: NO arranco" in l for l in log)
    caso(f"S2 dependencia faltante ({dep}) no se publica", (not r["ok"]) and llego and clave in r["motivo"].lower() and huella() == base,
         f"server de prueba: {next((l for l in log if 'server de prueba' in l), 'NO CORRIO')}; lista.json {'igual' if huella() == base else 'CAMBIO'}")

    # S3/C2 sobre una copia de mods sincronizada desde cero
    # una instancia entera (instance.cfg + .minecraft/mods): verificar-instancia.ps1 exige tambien el comando previo, y la
    # linea buena es la que dice Minecraft.exe (--linea-previo): un comando previo viejo (el sincronizador contra el pack
    # generico) es rojo. Con una carpeta mods suelta daba rojo con 0 diferencias (C2a/C2b, 2026-11-30). La prueba entera
    # del comando previo (--previo, sin Casa, la curacion) esta en probar_previo.py.
    tmp = tempfile.mkdtemp(prefix="tienda-prueba-")
    mods = os.path.join(tmp, ".minecraft", "mods")
    exe = os.path.join(TIENDA, "lanzador", "Minecraft.exe")
    open(os.path.join(tmp, "instance.cfg"), "w", encoding="utf-8").write("[General]\n" + linea_previo(exe, "apretundo") + "\n")
    extra = ["-Mundo", "apretundo", "-Exe", exe]
    rc, out = ps("sincronizar.ps1", "-Pack", PACK, "-Mods", mods)
    rc0, out0 = ps("verificar-instancia.ps1", "-Pack", PACK, "-Mods", mods, *extra)
    caso("C2a instancia recien sincronizada da verde", rc0 == 0, out0.splitlines()[0] if out0 else "sin salida")
    jars = sorted(f for f in os.listdir(mods) if f.endswith(".jar"))
    open(os.path.join(mods, "mod-de-mas-sabotaje.jar"), "wb").write(b"no soy un mod")
    os.remove(os.path.join(mods, jars[0]))
    with open(os.path.join(mods, jars[1]), "ab") as f:
        f.write(b"x")
    rc1, out1 = ps("verificar-instancia.ps1", "-Pack", PACK, "-Mods", mods, *extra)
    vio = all(k in out1 for k in ("DE MAS: mod-de-mas-sabotaje.jar", f"FALTA: {jars[0]}", f"DISTINTO: {jars[1]}"))
    caso("S3 de mas, de menos y distinto dan rojo", rc1 == 1 and vio, " | ".join(l.strip() for l in out1.splitlines()[:4]))
    rc2, out2 = ps("sincronizar.ps1", "-Pack", PACK, "-Mods", mods)
    rc3, out3 = ps("verificar-instancia.ps1", "-Pack", PACK, "-Mods", mods, *extra)
    apartado = os.path.exists(os.path.join(tmp, ".minecraft", "mods_fuera_de_pack", "mod-de-mas-sabotaje.jar"))
    caso("C2b sincronizar lo deja igual al pack", rc3 == 0 and apartado, f"{out2.splitlines()[-1] if out2 else ''} || {out3.splitlines()[0] if out3 else ''}")

    rc4, out4 = ps("verificar-instancia.ps1", "-Pack", "http://127.0.0.1:9/pack/lista.json", "-Mods", mods, *extra)
    caso("S4 pack inalcanzable no da verde", rc4 == 2, out4.splitlines()[0] if out4 else "sin salida")
    shutil.rmtree(tmp, ignore_errors=True)

    mal = [n for n, ok in resultados if not ok]
    if "--tienda" not in sys.argv:   # --tienda: solo C1, S1-S4 y C2 (sin las barreras, ~15 min menos)
        barreras()
    mal = [n for n, ok in resultados if not ok]
    print(f"\n{len(resultados) - len(mal)} de {len(resultados)} casos bien" + (f"; MAL: {mal}" if mal else ""))
    return 1 if mal else 0


if __name__ == "__main__":
    sys.exit(main())
