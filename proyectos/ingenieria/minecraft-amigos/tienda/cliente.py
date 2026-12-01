"""Barrera 4 de la compatibilidad: la prueba de cliente (L1-24), en paralelo con el server de prueba (L1-02).

La note abre una instancia de prueba de Prism con los mods de cliente de la seleccion, espera a que la carga termine
('Game took N seconds to start' en latest.log), mira debug.log -- NO latest.log: ahi no sale (leccion del 2026-11-29,
Cosmicore con Galosphere) -- buscando 'Caught exception during event', y la cierra. Sin jugador ni server.

  instancia: %APPDATA%\\PrismLauncher\\instances\\Prueba cliente <mc>  (la arma sola; mods por enlace duro desde el cache)
  cuenta: la sin conexion de la note (fran); R-01: la sesion no crea cuentas
"""
import os, re, shutil, subprocess, time

from perfil import P

PRISM_DIR = os.path.join(os.environ.get("APPDATA", ""), "PrismLauncher")
PRISM_EXE = next((p for p in (os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs", "PrismLauncher", "prismlauncher.exe"),
                              os.path.join(os.environ.get("ProgramFiles", ""), "PrismLauncher", "prismlauncher.exe"))
                  if os.path.exists(p)), None)
NOMBRE = f"Prueba cliente {P['mc']}"
INST = os.path.join(PRISM_DIR, "instances", NOMBRE)
MC_DIR = os.path.join(INST, ".minecraft")
CUENTA = os.environ.get("TIENDA_CUENTA_PRUEBA", "fran")
TOPE_S = 300
FALLA = "Caught exception during event"


def _instancia(memoria_mb=6144):
    """Deja la instancia de prueba: sin comando previo ni server al abrir (no es la de jugar)."""
    os.makedirs(os.path.join(MC_DIR, "mods"), exist_ok=True)
    cfg = "\n".join(["[General]", "ConfigVersion=1.2", "InstanceType=OneSix", "iconKey=default", f"name={NOMBRE}",
                     "OverrideMemory=true", "MinMemAlloc=2048", f"MaxMemAlloc={memoria_mb}", ""])
    open(os.path.join(INST, "instance.cfg"), "w", encoding="utf-8", newline="\n").write(cfg)
    if P["cargador"] == "neoforge":
        comp = [{"important": True, "uid": "net.minecraft", "version": P["mc"]}, {"uid": "net.neoforged", "version": P["cargador_version"]}]
    else:
        comp = [{"important": True, "uid": "net.minecraft", "version": P["mc"]}, {"uid": "net.fabricmc.intermediary", "version": P["mc"]},
                {"uid": "net.fabricmc.fabric-loader", "version": P["cargador_version"]}]
    import json
    json.dump({"components": comp, "formatVersion": 1}, open(os.path.join(INST, "mmc-pack.json"), "w", encoding="utf-8"))
    # sin la pantalla de accesibilidad del primer arranque, sin sonido y con poca distancia: solo se prueba la carga
    opciones = os.path.join(MC_DIR, "options.txt")
    if not os.path.exists(opciones):
        open(opciones, "w", encoding="utf-8").write("onboardAccessibility:false\nsoundCategory_master:0.0\nrenderDistance:4\n")


def _poner_mods(es, cache):
    """Exactamente los mods de cliente de la seleccion (lado != server), por enlace duro (mismo disco: instantaneo)."""
    mods = os.path.join(MC_DIR, "mods")
    quiero = {e["archivo"] for e in es if e["lado"] != "server" and e.get("tipo", "mod") == "mod"}
    for f in os.listdir(mods):
        if f not in quiero:
            os.remove(os.path.join(mods, f))
    for a in quiero:
        dst = os.path.join(mods, a)
        if not os.path.exists(dst):
            try:
                os.link(os.path.join(cache, a), dst)
            except OSError:
                shutil.copy2(os.path.join(cache, a), dst)
    return len(quiero)


def _javas_todos():
    """pid -> linea de comando de cada java vivo."""
    r = subprocess.run(["powershell", "-NoProfile", "-Command",
                        "Get-CimInstance Win32_Process -Filter \"name='java.exe' or name='javaw.exe'\" | "
                        "ForEach-Object { \"$($_.ProcessId)`t$($_.CommandLine)\" }"], capture_output=True, text=True, errors="replace")
    out = {}
    for l in r.stdout.splitlines():
        pid, _, cmd = l.partition("\t")
        if pid.strip().isdigit():
            out[int(pid)] = cmd
    return out


_ANTES = set()


def _javas():
    """Los java del cliente de prueba: los nacidos despues de lanzarlo, salvo servers ('nogui'). No se busca por la
    carpeta de la instancia: Sodium reescribe la linea de comando del juego (medido 2026-11-30: queda
    'net.caffeinemc.sodium / net.minecraft.client.main.Main /') y los clientes de prueba quedaban abiertos."""
    return [pid for pid, cmd in _javas_todos().items() if pid not in _ANTES and "nogui" not in cmd]


