"""El banco de la noche (V1, docs/16-producto-v2.md 5.3 y docs/17-banco-v1.md): mide en frio, SIN ARREGLAR NADA, si una
noche de juego anda -- la Casa, la red desde la PC, el programa de cada maquina, un mundo de PRUEBA con los dos clientes a
la vez (note y PC), el TPS y el tick del server con spark, los FPS y los errores de cada cliente.

  python banco_noche.py                         la corrida entera
  python banco_noche.py --sin-clientes          todo menos abrir los juegos
  python banco_noche.py --forzar-pc             abre el cliente de la PC aunque PresentMon vea un juego ahi
  python banco_noche.py --sabotaje casa|firewall|jar|shader|cuenta|todos

Informe: <raiz>\\banco\\<fecha>.md y .json (los saboteadores: <fecha>-sabotaje.*). Cada chequeo sale verde, rojo (con su
causa), sin medir (con su motivo) o revento (el chequeo mismo se rompio: no es un rojo). Toca solo lo suyo y lo devuelve:
el mundo 'banco-noche' (se aparta al cerrar, nada se borra), la instancia 'Banco noche' de cada Prism (sale a
MinecraftServer\\banco-instancia), la Casa si estaba apagada (vuelve a quedar apagada). Lo publicado de Fran se compara
por SHA-1 antes y despues. El lado PC es banco_pc.ps1 (se copia a C:\\Games\\_scripts\\banco con sincronizar.ps1).
"""
import argparse, base64, datetime, glob, json, os, re, shutil, subprocess, sys, threading, time, urllib.request

import armar as A
import cliente as C
import mundos as M

AQUI = os.path.dirname(os.path.abspath(__file__))
BANCO = os.path.join(A.RAIZ, "banco")
CASA_DIR = os.path.expanduser("~")
LLAVE = os.path.join(CASA_DIR, ".ssh", "pc-cable")
PC = "Fran@10.147.20.3"
IP_ZT = "10.147.20.2"                       # la note en ZeroTier
PC_DIR = r"C:\Games\_scripts\banco"
PUERTO_CASA = 8765
CONTROL = 25599                             # nadie escucha: la prueba de red tiene que dar NO (si da SI, miente)
MID, ORIGEN = "banco-noche", "apretundo"    # el mundo de prueba copia la lista mas pesada (la que trae shaders)
NOMBRE_INST, SEMILLA = "Banco noche", "Tienda 1.21.1"   # SEMILLA: la instancia con la que se juega Apretundo
EXE_NOTE = os.path.join(CASA_DIR, "MinecraftServer", "lanzador", "Minecraft.exe")
INST_NOTE = os.path.join(C.PRISM_DIR, "instances", NOMBRE_INST)
GUARDADA_NOTE = os.path.join(CASA_DIR, "MinecraftServer", "banco-instancia", NOMBRE_INST)
CUENTA_NOTE, CUENTA_PC = "fran", "malitabonnita"   # la cuenta de Male: Prism no acepta «Malita :3» (solo letras, numeros y _); ella eligio este (2026-12-05)
FPS_PISO = {"pc": 60, "note": 45}           # decision de Fran (16-producto-v2 8, «fluido primero»): mediana, redondeada
TPS_PISO = 18.0                             # L1-14
JUNTOS_S = 120
TOPE_ENTRAR_S = 420
CARPETA = {"mod": "mods", "shader": "shaderpacks", "resourcepack": "resourcepacks"}
SIN_VENTANA = getattr(subprocess, "CREATE_NO_WINDOW", 0)
JAVAC = r"C:\Program Files\Java\jdk-21\bin\javac.exe"

LOG, R = [], []


def log(m):
    l = f"{time.strftime('%H:%M:%S')} {m}"
    print(l, flush=True)
    LOG.append(l)


def anotar(grupo, cid, estado, detalle, req=""):
    R.append({"grupo": grupo, "chequeo": cid, "estado": estado, "detalle": detalle, "req": req})
    log(f"[{estado.upper()}] {grupo} / {cid}: {detalle}")
    return estado


def correr(grupo, cid, req, f):
    """Un chequeo: f() -> (estado, detalle). Si f revienta es 'revento', nunca un rojo."""
    try:
        estado, detalle = f()
    except Exception as ex:
        estado, detalle = "revento", f"{type(ex).__name__}: {ex}"
    return anotar(grupo, cid, estado, detalle, req)


def leer(ruta):
    try:
        return open(ruta, encoding="utf-8", errors="replace").read()
    except OSError:
        return ""


def ps(cmd, tope=120):
    r = subprocess.run(["powershell", "-NoProfile", "-Command", "[Console]::OutputEncoding=[Text.Encoding]::UTF8; " + cmd],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=tope,
                       creationflags=SIN_VENTANA)
    return r.stdout


# --- la PC, por SSH (siempre codificado: pc-casa-control/scripts/en-pc.ps1) ---

def _q(v):
    return "'" + str(v).replace("'", "''") + "'"


def _ssh(comando, tope):
    b64 = base64.b64encode(comando.encode("utf-16-le")).decode()
    return subprocess.run(["ssh", "-o", "ConnectTimeout=15", "-o", "BatchMode=yes", "-i", LLAVE, PC,
                           f"powershell -NoProfile -ExecutionPolicy Bypass -EncodedCommand {b64}"],
                          capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=tope)


def pc(modo, tope=180, **kw):
    cmd = f"& {_q(PC_DIR + chr(92) + 'banco_pc.ps1')} -Modo {modo} " + " ".join(f"-{k} {_q(v)}" for k, v in kw.items())
    r = _ssh(cmd, tope)
    for l in reversed(r.stdout.splitlines()):
        if l.startswith("BANCO-JSON:"):
            return json.loads(l[len("BANCO-JSON:"):])
    # el error de PowerShell llega como CLIXML: se saca el texto para que el rojo diga QUE fallo (2026-12-05: el
    # 'abrir' de la PC revento y el log solo mostraba el final del XML)
    err = re.findall(r'<S S="Error">(.*?)</S>', r.stderr, re.S)
    texto = "".join(err).replace("_x000D__x000A_", " ").strip() if err else (r.stdout + r.stderr).strip()
    texto = re.sub(r"\s+", " ", texto)
    raise RuntimeError(f"banco_pc -Modo {modo} no devolvio su linea (salida {r.returncode}): {texto[:700]}")


def _lista(x):
    return [] if x is None else (x if isinstance(x, list) else [x])


def copiar_a_pc():
    _ssh(f"New-Item -ItemType Directory -Force {_q(PC_DIR)} | Out-Null", 40)
    for f in ("banco_pc.ps1", "sincronizar.ps1"):
        r = subprocess.run(["scp", "-q", "-o", "BatchMode=yes", "-i", LLAVE, os.path.join(AQUI, f),
                            f"{PC}:C:/Games/_scripts/banco/{f}"], capture_output=True, text=True, timeout=60)
        if r.returncode:
            raise RuntimeError(f"scp de {f}: {r.stderr.strip()[-200:]}")
    return "verde", f"SSH a la PC y scripts copiados a {PC_DIR}"


# --- la Casa ---

def casa():
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{PUERTO_CASA}/api/programa", timeout=5) as r:
            return json.load(r)
    except Exception:
        return None


def prender_casa():
    os.makedirs(BANCO, exist_ok=True)
    salida = open(os.path.join(BANCO, "casa-prendida-por-el-banco.log"), "w", encoding="utf-8")
    subprocess.Popen(["python", os.path.join(AQUI, "tienda.py")], cwd=AQUI, stdout=salida, stderr=subprocess.STDOUT,
                     stdin=subprocess.DEVNULL, creationflags=SIN_VENTANA)
    for _ in range(40):
        if casa():
            return True
        time.sleep(1)
    return False


