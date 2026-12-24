"""Prueba del comando previo de Prism (L1-03, L1-04, L1-26, L1-50; docs/20-plan-hasta-terminar.md, incremento 1).

El dueno de la puesta al dia al abrir es Minecraft.exe: Prism corre `Minecraft.exe --previo <mundo> <.minecraft>` antes de
abrir el juego, y la linea que lo dice la da `Minecraft.exe --linea-previo <mundo>` (nadie mas la arma).

Se prueba sobre una COPIA de la instancia de Apretundo (no la real), corriendo la linea como la correria Prism: variables
expandidas, desescapada del INI de Qt y partida con la regla de QProcess::splitCommand (comillas, sin escapes de barra).
Lo que esta prueba NO puede ver --que Prism la parta igual-- lo cierra el control con el juego real (el previo.txt que deja
el exe cuando Prism lo corre de verdad, y el "joined" del log del server).

  L   la linea de --linea-previo tiene la forma que Prism entiende (se parte en 4 argumentos: exe, --previo, mundo, carpeta)
  C0  control positivo: la instancia copiada con la linea canonica da VERDE en verificar-instancia
  F   un jar sacado y uno de mas: la linea los arregla (vuelve el jar, el de mas va a mods_fuera_de_pack, sale 0)
  SA  sabotaje: la linea vieja escrita a mano -> verificar-instancia ROJO por 'COMANDO PREVIO' y con 0 diferencias de mods
  SB  sabotaje: la linea de OTRO mundo -> el jar NO vuelve (la prueba funcional da rojo por el mundo equivocado)
  SC  sabotaje: sin Casa (el mismo exe con el puerto cerrado) -> sale 0 y no toca mods/
  D   el programa cura solo una instancia real con la linea vieja (semaforo: AVISO que la nombra) y despues da VERDE
Uso: python tienda/probar_previo.py [ruta\\Minecraft.exe]"""
import json, os, re, shutil, subprocess, sys, tempfile, time, urllib.request

AQUI = os.path.dirname(os.path.abspath(__file__))
EXE = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(AQUI, "lanzador", "Minecraft.exe")
CASA = "http://127.0.0.1:8765"
INSTANCIAS = os.path.join(os.environ.get("APPDATA", ""), "PrismLauncher", "instances")
REAL = os.path.join(INSTANCIAS, "Tienda 1.21.1")
MUNDO, OTRO = "apretundo", "conejito"
resultados = []


def caso(nombre, ok, llego):
    resultados.append((nombre, ok))
    print(f"[{'OK ' if ok else 'MAL'}] {nombre}\n       llego: {llego}", flush=True)


def salteado(nombre, motivo):
    resultados.append((nombre, None))
    print(f"[SKIP] {nombre}: {motivo}", flush=True)


def get(url):
    with urllib.request.urlopen(url, timeout=20) as r:
        return r.read().decode("utf-8", "replace")


def ps(script, *args, timeout=600):
    r = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", os.path.join(AQUI, script), *args],
                       capture_output=True, text=True, timeout=timeout)
    return r.returncode, (r.stdout or "") + (r.stderr or "")


def qt_split(cmd):
    """QProcess::splitCommand: espacios separan salvo entre comillas; no hay escapes de barra invertida."""
    args, tmp, cuantas, dentro = [], "", 0, False
    for c in cmd:
        if c == '"':
            cuantas += 1
            if cuantas == 3:
                cuantas = 0
                tmp += c
            continue
        if cuantas:
            if cuantas == 1:
                dentro = not dentro
            cuantas = 0
        if not dentro and c.isspace():
            if tmp:
                args.append(tmp)
                tmp = ""
        else:
            tmp += c
    if tmp:
        args.append(tmp)
    return args


def argv_de(linea, mc):
    """De 'PreLaunchCommand=<escapado>' a los argumentos que recibe el proceso, como lo hace Prism."""
    valor = linea.split("=", 1)[1]
    valor = valor.replace('\\"', '"').replace("\\\\", "\\")   # el INI de Qt
    return qt_split(valor.replace("$INST_MC_DIR", mc))


