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
  Solo los nuevos: python probar_tienda.py --barreras ; solo los de la tienda: --tienda
"""
import hashlib, json, os, shutil, subprocess, sys, tempfile

import armar as A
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
        print(f"lo publicado volvio a como estaba: {huella()}")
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


def casos():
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
    # una instancia entera (instance.cfg + .minecraft/mods): desde el 2026-11-29 verificar-instancia.ps1 exige tambien el
    # comando previo bien escapado, y con una carpeta mods suelta daba rojo con 0 diferencias (C2a/C2b, 2026-11-30)
    tmp = tempfile.mkdtemp(prefix="tienda-prueba-")
    mods = os.path.join(tmp, ".minecraft", "mods")
    previo = 'powershell -NoProfile -ExecutionPolicy Bypass -File "$INST_DIR/sincronizar.ps1" -Pack ' + PACK + ' -Mods "$INST_MC_DIR/mods"'
    open(os.path.join(tmp, "instance.cfg"), "w", encoding="utf-8").write(
        "[General]\nPreLaunchCommand=" + previo.replace("\\", "\\\\").replace('"', '\\"') + "\n")
    rc, out = ps("sincronizar.ps1", "-Pack", PACK, "-Mods", mods)
    rc0, out0 = ps("verificar-instancia.ps1", "-Pack", PACK, "-Mods", mods)
    caso("C2a instancia recien sincronizada da verde", rc0 == 0, out0.splitlines()[0] if out0 else "sin salida")
    jars = sorted(f for f in os.listdir(mods) if f.endswith(".jar"))
    open(os.path.join(mods, "mod-de-mas-sabotaje.jar"), "wb").write(b"no soy un mod")
    os.remove(os.path.join(mods, jars[0]))
    with open(os.path.join(mods, jars[1]), "ab") as f:
        f.write(b"x")
    rc1, out1 = ps("verificar-instancia.ps1", "-Pack", PACK, "-Mods", mods)
    vio = all(k in out1 for k in ("DE MAS: mod-de-mas-sabotaje.jar", f"FALTA: {jars[0]}", f"DISTINTO: {jars[1]}"))
    caso("S3 de mas, de menos y distinto dan rojo", rc1 == 1 and vio, " | ".join(l.strip() for l in out1.splitlines()[:4]))
    rc2, out2 = ps("sincronizar.ps1", "-Pack", PACK, "-Mods", mods)
    rc3, out3 = ps("verificar-instancia.ps1", "-Pack", PACK, "-Mods", mods)
    apartado = os.path.exists(os.path.join(tmp, ".minecraft", "mods_fuera_de_pack", "mod-de-mas-sabotaje.jar"))
    caso("C2b sincronizar lo deja igual al pack", rc3 == 0 and apartado, f"{out2.splitlines()[-1] if out2 else ''} || {out3.splitlines()[0] if out3 else ''}")

    rc4, out4 = ps("verificar-instancia.ps1", "-Pack", "http://127.0.0.1:9/pack/lista.json", "-Mods", mods)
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