def apagar_casa():
    pid = M._pid_del_puerto(PUERTO_CASA)
    if pid:
        subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], capture_output=True)
    for _ in range(15):
        if not M.escucha(PUERTO_CASA):
            return True
        time.sleep(1)
    return False


def ver_casa():
    r = casa()
    if r and r.get("sha1"):
        return "verde", f"la Casa responde en :{PUERTO_CASA} (programa publicado {r['sha1'][:10]})"
    return "rojo", f"la Casa no responde en :{PUERTO_CASA}: sin ella el programa no ve los mundos ni las listas"


def huellas():
    h = {f: A.sha1(os.path.join(M.PUBLICADO, f)) for f in sorted(os.listdir(M.PUBLICADO))
         if os.path.isfile(os.path.join(M.PUBLICADO, f)) and not f.startswith(f"mundo-{MID}")}
    h["mundos.json"] = A.sha1(M.REGISTRO)
    return h


# --- firewall y redes de la note (L1-12, L1-13) ---

FW = r"""$app=@{}; Get-NetFirewallApplicationFilter -All | ForEach-Object { $app[$_.InstanceID]=$_.Program }
$pf=@{}; Get-NetFirewallPortFilter -All | ForEach-Object { $pf[$_.InstanceID]=$_ }
$reglas=@(Get-NetFirewallRule -Direction Inbound -Enabled True | ForEach-Object { $p=$pf[$_.InstanceID]; if (-not $p) { $p = $_ | Get-NetFirewallPortFilter }
  [pscustomobject]@{n=$_.DisplayName; a="$($_.Action)"; perf="$($_.Profile)"; prog=$app[$_.InstanceID]; proto="$($p.Protocol)"; lp=(@($p.LocalPort) -join ',')} })
$perf=@(Get-NetConnectionProfile | ForEach-Object { [pscustomobject]@{alias=$_.InterfaceAlias; cat="$($_.NetworkCategory)";
  ips=@(Get-NetIPAddress -InterfaceIndex $_.InterfaceIndex -AddressFamily IPv4 -ErrorAction SilentlyContinue | ForEach-Object IPAddress)} })
[pscustomobject]@{reglas=$reglas; perfiles=$perf; con_programa=@($app.Values | Where-Object { $_ -and $_ -ne 'Any' }).Count} | ConvertTo-Json -Depth 4 -Compress"""


def leer_fw():
    d = json.loads(ps(FW, 180))
    d["reglas"] = _lista(d["reglas"])
    d["perfiles"] = [dict(p, ips=_lista(p.get("ips"))) for p in _lista(d["perfiles"])]
    return d


def redes(fw):
    """{'zerotier': (ip, categoria), 'red de casa': (ip, categoria)} de la note, medidas."""
    out = {"zerotier": (None, None), "red de casa": (None, None)}
    for p in fw["perfiles"]:
        for ip in p["ips"]:
            if ip == IP_ZT:
                out["zerotier"] = (ip, p["cat"])
            elif ip.startswith("192.168.") or (ip.startswith("10.") and not ip.startswith("10.147.20.")):
                out["red de casa"] = (ip, p["cat"])
    return out


def _cubre(lp, puerto):
    if lp in ("", "Any"):
        return True
    for t in lp.split(","):
        t = t.strip()
        a, _, b = t.partition("-")
        if (b and a.isdigit() and b.isdigit() and int(a) <= puerto <= int(b)) or t == str(puerto):
            return True
    return False


def _mismo(a, b):
    return os.path.normcase(os.path.expandvars(a or "")) == os.path.normcase(b or "")


def reglas_para(fw, exe, puerto, cat):
    """Las reglas de entrada que dejan pasar (y las que bloquean) a exe en el puerto con la red en esa categoria. Una
    regla sin programa ni puerto no cuenta (la acotan otros filtros: servicio, direccion)."""
    perfil = {"DomainAuthenticated": "Domain"}.get(cat, cat)
    sirven, bloquean = [], []
    for r in fw["reglas"]:
        sin_prog = r["prog"] in (None, "", "Any")
        if not sin_prog and not _mismo(r["prog"], exe):
            continue
        if sin_prog and r["lp"] in ("", "Any"):
            continue
        if r["proto"] not in ("Any", "TCP", "6") or not _cubre(r["lp"], puerto):
            continue
        if r["perf"] != "Any" and perfil not in r["perf"]:
            continue
        (sirven if r["a"] == "Allow" else bloquean).append(r["n"])
    return sirven, bloquean


def perfiles_de(fw, exe):
    return sorted({f"{r['n']} ({r['perf']}, {r['a']})" for r in fw["reglas"] if _mismo(r["prog"], exe)}) or ["ninguna"]


def chequeo_fw(fw, exe, puerto, red, cat):
    if not exe:
        return "sin medir", f"nadie escucha en :{puerto}: no se sabe que programa mirar"
    if cat is None:
        return "sin medir", f"la note no esta en la {red} ahora"
    s, b = reglas_para(fw, exe, puerto, cat)
    if b:
        return "rojo", f"lo bloquea la regla '{b[0]}'"
    if s:
        return "verde", f"'{s[0]}' deja pasar {os.path.basename(exe)} :{puerto} con la {red} en perfil {cat}"
    if any(_mismo(r["prog"], exe) and not r["proto"] for r in fw["reglas"]):   # el instrumento no leyo su filtro de puertos
        return "sin medir", f"hay reglas de {os.path.basename(exe)} cuyo filtro de puertos no se pudo leer"
    return "rojo", (f"ninguna regla de entrada deja pasar {exe} :{puerto} con la {red} en perfil {cat}; las de ese "
                    f"programa: {'; '.join(perfiles_de(fw, exe))}")


def exe_del_puerto(puerto):
    pid = M._pid_del_puerto(puerto)
    return (ps(f"(Get-Process -Id {pid}).Path").strip() or None) if pid else None


# --- instancias, jars, shaders, cuentas ---

def memoria_de(inst, defecto=8192):
    m = re.search(r"^MaxMemAlloc=(\d+)", leer(os.path.join(C.PRISM_DIR, "instances", inst, "instance.cfg")), re.M)
    return int(m.group(1)) if m else defecto


FORZAR_OPC = {"onboardAccessibility": "false", "skipMultiplayerWarning": "true", "joinedFirstServer": "true",
              "soundCategory_master": "0.0", "inactivityFpsLimit": "minimized", "pauseOnLostFocus": "false"}