def linea_de(exe, mundo):
    """Lo que dice el exe para ese mundo (el archivo que deja al lado, que es el canal confiable de un exe de ventanas)."""
    arch = os.path.join(os.path.dirname(exe), "linea-previo.txt")
    if os.path.exists(arch):
        os.remove(arch)
    r = subprocess.run([exe, "--linea-previo", mundo], capture_output=True, text=True, timeout=60)
    txt = open(arch, encoding="utf-8").read().strip() if os.path.exists(arch) else ""
    return txt, r.returncode, (r.stdout or "").strip()


def previo_txt(exe):
    p = os.path.join(os.path.dirname(exe), "previo.txt")
    return open(p, encoding="utf-8").read().strip() if os.path.exists(p) else "(no hay previo.txt)"


def sha1(f):
    import hashlib
    h = hashlib.sha1()
    with open(f, "rb") as a:
        for b in iter(lambda: a.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest().upper()


def listado(mods):
    return sorted((n, os.path.getsize(os.path.join(mods, n))) for n in os.listdir(mods) if os.path.isfile(os.path.join(mods, n)))


def correr_linea(linea, mc):
    t = time.time()
    r = subprocess.run(argv_de(linea, mc), capture_output=True, text=True, timeout=900)
    return r.returncode, time.time() - t


def compilar_sin_casa(destino):
    """El MISMO programa con el puerto de la Casa cerrado (copia del fuente en una carpeta aparte; no toca el del repo)."""
    base = tempfile.mkdtemp(prefix="previo-sin-casa-")
    shutil.copytree(os.path.join(AQUI, "lanzador"), os.path.join(base, "lanzador"), ignore=shutil.ignore_patterns("*.exe", "*.txt", "*.log", "*.ini"))
    for x in ("iconos", "web"):
        shutil.copytree(os.path.join(AQUI, x), os.path.join(base, x))
    fuente = os.path.join(base, "lanzador", "Lanzador.cs")
    s = open(fuente, encoding="utf-8").read()
    n = s.count("const int PUERTO_CASA = 8765;")
    if n != 1:
        raise RuntimeError(f"no encuentro UNA vez 'const int PUERTO_CASA = 8765;' en Lanzador.cs ({n}): el sabotaje SC no sabotea nada")
    open(fuente, "w", encoding="utf-8").write(s.replace("const int PUERTO_CASA = 8765;", "const int PUERTO_CASA = 8799;"))
    r = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", os.path.join(base, "lanzador", "compilar.ps1"), "-Salida", destino],
                       capture_output=True, text=True, timeout=300)
    shutil.rmtree(base, ignore_errors=True)
    if r.returncode != 0 or not os.path.exists(destino):
        raise RuntimeError("no compilo la variante sin Casa: " + (r.stdout + r.stderr)[-300:])