def _cerrar(prism_nuevo):
    for pid in _javas():
        subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], capture_output=True)
    if prism_nuevo:   # Prism lo abrio la prueba: se cierra; si ya estaba abierto (Fran jugando) no se toca
        subprocess.run(["taskkill", "/IM", "prismlauncher.exe", "/F"], capture_output=True)


def _leer(ruta):
    try:
        return open(ruta, encoding="utf-8", errors="replace").read()
    except OSError:
        return ""


def probar(es, cache, log, tope=TOPE_S, server=None, entro=None, tope_entrar=150):
    """L1-24: (True, '') si la carga termina sin la excepcion en debug.log; (False, motivo) si no.
    server='host:puerto' y entro=funcion (S2, L1-51): el juego abre directo a ese server y la prueba pide ademas que
    entro() de True (el server anoto al jugador) dentro de tope_entrar segundos despues de la carga."""
    if not PRISM_EXE:
        return False, "prueba de cliente: no esta Prism Launcher en esta maquina"
    _ANTES.clear()
    _ANTES.update(_javas_todos())   # lo que ya corria (Fran jugando, otros servers): no se toca
    _instancia()
    n = _poner_mods(es, cache)
    logs = os.path.join(MC_DIR, "logs")
    for f in ("latest.log", "debug.log"):
        try:
            os.remove(os.path.join(logs, f))
        except FileNotFoundError:
            pass
        except OSError as ex:   # un log que no se puede borrar haria leer la corrida anterior (paso el 2026-11-30)
            return False, f"prueba de cliente: no se pudo borrar {f} de la corrida anterior ({ex})"
    crash = os.path.join(MC_DIR, "crash-reports")
    antes = set(os.listdir(crash)) if os.path.isdir(crash) else set()
    prism_nuevo = subprocess.run(["powershell", "-NoProfile", "-Command", "@(Get-Process prismlauncher -ErrorAction SilentlyContinue).Count"],
                                 capture_output=True, text=True, errors="replace").stdout.strip() in ("", "0")
    t0 = time.time()
    subprocess.Popen([PRISM_EXE, "--launch", NOMBRE, "--profile", CUENTA] + (["--server", server] if server else []),
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    log(f"prueba de cliente: {n} mods, abriendo '{NOMBRE}' con la cuenta {CUENTA}")
    ok, motivo, vio_java, cargo = False, "", False, None
    try:
        while time.time() - t0 < tope:
            time.sleep(5)
            ultimo = _leer(os.path.join(logs, "latest.log"))
            m = re.search(r"Game took ([\d.]+) seconds to start", ultimo)
            nuevos = (set(os.listdir(crash)) if os.path.isdir(crash) else set()) - antes
            if nuevos:
                motivo = f"prueba de cliente: el juego se cayo (crash-reports/{sorted(nuevos)[0]})"
                break
            if m and cargo is None:
                cargo = time.time() - t0
            if cargo is not None and time.time() - t0 >= cargo + 15:   # la excepcion sale al final de la recarga
                fallas = [l for l in _leer(os.path.join(logs, "debug.log")).splitlines() if FALLA in l]
                if fallas:
                    sig = _leer(os.path.join(logs, "debug.log")).split(FALLA, 1)[1][:600]
                    causa = next((l.strip() for l in sig.splitlines() if "Exception" in l or "Error" in l), "")
                    motivo = f"prueba de cliente: '{FALLA}' en debug.log ({len(fallas)} veces): {causa[:240]}"
                else:
                    ok = True
                    if server and entro:
                        hasta = time.time() + tope_entrar
                        while not entro() and time.time() < hasta:
                            time.sleep(3)
                        if entro():
                            log(f"prueba de cliente: {CUENTA} entro a {server} ({time.time() - t0:.0f} s)")
                        else:
                            ok, motivo = False, f"prueba de cliente: cargo pero no entro a {server} en {tope_entrar} s"
                break
            if time.time() - t0 > 60:
                vivos = bool(_javas())
                vio_java |= vivos
                if vio_java and not vivos:
                    motivo = "prueba de cliente: el juego se cerro antes de terminar de cargar"
                    break
        else:
            motivo = f"prueba de cliente: no termino de cargar en {tope} s"
    finally:
        _cerrar(prism_nuevo)
    s = time.time() - t0
    if ok:
        log(f"prueba de cliente: cargo en {cargo:.0f} s, sin '{FALLA}' en debug.log ({s:.0f} s en total)")
        return True, ""
    log(f"{motivo} ({s:.0f} s)")
    return False, motivo