def instancia_note(lista, pack_url):
    """La instancia de prueba de la note por el mismo contrato que el programa (sincronizar.ps1 contra la lista del
    mundo en la Casa); semilla por enlace duro desde el cache, opciones de la instancia de jugar."""
    t0 = time.time()
    if not os.path.exists(INST_NOTE) and os.path.exists(GUARDADA_NOTE):
        shutil.move(GUARDADA_NOTE, INST_NOTE)
    mc = os.path.join(INST_NOTE, ".minecraft")
    for sub in ("mods", "shaderpacks", "resourcepacks", "config"):
        os.makedirs(os.path.join(mc, sub), exist_ok=True)
    sembrados = 0
    for e in lista["mods"]:
        if e["lado"] == "server":
            continue
        src = os.path.join(A.CACHE, e["archivo"])
        dst = os.path.join(mc, CARPETA.get(e.get("tipo", "mod"), "mods"), e["archivo"])
        if os.path.exists(src) and not os.path.exists(dst):
            try:
                os.link(src, dst)
            except OSError:
                shutil.copy2(src, dst)
            sembrados += 1
    mem = memoria_de(SEMILLA)
    open(os.path.join(INST_NOTE, "instance.cfg"), "w", encoding="utf-8", newline="\r\n").write(
        "\n".join(["[General]", "ConfigVersion=1.2", "InstanceType=OneSix", "iconKey=default", f"name={NOMBRE_INST}",
                   "OverrideMemory=true", "MinMemAlloc=2048", f"MaxMemAlloc={mem}", "OverrideCommands=false", ""]))
    json.dump({"components": [{"important": True, "uid": "net.minecraft", "version": A.MC},
                              {"uid": "net.neoforged", "version": A.NEOFORGE}], "formatVersion": 1},
              open(os.path.join(INST_NOTE, "mmc-pack.json"), "w", encoding="utf-8"))
    lineas = leer(os.path.join(C.PRISM_DIR, "instances", SEMILLA, ".minecraft", "options.txt")).splitlines() or ['resourcePacks:["vanilla"]']
    for k, v in FORZAR_OPC.items():
        i = next((j for j, l in enumerate(lineas) if l.startswith(k + ":")), None)
        if i is None:
            lineas.append(f"{k}:{v}")
        else:
            lineas[i] = f"{k}:{v}"
    open(os.path.join(mc, "options.txt"), "w", encoding="utf-8").write("\n".join(lineas) + "\n")
    try:   # que la sincronizacion sea la de una instancia nueva (la que rompe options.txt, 17 3b)
        os.remove(os.path.join(mc, "tienda-texturas-prendidas.txt"))
    except FileNotFoundError:
        pass
    r = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", os.path.join(AQUI, "sincronizar.ps1"),
                        "-Pack", pack_url, "-Mods", os.path.join(mc, "mods")],
                       capture_output=True, text=True, errors="replace", timeout=900, creationflags=SIN_VENTANA)
    return {"ok": r.returncode == 0, "rc": r.returncode, "salida": " | ".join(r.stdout.strip().splitlines()[-4:]),
            "sembrados": sembrados, "segundos": round(time.time() - t0), "memoria_mb": mem}


def _plano(x):
    """Las listas de options.txt aplanadas a strings (deshace el {"value": [...], "Count": n} de PowerShell 5.1)."""
    out = []
    for y in (x if isinstance(x, list) else [x]):
        if isinstance(y, str):
            out.append(y)
        elif isinstance(y, list):
            out += _plano(y)
        elif isinstance(y, dict) and "value" in y:
            out += _plano(y["value"])
    return out


def opciones_legibles(mc, reparar=True):
    """Que el juego pueda leer options.txt: sus listas (resourcePacks, incompatibleResourcePacks) son listas de
    strings. Si no, rojo; y con reparar=True deja la copia de la instancia de PRUEBA legible para seguir midiendo."""
    ruta = os.path.join(mc, "options.txt")
    lineas = leer(ruta).splitlines()
    rotas = []
    for i, l in enumerate(lineas):
        k, _, v = l.partition(":")
        if k in ("resourcePacks", "incompatibleResourcePacks"):
            try:
                val = json.loads(v)
                ok = isinstance(val, list) and all(isinstance(y, str) for y in val)
            except ValueError:
                val, ok = [], False
            if not ok:
                rotas.append(l[:160])
                lineas[i] = f"{k}:" + json.dumps(_plano(val), separators=(",", ":"))
    if not rotas:
        return "verde", "options.txt legible por el juego (sus listas son de strings)"
    if reparar:
        open(ruta, "w", encoding="utf-8").write("\n".join(lineas) + "\n")
    return "rojo", (f"sincronizar.ps1 dejo options.txt ilegible para el juego: {rotas[0]} -- el juego arranca con las "
                    f"opciones de fabrica, muestra la bienvenida, no entra solo al mundo y pierde lo del jugador"
                    + (" (el banco reparo solo su copia de prueba)" if reparar else ""))


def jars_iguales(mc, lista):
    """L1-03: cada archivo de cliente de la lista, en su carpeta, con el SHA-1 de la lista; y nada de mas en mods/."""
    malos, faltan, n = [], [], 0
    for e in lista["mods"]:
        if e["lado"] == "server":
            continue
        n += 1
        p = os.path.join(mc, CARPETA.get(e.get("tipo", "mod"), "mods"), e["archivo"])
        if not os.path.exists(p):
            faltan.append(e["archivo"])
        elif A.sha1(p) != e["sha1"]:
            malos.append(e["archivo"])
    quiero = {e["archivo"] for e in lista["mods"] if e["lado"] != "server" and e.get("tipo", "mod") == "mod"}
    d = os.path.join(mc, "mods")
    sobran = sorted(f for f in os.listdir(d) if os.path.isfile(os.path.join(d, f)) and f not in quiero) if os.path.isdir(d) else []
    if malos:
        return "rojo", f"SHA-1 distinto de la lista en {len(malos)}: {', '.join(malos[:3])}"
    if faltan:
        return "rojo", f"faltan {len(faltan)} de la lista: {', '.join(faltan[:3])}"
    if sobran:
        return "rojo", f"sobran {len(sobran)} en mods/: {', '.join(sobran[:3])}"
    return "verde", f"{n} archivos iguales a la lista por SHA-1, nada de mas"


def shaders_cargador(lista, forzar=None):
    """Cada shader de la lista pide un cargador que la lista trae (Modrinth, por SHA-1): en NeoForge es Iris."""
    sh = [e for e in lista["mods"] if e.get("tipo") == "shader"]
    if not sh:
        return "sin medir", "la lista no trae shaders"
    req = urllib.request.Request("https://api.modrinth.com/v2/version_files",
                                 data=json.dumps({"hashes": [e["sha1"] for e in sh], "algorithm": "sha1"}).encode(),
                                 headers={"Content-Type": "application/json",
                                          "User-Agent": "claude-acceso/minecraft-amigos (banco de la noche)"})
    with urllib.request.urlopen(req, timeout=30) as r:
        vs = json.load(r)
    hay_iris = any(e["slug"] in ("iris", "oculus") and e.get("tipo", "mod") == "mod" for e in lista["mods"])
    malos, sin_dato, bien = [], [], []
    for e in sh:
        carg = (forzar or {}).get(e["slug"]) or (vs.get(e["sha1"]) or {}).get("loaders")
        if not carg:
            sin_dato.append(e["archivo"])
        elif "iris" not in carg:
            malos.append(f"{e['archivo']} pide {carg}")
        elif not hay_iris:
            malos.append(f"{e['archivo']} pide Iris y la lista no trae Iris")
        else:
            bien.append(e["archivo"])
    if malos:
        return "rojo", "shader con un cargador que la lista no trae: " + "; ".join(malos)
    if sin_dato and not bien:
        return "sin medir", f"Modrinth no conoce el SHA-1 de {', '.join(sin_dato)}"
    return "verde", f"{len(bien)} shaders piden Iris y la lista lo trae" + (f" (sin dato: {', '.join(sin_dato)})" if sin_dato else "")