def main():
    if not os.path.exists(EXE):
        print(f"[REVENTO] no existe {EXE}: compilar.ps1 primero")
        return 1
    try:
        pack = json.loads(get(f"{CASA}/pack/mundo-{MUNDO}.json"))
        get(f"{CASA}/api/mundos")
    except Exception as e:
        print(f"[REVENTO] la Casa no contesta en {CASA} (esta prueba corre en la note, con la Casa prendida): {e}")
        return 1
    libre_gb = shutil.disk_usage(os.path.dirname(REAL)).free / 1e9
    if not os.path.isdir(os.path.join(REAL, ".minecraft", "mods")) or libre_gb < 4:
        print(f"[REVENTO] falta la instancia {REAL} o el disco tiene {libre_gb:.1f} GB libres (hacen falta 4 para la copia)")
        return 1
    sha_pack = {m["archivo"]: m["sha1"].upper() for m in pack["mods"] if m.get("lado") != "server" and (m.get("tipo") or "mod") == "mod"}

    tmp = tempfile.mkdtemp(prefix="probar-previo-")
    mc = os.path.join(tmp, ".minecraft")
    mods = os.path.join(mc, "mods")
    cfg = os.path.join(tmp, "instance.cfg")
    sin_casa_exe = os.path.join(tempfile.mkdtemp(prefix="previo-exe-"), "Minecraft.exe")
    try:
        shutil.copytree(os.path.join(REAL, ".minecraft", "mods"), mods)
        linea, rc, so = linea_de(EXE, MUNDO)
        a = argv_de(linea, mc) if linea.startswith("PreLaunchCommand=") else []
        caso("L la linea se parte en exe, --previo, mundo y carpeta",
             len(a) == 4 and a[1] == "--previo" and a[2] == MUNDO and a[3] == mc and os.path.exists(a[0]) and "/" in a[0] and '\\"' in linea.split("=", 1)[1],
             f"rc={rc}; argumentos={a}; stdout {'igual al archivo' if so == linea else 'DISTINTO ('+so[:40]+')'}")
        if len(a) != 4:
            return 1
        escribir = lambda lineas: open(cfg, "w", encoding="utf-8", newline="\n").write("[General]\nOverrideCommands=true\n" + lineas + "\n")
        escribir(linea)
        # la instancia real de la note puede ir atras del pack (nadie la abrio): la copia se pone al dia con la misma linea
        rcp, segp = correr_linea(linea, mc)
        caso("P0 la copia se pone al dia con la linea (trae lo que le falte) y sale 0", rcp == 0 and " OK " in previo_txt(EXE) + " ",
             f"rc={rcp} en {segp:.1f} s; previo.txt: {previo_txt(EXE)[:150]}")
        rc0, out0 = ps("verificar-instancia.ps1", "-Mundo", MUNDO, "-Mods", mods, "-Exe", EXE)
        caso("C0 control: la instancia copiada con la linea canonica da verde", rc0 == 0 and "comando previo: bien" in out0, f"rc={rc0}; {out0.splitlines()[0] if out0 else 'sin salida'}")

        # F: un jar sacado y uno de mas
        jars = sorted(n for n in listado_nombres(mods) if n in sha_pack)
        j = jars[3]
        os.remove(os.path.join(mods, j))
        open(os.path.join(mods, "mod-de-mas-previo.jar"), "wb").write(b"no soy un mod")
        rcf, seg = correr_linea(linea, mc)
        volvio = os.path.exists(os.path.join(mods, j)) and sha1(os.path.join(mods, j)) == sha_pack[j]
        fuera = os.path.exists(os.path.join(mc, "mods_fuera_de_pack", "mod-de-mas-previo.jar"))
        rcv, outv = ps("verificar-instancia.ps1", "-Mundo", MUNDO, "-Mods", mods, "-Exe", EXE)
        caso("F un jar sacado y uno de mas: la linea los arregla y sale 0",
             rcf == 0 and volvio and fuera and rcv == 0 and "| OK |" in previo_txt(EXE),
             f"rc={rcf} en {seg:.1f} s; el jar {j} volvio={volvio}; el de mas fuera={fuera}; verificar rc={rcv}; previo.txt: {previo_txt(EXE)[:150]}")

        # SA: la linea vieja a mano
        vieja = 'powershell -NoProfile -ExecutionPolicy Bypass -File "$INST_DIR/sincronizar.ps1" -Pack http://10.147.20.2:8765/pack/lista.json -Mods "$INST_MC_DIR/mods"'
        escribir("PreLaunchCommand=" + vieja.replace("\\", "\\\\").replace('"', '\\"'))
        rca, outa = ps("verificar-instancia.ps1", "-Mundo", MUNDO, "-Mods", mods, "-Exe", EXE)
        caso("SA la linea vieja escrita a mano da rojo por el comando previo (y con 0 diferencias de mods)",
             rca == 1 and "COMANDO PREVIO ROTO" in outa and "de mas: 0 | faltan: 0 | distintos: 0" in outa,
             f"rc={rca}; {[l.strip()[:90] for l in outa.splitlines() if 'COMANDO' in l or 'pack' in l][:2]}")
        escribir(linea)

        # SB: la linea de otro mundo
        os.remove(os.path.join(mods, j))
        open(os.path.join(mods, "mod-de-mas-previo.jar"), "wb").write(b"no soy un mod")
        otra, _, _ = linea_de(EXE, OTRO)
        rcb, segb = correr_linea(otra, mc)
        volvio_b = os.path.exists(os.path.join(mods, j))
        caso(f"SB la linea de OTRO mundo ({OTRO}) NO trae el jar de {MUNDO}: la prueba funcional da rojo",
             rcb == 0 and not volvio_b and f" {OTRO} " in previo_txt(EXE),
             f"rc={rcb} en {segb:.1f} s; el jar {j} volvio={volvio_b}; previo.txt: {previo_txt(EXE)[:150]}")

        # SC: sin Casa
        try:
            compilar_sin_casa(sin_casa_exe)
            lsc, _, _ = linea_de(sin_casa_exe, MUNDO)
            antes = listado(mods)
            rcc, segc = correr_linea(lsc, mc)
            despues = listado(mods)
            caso("SC sin Casa (puerto cerrado): sale 0 en menos de 20 s y no toca mods/",
                 rcc == 0 and antes == despues and "SIN CASA" in previo_txt(sin_casa_exe) and segc < 20,
                 f"rc={rcc} en {segc:.1f} s; mods antes={len(antes)} despues={len(despues)} iguales={antes == despues}; previo.txt: {previo_txt(sin_casa_exe)[:120]}")
        except Exception as e:
            caso("SC sin Casa (puerto cerrado): sale 0 y no toca mods/", False, f"no se pudo armar el caso: {e}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
        shutil.rmtree(os.path.dirname(sin_casa_exe), ignore_errors=True)

    # D: el programa cura solo una instancia real con la linea vieja
    inst = os.path.join(INSTANCIAS, "Conejito 1.21.1")
    cfgr = os.path.join(inst, "instance.cfg")
    if not os.path.exists(cfgr):
        salteado("D el programa cura la linea vieja de una instancia real", "no existe Conejito 1.21.1 en esta maquina")
    elif subprocess.run(["tasklist", "/FI", "IMAGENAME eq prismlauncher.exe"], capture_output=True).stdout.lower().count(b"prismlauncher.exe"):
        salteado("D el programa cura la linea vieja de una instancia real", "Prism esta abierto (al cerrarse pisa instance.cfg)")
    else:
        canon, _, _ = linea_de(EXE, OTRO)
        original = open(cfgr, encoding="utf-8").read()
        antes_copias = set(f for f in os.listdir(inst) if f.startswith("instance.cfg.antes-"))
        try:
            lineas = [l for l in original.replace("\r\n", "\n").split("\n") if not l.startswith(("PreLaunchCommand=", "OverrideCommands="))]
            i = lineas.index("[General]") + 1 if "[General]" in lineas else 0
            lineas[i:i] = ["OverrideCommands=true", "PreLaunchCommand=" + "powershell -NoProfile -File \\\"$INST_DIR/sincronizar.ps1\\\" -Pack http://10.147.20.2:8765/pack/lista.json"]
            open(cfgr, "w", encoding="utf-8", newline="\n").write("\n".join(lineas))
            sem = os.path.join(os.path.dirname(EXE), "semaforo.txt")
            subprocess.run([EXE, "--semaforo"], capture_output=True, timeout=120)
            s1 = open(sem, encoding="utf-8").read() if os.path.exists(sem) else ""
            despues = open(cfgr, encoding="utf-8").read().replace("\r\n", "\n").split("\n")
            copias = [f for f in os.listdir(inst) if f.startswith("instance.cfg.antes-") and f not in antes_copias]
            subprocess.run([EXE, "--semaforo"], capture_output=True, timeout=120)
            s2 = open(sem, encoding="utf-8").read() if os.path.exists(sem) else ""
            ok = ("AVISO: Conejito 1.21.1" in s1 and canon in despues and "OverrideCommands=true" in despues and len(copias) == 1
                  and "VERDE: el comando previo de Prism esta bien" in s2 and "AVISO: Conejito" not in s2)
            caso("D el programa cura solo una instancia real con la linea vieja (AVISO que la nombra) y despues da verde", ok,
                 f"1.a vez: {[l[:110] for l in s1.splitlines() if 'comando previo' in l.lower() or 'Conejito' in l]}; linea canonica puesta={canon in despues}; copias={copias}; "
                 f"2.a vez: {[l[:80] for l in s2.splitlines() if 'comando previo' in l.lower()]}")
            for f in copias:
                os.remove(os.path.join(inst, f))
        except Exception as e:
            open(cfgr, "w", encoding="utf-8", newline="\n").write(original)
            caso("D el programa cura solo una instancia real", False, f"revento: {e} (cfg original devuelto)")

    mal = [n for n, ok in resultados if ok is False]
    sal = [n for n, ok in resultados if ok is None]
    print(f"\n{sum(1 for _, ok in resultados if ok)} de {len(resultados)} casos bien" + (f"; MAL: {mal}" if mal else "") + (f"; SALTEADOS: {sal}" if sal else ""))
    return 1 if mal else 0


def listado_nombres(mods):
    return [n for n in os.listdir(mods) if os.path.isfile(os.path.join(mods, n))]


if __name__ == "__main__":
    sys.exit(main())