def cuentas_note():
    try:
        d = json.load(open(os.path.join(C.PRISM_DIR, "accounts.json"), encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return [a.get("profile", {}).get("name") for a in d.get("accounts", []) if a.get("profile", {}).get("name")]


def cuenta_ok(nombre, cuentas):
    """R-01: la cuenta la crea cada jugador; el banco solo mira que este (lee los nombres, nada mas)."""
    if cuentas is None:
        return "rojo", "no hay accounts.json en Prism: no hay ninguna cuenta"
    if nombre in cuentas:
        return "verde", f"la cuenta '{nombre}' esta en Prism"
    return "rojo", f"no hay cuenta '{nombre}' en Prism (hay {len(cuentas)}: {', '.join(cuentas)})"


# --- clientes ---

def abrir_note(puerto):
    st = {"antes": set(C._javas_todos()), "t0": time.time(),
          "prism_nuevo": ps("@(Get-Process prismlauncher -ErrorAction SilentlyContinue).Count").strip() in ("", "0")}
    for f in ("latest.log", "debug.log"):
        try:
            os.remove(os.path.join(INST_NOTE, ".minecraft", "logs", f))
        except FileNotFoundError:
            pass
    subprocess.Popen([C.PRISM_EXE, "--launch", NOMBRE_INST, "--server", f"127.0.0.1:{puerto}", "--profile", CUENTA_NOTE],
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return st


def cerrar_note(st):
    n = 0
    for pid, cmd in C._javas_todos().items():
        if pid not in st["antes"] and "nogui" not in cmd:
            subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], capture_output=True)
            n += 1
    if st["prism_nuevo"]:
        subprocess.run(["taskkill", "/IM", "prismlauncher.exe", "/F"], capture_output=True)
    time.sleep(3)
    return n


def guardar_inst_note():
    if not os.path.exists(INST_NOTE):
        return False
    os.makedirs(os.path.dirname(GUARDADA_NOTE), exist_ok=True)
    if os.path.exists(GUARDADA_NOTE):
        os.rename(GUARDADA_NOTE, GUARDADA_NOTE + "-" + time.strftime("%Y%m%d-%H%M%S"))
    shutil.move(INST_NOTE, GUARDADA_NOTE)
    return True


def esperar_entradas(m, nombres, tope):
    ruta = os.path.join(M.carpeta(m), "logs", "latest.log")
    t0, entraron, txt = time.time(), {}, ""
    while time.time() - t0 < tope and len(entraron) < len(nombres):
        txt = leer(ruta)
        for n in nombres:
            if n not in entraron and f"{n} joined the game" in txt:
                entraron[n] = round(time.time() - t0)
                log(f"{n} entro al mundo de prueba ({entraron[n]} s)")
        time.sleep(5)
    txt = leer(ruta)
    otras = [l.strip()[:220] for l in txt.splitlines()
             if re.search(r"lost connection|Disconnecting|Invalid characters|kicked|refused|mismatch", l, re.I)]
    return entraron, otras[-10:]


def spark_tps(m):
    p = M._procesos.get(MID)
    salida = os.path.join(M.carpeta(m), "server-prendido-por-la-casa.log")
    if not p or p.poll() is not None:
        raise RuntimeError("el server de prueba no esta vivo para preguntarle a spark")
    antes = len(leer(salida).splitlines())
    p.stdin.write("spark tps\n"); p.stdin.flush()
    tps, tick = None, None
    for _ in range(25):
        time.sleep(1)
        nuevas = leer(salida).splitlines()[antes:]
        tick = A._mediana_tick(nuevas)
        for i, l in enumerate(nuevas):
            if "TPS from last" in l and i + 1 < len(nuevas):
                nums = re.findall(r"(\d+(?:\.\d+)?)", nuevas[i + 1].split("]: ")[-1])
                if len(nums) >= 3:
                    tps = float(nums[2])
        if tick and tps is not None:
            break
    return tps, tick


def fps_csv(csv, segundos):
    v = []
    import csv as _csv
    with open(csv, encoding="utf-8", errors="replace") as f:
        for fila in _csv.DictReader(f):
            try:
                x = float(fila.get("MsBetweenPresents") or 0)
            except ValueError:
                continue
            if x > 0:
                v.append(x)
    v.sort()
    if len(v) < 10:
        return {"ok": False, "motivo": f"PresentMon vio {len(v)} cuadros de javaw.exe en {segundos} s"}
    med, p99 = v[len(v) // 2], v[min(len(v) - 1, int(len(v) * 0.99))]
    return {"ok": True, "cuadros": len(v), "segundos": segundos, "ms_mediana": round(med, 2), "ms_p99": round(p99, 2),
            "fps_mediana": round(1000 / med, 1), "fps_1pct_bajo": round(1000 / p99, 1)}


def fps_note(segundos, out):
    pm = glob.glob(os.path.join(os.environ.get("LOCALAPPDATA", ""), "Microsoft", "WinGet", "Packages",
                                "Intel.PresentMon.Console*", "**", "presentmon*.exe"), recursive=True)
    if not pm:
        out.update(ok=False, motivo="no esta PresentMon en la note")
        return
    csv = os.path.join(BANCO, "fps-note.csv")
    if os.path.exists(csv):
        os.remove(csv)
    r = subprocess.run([pm[0], "--process_name", "javaw.exe", "--timed", str(segundos), "--terminate_after_timed",
                        "--output_file", csv, "--no_console_stats"], capture_output=True, text=True, errors="replace",
                       timeout=segundos + 40, creationflags=SIN_VENTANA)
    if not os.path.exists(csv):
        t = (r.stdout + r.stderr).strip()
        out.update(ok=False, motivo=("la note no es administrador: PresentMon da 'access denied' (hace falta sumar la cuenta "
                                     "al grupo Usuarios del registro de rendimiento, una vez)") if "access denied" in t.lower()
                   else f"PresentMon no escribio: {t[-200:]}")
        return
    out.update(fps_csv(csv, segundos))


def veredicto_fps(d, piso):
    if not d.get("ok"):
        return "sin medir", d.get("motivo", "sin dato")
    est = "verde" if round(d["fps_mediana"]) >= piso else "rojo"
    return est, (f"mediana {d['fps_mediana']} FPS ({d['ms_mediana']} ms), 1 % bajo {d['fps_1pct_bajo']} FPS, "
                 f"{d['cuadros']} cuadros en {d['segundos']} s; piso {piso}")


def logs_note(desde):
    mc = os.path.join(INST_NOTE, ".minecraft")
    dbg = leer(os.path.join(mc, "logs", "debug.log")).splitlines()
    falla = [l for l in dbg if C.FALLA in l]
    iris = [l for l in dbg if "/ERROR]" in l and re.search(r"(?i)iris|shader", l)]
    took = re.findall(r"Game took ([\d.]+) seconds", "\n".join(dbg))
    cr = os.path.join(mc, "crash-reports")
    crash = [f for f in os.listdir(cr) if os.path.getmtime(os.path.join(cr, f)) > desde] if os.path.isdir(cr) else []
    return {"debug": bool(dbg), "lineas": len(dbg), "falla": len(falla), "falla_1": falla[0][:240] if falla else "",
            "iris": len(iris), "iris_1": [l[:240] for l in iris[:2]], "cargo_s": float(took[-1]) if took else None,
            "crash": crash, "shader": leer(os.path.join(mc, "config", "iris.properties")).splitlines()}


def veredicto_logs(d):
    sh = " ".join(l for l in _lista(d.get("shader")) if l.startswith(("shaderPack", "enableShaders")))
    if not d.get("debug"):
        return "sin medir", "no hay debug.log: el juego no llego a abrir"
    if _lista(d.get("crash")):
        return "rojo", f"el juego se cayo ({_lista(d['crash'])[0]})"
    if d.get("falla"):
        return "rojo", f"{d['falla']} 'Caught exception during event'; la primera: {d['falla_1']}"
    if d.get("iris"):
        return "rojo", f"{d['iris']} errores de Iris o shader; el primero: {_lista(d['iris_1'])[0]}"
    return "verde", f"sin excepciones ni errores de Iris en {d['lineas']} lineas; cargo en {d.get('cargo_s')} s; {sh or 'sin shader'}"


# --- el mundo de prueba ---

def crear_mundo():
    ms = M.leer()
    if any(m["id"] == MID for m in ms):
        raise RuntimeError(f"ya hay un mundo '{MID}' registrado (de una corrida cortada): apartarlo antes "
                           f"(python -c \"import mundos; mundos.apartar('{MID}')\")")
    d = json.load(open(M.lista_de(ORIGEN), encoding="utf-8"))
    sp = A._spark(log)
    if sp:   # spark solo del lado del server: el cliente de prueba lleva lo mismo que el de jugar
        d["mods"] = [e for e in d["mods"] if e["slug"] != "spark"] + [dict(sp, lado="server")]
    d["nombre"] = f"{d.get('nombre', ORIGEN)} (banco de la noche)"
    json.dump(d, open(M.lista_de(MID), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    m = {"id": MID, "nombre": "Banco noche (prueba)", "combo": None,
         "concepto": "mundo de prueba del banco de la noche (V1); se aparta al cerrar", "version": "1.21.1-neoforge",
         "puerto": M.puerto_libre(ms), "carpeta": f"server-{MID}", "nivel": f"mundo-{MID}", "ram_gb": 8,
         "estado": "vivo", "instancia": NOMBRE_INST, "legado": []}
    M.registrar(m)
    return m, d


# --- la corrida ---

def corrida(o, ctx):
    ctx["huellas"] = huellas()
    ctx["registro"] = open(M.REGISTRO, "rb").read()
    anotar("precondicion", "lo publicado de Fran", "dato",
           f"{len(ctx['huellas'])} archivos con SHA-1 (mundo-apretundo.json {ctx['huellas'].get('mundo-apretundo.json', '?')[:10]}, "
           f"mundo-conejito.json {ctx['huellas'].get('mundo-conejito.json', '?')[:10]})")
    ctx["casa_estaba"] = casa() is not None
    correr("casa", "prendida al empezar la noche", "L1-36, L0-10", ver_casa)
    if not ctx["casa_estaba"]:
        if not prender_casa():
            anotar("casa", "el banco la prende", "revento", "la Casa no respondio en 40 s (mirar casa-prendida-por-el-banco.log)")
            return
        ctx["casa_por_banco"] = True
        log("la Casa la prendio el banco (se apaga al cerrar)")
    api = casa() or {}
    pc_ok = correr("pc", "SSH y scripts del banco", "", copiar_a_pc) == "verde"

    # programa, Prism, Java y la cuenta de cada maquina (L1-36, R-01)
    correr("programa", "note: Minecraft.exe igual al publicado", "L1-36", lambda: (
        ("rojo", f"no existe {EXE_NOTE}") if not os.path.exists(EXE_NOTE) else
        ("verde", f"SHA-1 {api.get('sha1', '')[:10]} igual al de la Casa") if A.sha1(EXE_NOTE).upper() == api.get("sha1", "").upper() else
        ("rojo", f"la note tiene {A.sha1(EXE_NOTE)[:10]} y la Casa publica {api.get('sha1', '')[:10]}")))
    correr("note", "Prism y Java", "", lambda: ("verde" if C.PRISM_EXE and os.path.exists(A.JAVA) else "rojo",
                                              f"Prism {'si' if C.PRISM_EXE else 'NO'}, Java delta {'si' if os.path.exists(A.JAVA) else 'NO'}"))
    correr("note", f"cuenta '{CUENTA_NOTE}'", "R-01", lambda: cuenta_ok(CUENTA_NOTE, cuentas_note()))
    est, cuenta_pc = {}, CUENTA_PC
    if pc_ok:
        try:
            est = pc("estado")
        except Exception as ex:
            anotar("pc", "estado", "revento", str(ex))
        if est:
            correr("programa", "PC: Minecraft.exe igual al publicado", "L1-36", lambda: (
                ("rojo", "no existe C:\\Games\\_scripts\\Minecraft.exe en la PC") if not est.get("exe_sha1") else
                ("verde", f"SHA-1 {est['exe_sha1'][:10]} igual al de la Casa") if est["exe_sha1"].upper() == api.get("sha1", "").upper() else
                ("rojo", f"la PC tiene {est['exe_sha1'][:10]} y la Casa publica {api.get('sha1', '')[:10]}: el programa de la PC esta atrasado")))
            correr("pc", "Prism y Java", "", lambda: ("verde" if est.get("prism") and est.get("java") else "rojo",
                                                    f"Prism {'si' if est.get('prism') else 'NO'}, Java delta {'si' if est.get('java') else 'NO'}"))
            cuentas = _lista(est.get("cuentas")) if est.get("cuentas_existe") else None
            correr("pc", f"cuenta '{CUENTA_PC}'", "R-01", lambda: cuenta_ok(CUENTA_PC, cuentas))
            if cuentas and CUENTA_PC not in cuentas:
                cuenta_pc = cuentas[0]
                anotar("pc", "cuenta que usa el banco", "dato", f"'{cuenta_pc}' (no esta '{CUENTA_PC}')")
            anotar("pc", "memoria libre", "dato", f"{est.get('libre_gb')} GB")

    # el mundo de prueba (nunca Apretundo ni Mundo conejito)
    anotar("note", "memoria libre antes del mundo de prueba", "dato", f"{M.libre_gb():.1f} GB")
    try:
        m, lista = crear_mundo()
        ctx["mundo"] = True
    except Exception as ex:
        anotar("mundo", "crear el mundo de prueba", "revento", str(ex))
        return
    r = M.prender(MID, log)
    if not r["ok"]:
        anotar("mundo", "prender el mundo de prueba", "rojo", r["motivo"], "L1-14")
        return
    anotar("mundo", "prender el mundo de prueba", "verde", f"'{lista['nombre']}' escuchando en :{m['puerto']} en {r.get('segundos', 0):.0f} s")

    # firewall de la note, leido (L1-12, L1-13)
    fw, nets = None, {}
    try:
        fw = leer_fw()
        nets = redes(fw)
        anotar("red", "reglas de entrada leidas", "dato", f"{len(fw['reglas'])} reglas habilitadas ({fw.get('con_programa')} filtros con programa); "
               + "; ".join(f"{k}: {v[1] or 'no conectada'}" for k, v in nets.items()))
    except Exception as ex:
        anotar("red", "leer el firewall", "revento", str(ex))
    vivos = [(x["id"], x["puerto"]) for x in M.leer() if x["estado"] == "vivo" and x["id"] != MID]
    servicios = [("la Casa", PUERTO_CASA), ("mundo de prueba", m["puerto"])] + \
                [(f"mundo {i}", p) for i, p in vivos if M.escucha(p)]
    for i, p in vivos:
        if not M.escucha(p):
            anotar("red", f"mundo {i} :{p}", "sin medir", "su server esta apagado (el banco no prende mundos de Fran)", "L1-12, L1-13")
    if fw:
        for nombre, puerto in servicios:
            exe = exe_del_puerto(puerto)
            for red, (_ip, cat) in nets.items():
                correr("firewall", f"{nombre} :{puerto} por la {red}", "L1-13" if red == "zerotier" else "L1-12",
                       lambda exe=exe, puerto=puerto, red=red, cat=cat: chequeo_fw(fw, exe, puerto, red, cat))

    # la red viva desde la PC (con el control: un puerto donde nadie escucha tiene que dar NO)
    if pc_ok:
        ips = {red: ip for red, (ip, _c) in nets.items() if ip} or {"zerotier": IP_ZT}
        try:
            rr = pc("red", Ips=",".join(ips.values()), Puertos=",".join(str(p) for _n, p in servicios) + f",{CONTROL}")
            tabla = {(x["ip"], int(x["puerto"])): x["conecta"] for x in _lista(rr.get("pruebas"))}
            mentira = [ip for ip in ips.values() if tabla.get((ip, CONTROL))]
            if mentira:
                anotar("red", "control: puerto sin nadie", "revento", f"la prueba dio SI en :{CONTROL} por {mentira}: el instrumento miente")
            else:
                anotar("red", "control: puerto sin nadie", "verde", f"la prueba da NO en :{CONTROL} (nadie escucha): discrimina")
                for nombre, puerto in servicios:
                    for red, ip in ips.items():
                        ok = tabla.get((ip, puerto))
                        anotar("red", f"desde la PC: {nombre} :{puerto} por la {red}", "verde" if ok else "rojo",
                               "conecta" if ok else "NO conecta (mirar el firewall de la misma fila)",
                               "L1-13" if red == "zerotier" else "L1-12")
        except Exception as ex:
            anotar("red", "desde la PC", "revento", str(ex))
        try:   # la linea de base de latencia note<->PC por cada red (Fran, 2026-12-05: para elegir la red en V2)
            lt = pc("latencia", Ips=",".join(ips.values()), Puertos=m["puerto"])
            red_de = {ip: red for red, ip in ips.items()}
            for x in _lista(lt.get("pruebas")):
                pg, tc = sorted(_lista(x.get("ping_ms"))), sorted(_lista(x.get("tcp_ms")))
                anotar("latencia", f"note<->PC por la {red_de.get(x['ip'], x['ip'])}", "dato",
                       (f"ping mediana {pg[len(pg) // 2]} ms, max {pg[-1]} ms, " if pg else "ping sin respuesta (ICMP cerrado), ")
                       + f"{x.get('perdidos')}/20 perdidos; TCP a :{m['puerto']} "
                       + (f"mediana {tc[len(tc) // 2]} ms, max {tc[-1]} ms ({len(tc)}/10)" if tc else "no conecta (0/10)"))
        except Exception as ex:
            anotar("latencia", "note<->PC", "revento", str(ex))

    # las instancias de prueba, por el contrato del programa (L1-03)
    correr("note", "instancia de prueba al dia con la lista", "L1-03, L1-26", lambda: (lambda d: (
        "verde" if d["ok"] else "rojo",
        f"sincronizar salio {d['rc']} en {d['segundos']} s ({d['sembrados']} sembrados del cache, {d['memoria_mb']} MB): {d['salida']}"))(
        instancia_note(lista, f"http://127.0.0.1:{PUERTO_CASA}/pack/mundo-{MID}.json")))
    ctx["inst_note"] = True
    correr("note", "instancia de prueba igual a la lista por SHA-1", "L1-03",
           lambda: jars_iguales(os.path.join(INST_NOTE, ".minecraft"), lista))
    correr("note", "options.txt legible despues de sincronizar (instancia nueva)", "L1-03, L1-26",
           lambda: opciones_legibles(os.path.join(INST_NOTE, ".minecraft")))
    pc_inst = False
    if pc_ok:
        def _pc_inst():
            ctx["inst_pc"] = True   # antes: si el SSH se corta a mitad, la instancia igual se saca de Prism al cerrar
            d = pc("instancia", tope=1200, Pack=f"http://{IP_ZT}:{PUERTO_CASA}/pack/mundo-{MID}.json", Nombre=NOMBRE_INST, Semilla=SEMILLA)
            ctx["pc_inst_d"] = d
            ctx["inst_pc"] = True
            return ("verde" if d.get("ok") else "rojo",
                    f"sincronizar salio {d.get('rc')} en {d.get('segundos')} s ({d.get('sembrados')} sembrados, {d.get('mods')} mods, "
                    f"{d.get('memoria_mb')} MB): {str(d.get('salida'))[-300:]}")
        pc_inst = correr("pc", "instancia de prueba al dia con la lista (por ZeroTier)", "L1-03, L1-26, L1-27", _pc_inst) in ("verde", "rojo")
        if pc_inst:
            rota = ctx.get("pc_inst_d", {}).get("opciones_rota")
            anotar("pc", "options.txt legible despues de sincronizar (instancia nueva)", "rojo" if rota else "verde",
                   (f"sincronizar.ps1 dejo options.txt ilegible para el juego: {rota} (el banco reparo solo su copia de prueba)"
                    if rota else "options.txt legible por el juego"), "L1-03, L1-26")
    correr("shaders", "cada shader con su cargador", "L1-03", lambda: shaders_cargador(lista))

    if o.sin_clientes:
        tps, tick = spark_tps(m)
        anotar("server", "TPS sin jugadores (base)", "dato", f"TPS 1 min {tps}, tick mediana {tick[0] if tick else None} ms")
        return

    # los dos clientes a la vez
    pc_libre = False
    if pc_ok and pc_inst:
        try:
            u = pc("enuso")
            juegos = [a["app"] for a in _lista(u.get("apps")) if a.get("juego")]
            if juegos and not o.forzar_pc:
                anotar("pc", "libre para jugar", "sin medir", f"la PC esta en uso ({', '.join(juegos)}): no se abre Minecraft encima (regla 3 de pc-casa-control)")
            else:
                pc_libre = True
                anotar("pc", "libre para jugar", "dato", "nadie juega en la PC" if not juegos else f"en uso ({', '.join(juegos)}) y --forzar-pc")
        except Exception as ex:
            anotar("pc", "libre para jugar", "revento", str(ex))
    nombres = [CUENTA_NOTE]
    ctx["note"] = abrir_note(m["puerto"])
    log(f"note: abriendo '{NOMBRE_INST}' con '{CUENTA_NOTE}' a 127.0.0.1:{m['puerto']}")
    if pc_libre:
        try:
            ab = pc("abrir", Nombre=NOMBRE_INST, Server=f"{IP_ZT}:{m['puerto']}", Cuenta=cuenta_pc)
            ctx["pc_abrir"] = ab
            nombres.append(cuenta_pc)
            log(f"PC: abriendo '{NOMBRE_INST}' con '{cuenta_pc}' a {IP_ZT}:{m['puerto']} (ZeroTier)")
        except Exception as ex:
            anotar("pc", "abrir el cliente", "revento", str(ex))
    entraron, otras = esperar_entradas(m, nombres, TOPE_ENTRAR_S)
    for n in nombres:
        anotar("clientes", f"'{n}' entra al mundo de prueba", "verde" if n in entraron else "rojo",
               f"entro a los {entraron[n]} s de abrir" if n in entraron else
               f"no entro en {TOPE_ENTRAR_S} s; el server dice: {' / '.join(otras[-3:]) or 'nada'}", "L1-12, L1-13")
    if otras:
        anotar("clientes", "lo que el server dijo de las conexiones", "dato", " / ".join(otras[-5:]))
    if entraron:
        log(f"{len(entraron)} adentro: {JUNTOS_S} s juntos")
        time.sleep(max(0, JUNTOS_S - 40))
        if o.sin_fps:
            # los FPS los mide Fran (2026-12-05): el banco no los toca; los dos siguen adentro el mismo tiempo para el TPS
            time.sleep(35)
            anotar("fps", "FPS de la PC y de la note", "sin medir", "el rendimiento lo mide Fran (el banco corrio con --sin-fps)", "16 5.2")
        else:
            fn = {}
            hilo = threading.Thread(target=fps_note, args=(30, fn))
            hilo.start()
            fp = {}
            if ctx.get("pc_abrir"):
                try:
                    fp = pc("fps", tope=120, Segundos=30)
                except Exception as ex:
                    fp = {"ok": False, "motivo": f"revento: {ex}"}
            hilo.join(90)
            time.sleep(5)   # 80 + 30 + 5: los dos adentro unos 120 s antes de preguntarle a spark por el ultimo minuto
            correr("fps", "PC (mediana con los dos adentro)", "16 5.2", lambda: veredicto_fps(fp, FPS_PISO["pc"]) if ctx.get("pc_abrir")
                   else ("sin medir", "el cliente de la PC no se abrio"))
            correr("fps", "note (mediana con los dos adentro)", "16 5.2", lambda: veredicto_fps(fn, FPS_PISO["note"]))
        quien = " y ".join(entraron)
        try:
            tps, tick = spark_tps(m)
            anotar("server", f"TPS del ultimo minuto con {quien}", "sin medir" if tps is None else ("verde" if tps >= TPS_PISO else "rojo"),
                   "spark no respondio" if tps is None else f"{tps} TPS (piso {TPS_PISO})", "L1-14")
            anotar("server", "tiempo por tick (mediana del ultimo minuto)", "sin medir" if not tick else ("verde" if tick[0] <= A.TICK_MS else "rojo"),
                   "spark no respondio" if not tick else f"{tick[0]} ms (95 %: {tick[1]} ms), tope {A.TICK_MS} ms", "L1-37")
        except Exception as ex:
            anotar("server", "spark tps", "revento", str(ex))
    else:
        anotar("server", "TPS con jugadores", "sin medir", "nadie entro al mundo de prueba")
    correr("logs", "note: excepciones e Iris en debug.log", "L1-24", lambda: veredicto_logs(logs_note(ctx["note"]["t0"])))
    if ctx.get("pc_abrir"):
        correr("logs", "PC: excepciones e Iris en debug.log", "L1-24", lambda: veredicto_logs(pc("logs", Nombre=NOMBRE_INST, Desde=ctx["pc_abrir"]["desde"])))


def cierre(ctx):
    """Devuelve todo lo que el banco toco, pase lo que pase en la corrida."""
    if ctx.get("note"):
        try:
            anotar("cierre", "cliente de la note cerrado", "dato", f"{cerrar_note(ctx['note'])} java cerrados")
        except Exception as ex:
            anotar("cierre", "cliente de la note", "revento", str(ex))
    if ctx.get("inst_pc") or ctx.get("pc_abrir"):
        try:
            ab = ctx.get("pc_abrir") or {}
            d = pc("cerrar", Nombre=NOMBRE_INST, Desde=ab.get("desde") or datetime.datetime.now().astimezone().isoformat(),
                   PrismAntes="si" if ab.get("prism_antes", True) else "no")
            anotar("cierre", "PC devuelta", "verde" if d.get("instancia_fuera") else "rojo",
                   f"{d.get('cerrados')} java cerrados, instancia fuera de Prism: {d.get('instancia_fuera')}, javaw vivos {d.get('java_vivos')}")
        except Exception as ex:
            anotar("cierre", "PC", "revento", str(ex))
    if ctx.get("inst_note"):
        try:
            anotar("cierre", "instancia de la note fuera de Prism", "verde" if guardar_inst_note() else "rojo", GUARDADA_NOTE)
        except Exception as ex:
            anotar("cierre", "instancia de la note", "revento", str(ex))
    if ctx.get("mundo"):
        try:
            a = M.apagar(MID, log)
            ap = M.apartar(MID, log)
            anotar("cierre", "mundo de prueba apagado y apartado", "verde" if a["ok"] else "rojo", f"{a.get('motivo') or 'apagado'}; {ap}")
        except Exception as ex:
            anotar("cierre", "mundo de prueba", "revento", str(ex))
    if ctx.get("casa_por_banco"):
        anotar("cierre", "la Casa vuelve a quedar apagada", "verde" if apagar_casa() else "rojo", "como estaba al empezar")
    if "huellas" in ctx:
        despues = huellas()
        if despues.get("mundos.json") != ctx["huellas"].get("mundos.json"):
            actual = open(M.REGISTRO, "rb").read()
            if json.loads(actual) == json.loads(ctx["registro"]):
                open(M.REGISTRO, "wb").write(ctx["registro"])
                despues = huellas()
                log("mundos.json: mismo contenido con otros bytes; vuelto a los bytes de antes")
        cambio = sorted(k for k in set(despues) | set(ctx["huellas"]) if despues.get(k) != ctx["huellas"].get(k))
        anotar("cierre", "lo publicado de Fran igual por SHA-1", "rojo" if cambio else "verde",
               f"cambiaron: {', '.join(cambio)}" if cambio else f"{len(despues)} archivos iguales (mundo-apretundo.json, mundo-conejito.json, mundos.json incluidos)")


def informe(nombre, t0, titulo, opciones):
    os.makedirs(BANCO, exist_ok=True)
    cuenta = {}
    for r in R:
        cuenta[r["estado"]] = cuenta.get(r["estado"], 0) + 1
    rojos = [r for r in R if r["estado"] in ("rojo", "revento", "no anda")]
    md = [f"# {titulo} — {time.strftime('%Y-%m-%d %H:%M')}", "",
          f"Corrida de {round((time.time() - t0) / 60, 1)} min, opciones: {opciones or 'ninguna'}. Generado por "
          f"`tienda/banco_noche.py` (minecraft-amigos); no arregla nada.", "",
          "**Resultado:** " + ", ".join(f"{v} {k}" for k, v in sorted(cuenta.items())), "",
          "## Los rojos" + (" (la lista de V2)" if "sabotaje" not in nombre else ""), ""]
    md += [f"- **{r['grupo']} / {r['chequeo']}** ({r['estado']}): {r['detalle']}" + (f" — {r['req']}" if r["req"] else "") for r in rojos] or ["- ninguno"]
    md += ["", "## Todos los chequeos", "", "| Grupo | Chequeo | Estado | Detalle | Req |", "|---|---|---|---|---|"]
    md += [f"| {r['grupo']} | {r['chequeo']} | {r['estado']} | {r['detalle'].replace('|', '/')} | {r['req']} |" for r in R]
    md += ["", "## El registro", "", "```"] + LOG + ["```", ""]
    open(os.path.join(BANCO, nombre + ".md"), "w", encoding="utf-8").write("\n".join(md))
    json.dump({"fecha": time.strftime("%Y-%m-%d %H:%M"), "segundos": round(time.time() - t0), "opciones": opciones,
               "cuenta": cuenta, "chequeos": R, "registro": LOG},
              open(os.path.join(BANCO, nombre + ".json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    log(f"informe: {os.path.join(BANCO, nombre + '.md')}")


# --- los saboteadores: cada uno, control en verde, sabotaje en rojo POR SU MOTIVO, y el estado devuelto ---

def _veredicto(caso, e_ctrl, e_sab, motivo, devuelto, extra=""):
    det = R[-1]["detalle"] if R else ""
    anda = e_ctrl == "verde" and e_sab == "rojo" and motivo and devuelto
    anotar(caso, "el saboteador", "anda" if anda else "no anda",
           f"control {e_ctrl}, sabotaje {e_sab} {'por su motivo' if motivo else 'POR OTRO MOTIVO'}, "
           f"estado {'devuelto' if devuelto else 'NO devuelto'}{extra}")


def sab_casa():
    estaba = casa() is not None
    if not estaba and not prender_casa():
        raise RuntimeError("no se pudo prender la Casa para el control")
    e1 = correr("casa", "control: la Casa prendida", "L1-36", ver_casa)
    apagar_casa()
    e2 = correr("casa", "sabotaje: la Casa apagada", "L1-36", ver_casa)
    motivo = "no responde" in R[-1]["detalle"]
    if estaba:
        prender_casa()
    _veredicto("casa", e1, e2, motivo, (casa() is not None) == estaba)


ESCUCHA = """import java.net.*;
public class Escucha { public static void main(String[] a) throws Exception {
  ServerSocket s = new ServerSocket(Integer.parseInt(a[0])); s.setSoTimeout(Integer.parseInt(a[1]) * 1000);
  try { while (true) s.accept().close(); } catch (SocketTimeoutException e) { } s.close(); } }
"""


def sab_firewall():
    d = os.path.join(BANCO, "sabotaje")
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "Escucha.java"), "w").write(ESCUCHA)
    subprocess.run([JAVAC, "-d", d, os.path.join(d, "Escucha.java")], check=True, capture_output=True, creationflags=SIN_VENTANA)
    jre = os.path.dirname(os.path.dirname(A.JAVA))
    copia = os.path.join(d, "java-sin-regla")
    if os.path.exists(copia):
        shutil.rmtree(copia)
    for raiz, _dirs, files in os.walk(jre):   # el mismo java, en otra ruta: ninguna regla lo nombra
        dst = os.path.join(copia, os.path.relpath(raiz, jre))
        os.makedirs(dst, exist_ok=True)
        for f in files:
            try:
                os.link(os.path.join(raiz, f), os.path.join(dst, f))
            except OSError:
                shutil.copy2(os.path.join(raiz, f), os.path.join(dst, f))
    java_copia = os.path.join(copia, "bin", "java.exe")
    fw = leer_fw()
    nets = {k: v for k, v in redes(fw).items() if v[0]}
    procs = [subprocess.Popen([A.JAVA, "-cp", d, "Escucha", "25596", "90"], creationflags=SIN_VENTANA),
             subprocess.Popen([java_copia, "-cp", d, "Escucha", "25597", "90"], creationflags=SIN_VENTANA)]
    try:
        time.sleep(4)
        rr = pc("red", Ips=",".join(ip for ip, _c in nets.values()), Puertos="25596,25597")
        tabla = {(x["ip"], int(x["puerto"])): x["conecta"] for x in _lista(rr.get("pruebas"))}
        # la red donde el java real pasa es la del control; si en ninguna pasa, el control queda en rojo
        red = next((k for k, (ip, _c) in nets.items() if tabla.get((ip, 25596))), next(iter(nets), None))
        ip, cat = nets.get(red, (None, None))
        e1 = correr("firewall", f"control: el java de los servers por la {red}", "L1-12, L1-13", lambda: (
            ("verde" if tabla.get((ip, 25596)) else "rojo"),
            f"{'conecta' if tabla.get((ip, 25596)) else 'NO conecta'} desde la PC; estatico: {chequeo_fw(fw, A.JAVA, 25596, red, cat)[1]}"))
        def _sab():
            est, det = chequeo_fw(fw, java_copia, 25597, red, cat)
            vivo = tabla.get((ip, 25597))
            return ("rojo" if est == "rojo" and not vivo else "verde" if vivo else est,
                    f"{'conecta' if vivo else 'NO conecta'} desde la PC; estatico: {det}")
        e2 = correr("firewall", f"sabotaje: el mismo java sin regla por la {red}", "L1-12, L1-13", _sab)
        motivo = "ninguna regla" in R[-1]["detalle"] and "NO conecta" in R[-1]["detalle"]
    finally:
        for p in procs:
            if p.poll() is None:
                p.kill()
        time.sleep(1)
        shutil.rmtree(copia, ignore_errors=True)
    _veredicto("firewall", e1, e2, motivo, not os.path.exists(copia) and not M.escucha(25596) and not M.escucha(25597),
               " (Windows puede dejar en la note un aviso de firewall por el java copiado: se cierra con Cancelar)")


def _mc_de_prueba(lista):
    mc = os.path.join(GUARDADA_NOTE, ".minecraft")
    if os.path.isdir(os.path.join(mc, "mods")):
        return mc
    mc = os.path.join(BANCO, "sabotaje", "instancia", ".minecraft")   # sin la de prueba: una igual, sembrada del cache
    for e in lista["mods"]:
        if e["lado"] == "server":
            continue
        dst = os.path.join(mc, CARPETA.get(e.get("tipo", "mod"), "mods"), e["archivo"])
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if not os.path.exists(dst) and os.path.exists(os.path.join(A.CACHE, e["archivo"])):
            os.link(os.path.join(A.CACHE, e["archivo"]), dst)
    return mc


def sab_jar():
    # la lista con la que se sincroniza la instancia de prueba: la de Apretundo con spark solo del lado del server
    # (como en crear_mundo); con la de Apretundo tal cual el control salia rojo por spark (2026-12-05)
    lista = json.load(open(M.lista_de(ORIGEN), encoding="utf-8"))
    lista["mods"] = [dict(e, lado="server") if e["slug"] == "spark" else e for e in lista["mods"]]
    mc = _mc_de_prueba(lista)
    e1 = correr("jar", f"control: la instancia de prueba ({mc})", "L1-03", lambda: jars_iguales(mc, lista))
    v = next(e for e in lista["mods"] if e["lado"] != "server" and e.get("tipo", "mod") == "mod")
    p, cache = os.path.join(mc, "mods", v["archivo"]), os.path.join(A.CACHE, v["archivo"])
    os.remove(p)   # el enlace, no el archivo del cache
    open(p, "wb").write(b"no soy un jar: sabotaje del banco de la noche")
    try:
        e2 = correr("jar", f"sabotaje: {v['archivo']} corrupto", "L1-03", lambda: jars_iguales(mc, lista))
        motivo = "SHA-1 distinto" in R[-1]["detalle"] and v["archivo"] in R[-1]["detalle"]
    finally:
        os.remove(p)
        try:
            os.link(cache, p)
        except OSError:
            shutil.copy2(cache, p)
    e3 = correr("jar", "devuelto", "L1-03", lambda: jars_iguales(mc, lista))
    _veredicto("jar", e1, e2, motivo, e3 == "verde" and A.sha1(cache) == v["sha1"], "; el cache intacto")


def sab_shader():
    lista = json.load(open(M.lista_de(ORIGEN), encoding="utf-8"))
    e1 = correr("shader", "control: los shaders de Apretundo", "L1-03", lambda: shaders_cargador(lista))
    v = next((e for e in lista["mods"] if e.get("tipo") == "shader"), None)
    if not v:
        raise RuntimeError("la lista de Apretundo no trae shaders")
    e2 = correr("shader", f"sabotaje: {v['archivo']} pide OptiFine", "L1-03",
                lambda: shaders_cargador(lista, forzar={v["slug"]: ["optifine"]}))
    motivo = "optifine" in R[-1]["detalle"]
    _veredicto("shader", e1, e2, motivo, True, " (el sabotaje es en memoria: no toca archivos)")


def sab_cuenta():
    cs = cuentas_note()
    e1 = correr("cuenta", f"control: '{CUENTA_NOTE}' en la note", "R-01", lambda: cuenta_ok(CUENTA_NOTE, cs))
    e2 = correr("cuenta", "sabotaje: 'nadie-banco'", "R-01", lambda: cuenta_ok("nadie-banco", cs))
    motivo = "no hay cuenta 'nadie-banco'" in R[-1]["detalle"]
    _veredicto("cuenta", e1, e2, motivo, cuentas_note() == cs, " (solo lectura de accounts.json)")


SABOTEADORES = {"casa": sab_casa, "firewall": sab_firewall, "jar": sab_jar, "shader": sab_shader, "cuenta": sab_cuenta}


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--sin-clientes", action="store_true")
    ap.add_argument("--forzar-pc", action="store_true")
    ap.add_argument("--sin-fps", action="store_true", help="no mide los FPS (los mide Fran, 2026-12-05); el resto corre igual")
    ap.add_argument("--sabotaje", choices=list(SABOTEADORES) + ["todos"])
    o = ap.parse_args()
    os.makedirs(BANCO, exist_ok=True)
    t0, fecha = time.time(), time.strftime("%Y-%m-%d-%H%M")
    opciones = " ".join(a for a in sys.argv[1:])
    if o.sabotaje:
        for caso in (list(SABOTEADORES) if o.sabotaje == "todos" else [o.sabotaje]):
            try:
                SABOTEADORES[caso]()
            except Exception as ex:
                anotar(caso, "el saboteador", "revento", f"{type(ex).__name__}: {ex}")
        informe(f"{fecha}-sabotaje", t0, "Banco de la noche: los saboteadores", opciones)
        return 0 if all(r["estado"] == "anda" for r in R if r["chequeo"] == "el saboteador") else 1
    ctx = {}
    try:
        corrida(o, ctx)
    except Exception as ex:
        anotar("banco", "la corrida", "revento", f"{type(ex).__name__}: {ex}")
    finally:
        cierre(ctx)
        informe(fecha, t0, "Banco de la noche", opciones)
    return 1 if any(r["estado"] in ("rojo", "revento") for r in R) else 0


if __name__ == "__main__":
    sys.exit(main())
