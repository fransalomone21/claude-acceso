"""Registro de mundos de la Casa (S2 de Minecraft Casa, 2026-11-30): un server por mundo, sin tope (R-06).

  mundos.json            C:\\Users\\frans\\MinecraftServer\\tienda\\mundos.json (la Casa es duena; el programa solo lee)
  publicado\\mundo-<id>.json   la lista de cada mundo, mismo formato que lista.json (L1-03, L1-50)
  respaldos\\<id>\\<fecha>\\   lista.json + copia del mundo, antes de cada cambio de mods (L1-38)
  apartados\\                  lo que se aparta (nunca se borra)

  python mundos.py                       lista los mundos con su estado
  python mundos.py --migrar              crea mundos.json la primera vez (Apretundo, conejito y los congelados)
  python mundos.py --prender <id> | --apagar <id> | --volver <id>

Cada entrada: id, nombre, combo, concepto, version, puerto, carpeta (relativa a la Casa o absoluta), nivel, ram_gb,
estado ('vivo' recibe mods; 'congelado' se juega como esta), instancia (Prism) y legado (archivos de publicado que la
S2 sigue escribiendo para que Minecraft.exe y las instancias de hoy no se rompan hasta la S3).
"""
import argparse, ctypes, json, os, re, shutil, socket, subprocess, sys, time

from perfil import P

RAIZ = os.environ.get("TIENDA_RAIZ", P["raiz"])
REGISTRO = os.path.join(RAIZ, "mundos.json")
PUBLICADO = os.path.join(RAIZ, "publicado")
RESPALDOS = os.path.join(RAIZ, "respaldos")
APARTADOS = os.path.join(RAIZ, "apartados")
PUERTO_DESDE = 25571                      # los nuevos: el primero libre desde aca (25565-25570 ya tienen dueno)
RESERVADOS = {P["puerto_prueba"], 25599}  # server de prueba y el puerto de control de probar_red.py
MARGEN_GB = 2                             # L1-52 [TBR]: Windows y el cliente de Fran
SERVERS = r"C:\Users\frans\MinecraftServer"

# la primera vez (Fran, 2026-11-30): lo que era PROPIOS de armar.py y el server de la tienda, mas los congelados
INICIAL = [
    {"id": "apretundo", "nombre": "Apretundo", "combo": "todo", "concepto": "todo lo que anda junto, sin choques",
     "version": "1.21.1-neoforge", "puerto": 25568, "carpeta": "server", "nivel": "mundo-todo", "ram_gb": 8,
     "estado": "vivo", "instancia": "Tienda 1.21.1", "legado": ["lista.json", "combo-todo.json"]},
    {"id": "conejito", "nombre": "Mundo conejito", "combo": "granja-bichos", "concepto": "granja, bichos, conejos y espacio",
     "version": "1.21.1-neoforge", "puerto": 25570, "carpeta": "server-conejito", "nivel": "mundo-granja-bichos",
     "ram_gb": 8, "estado": "vivo", "instancia": "Conejito 1.21.1", "legado": ["combo-granja-bichos.json"]},
    {"id": "vegeta", "nombre": "Vegeta", "combo": None, "concepto": "el mundo con Agus, 1.21.4 Fabric (R-05)",
     "version": "1.21.4-fabric", "puerto": 25566, "carpeta": SERVERS + r"\agus-1.21.4", "nivel": "world", "ram_gb": 8,
     "estado": "congelado", "instancia": "Nuevo 1.21.4", "legado": []},
    {"id": "bmc5", "nombre": "Better MC 5", "combo": None, "concepto": "Better MC 5 entero, sin estaciones",
     "version": "1.21.1-neoforge", "puerto": 25567, "carpeta": SERVERS + r"\bmc5", "nivel": "mundo", "ram_gb": 8,
     "estado": "congelado", "instancia": None, "legado": []},
    {"id": "juntada", "nombre": "La juntada", "combo": None, "concepto": "fase 1: el mundo de los hermanos, 1.21.4 Fabric",
     "version": "1.21.4-fabric", "puerto": 25565, "carpeta": SERVERS + r"\juntada", "nivel": "hermanos-2026-11-15",
     "ram_gb": 6, "estado": "congelado", "instancia": None, "legado": []},
]


class Error(Exception):
    pass


def leer():
    if not os.path.exists(REGISTRO):
        raise Error(f"no existe {REGISTRO}: correr 'python mundos.py --migrar' una vez")
    return json.load(open(REGISTRO, encoding="utf-8"))


def escribir(ms):
    tmp = REGISTRO + ".tmp"
    json.dump(ms, open(tmp, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    os.replace(tmp, REGISTRO)


def uno(mid, ms=None):
    m = next((x for x in (ms if ms is not None else leer()) if x["id"] == mid), None)
    if m is None:
        raise Error(f"no hay un mundo '{mid}' en mundos.json")
    return m


def carpeta(m):
    return m["carpeta"] if os.path.isabs(m["carpeta"]) else os.path.join(RAIZ, m["carpeta"])


def lista_de(mid):
    return os.path.join(PUBLICADO, f"mundo-{mid}.json")


def estilo_de(mid):
    return os.path.join(PUBLICADO, f"estilo-{mid}.json")


def lista_servida(mid):
    """La lista que baja cada maquina: el pack del mundo mas todos los shaders y texturas, sin prender ninguno."""
    d = json.load(open(lista_de(mid), encoding="utf-8"))
    if os.path.exists(estilo_de(mid)):
        tiene = {e["archivo"].lower() for e in d["mods"]}
        d["mods"] = d["mods"] + [e for e in json.load(open(estilo_de(mid), encoding="utf-8"))["mods"] if e["archivo"].lower() not in tiene]
    return d


def migrar(log=print):
    """Crea mundos.json y las listas mundo-<id>.json de los vivos, copiando lo publicado de hoy (mismo SHA-1)."""
    if os.path.exists(REGISTRO):
        log(f"ya existe {REGISTRO}: no se pisa")
        return leer()
    for m in INICIAL:
        if m["estado"] == "vivo":
            origen = os.path.join(PUBLICADO, m["legado"][-1])   # combo-<id>.json: la copia probada de ese mundo
            shutil.copy2(origen, lista_de(m["id"]))
    escribir(INICIAL)
    log(f"mundos.json con {len(INICIAL)} mundos")
    return INICIAL


def _slug(nombre):
    s = re.sub(r"[^a-z0-9]+", "-", nombre.lower().translate(str.maketrans("áéíóúñü", "aeiounu"))).strip("-")
    return s or "mundo"


def escucha(puerto, host="127.0.0.1"):
    # En Windows un puerto local CERRADO no se rechaza al toque: el connect reintenta y tarda ~2 s (medido el 2026-12-05:
    # 2,05 s). Con tope de 1 s, /api/mundos tardaba 1 s por mundo apagado (5,1 s con 5 mundos) y el programa lo pide
    # cada 5 s. Uno abierto en la misma maquina acepta en milisegundos: 0,2 s alcanza.
    tope = 0.2 if host in ("127.0.0.1", "localhost") else 1
    try:
        socket.create_connection((host, puerto), timeout=tope).close()
        return True
    except OSError:
        return False


def puerto_libre(ms):
    usados = {m["puerto"] for m in ms} | RESERVADOS
    p = PUERTO_DESDE
    while p in usados or escucha(p):
        p += 1
    return p


ICONOS = ("gatito", "conejitos", "vegeta")   # los logos de tienda/iconos (van adentro del exe y en Prism como mc-<icono>)


def nuevo(nombre, combo, ms, ram_gb=8, concepto="", icono=None):
    """L1-51: la entrada de un mundo nuevo (no se registra hasta que se publica probado)."""
    base = _slug(nombre)
    mid, i = base, 2
    while any(m["id"] == mid for m in ms) or os.path.exists(os.path.join(RAIZ, f"server-{mid}")):
        mid, i = f"{base}-{i}", i + 1
    return {"id": mid, "nombre": nombre, "combo": combo, "concepto": concepto, "version": "1.21.1-neoforge",
            "puerto": puerto_libre(ms), "carpeta": f"server-{mid}", "nivel": f"mundo-{mid}", "ram_gb": ram_gb,
            "estado": "vivo", "instancia": None, "legado": [], "icono": icono if icono in ICONOS else None}


def registrar(m):
    ms = leer()
    if any(x["id"] == m["id"] for x in ms):
        raise Error(f"ya hay un mundo '{m['id']}'")
    escribir(ms + [m])


def actualizar(m):
    escribir([m if x["id"] == m["id"] else x for x in leer()])


# --- respaldo y volver al de ayer (L1-38) ---

DIARIOS_QUE_QUEDAN = 7   # E2: los respaldos diarios que se guardan por mundo


def respaldar(m, log=print, tipo="cambio", nombre=None):
    """Antes de cambiar los mods (tipo 'cambio'): la lista vigente y una copia del mundo. Con el server prendido la copia
    se hace igual y queda marcada 'en caliente'. El diario (E2) va a 'diario-<fecha>' y no entra a 'volver al de ayer'."""
    stamp = time.strftime("%Y%m%d-%H%M%S")
    # el diario y el de antes de forzar un apagado trabado no entran a 'volver al de ayer'
    dst = os.path.join(RESPALDOS, m["id"], {"diario": "diario-", "forzado": "forzado-", "partido": "partido-", "mano": "mano-"}.get(tipo, "") + stamp)
    os.makedirs(dst, exist_ok=True)
    if os.path.exists(lista_de(m["id"])):
        shutil.copy2(lista_de(m["id"]), os.path.join(dst, "lista.json"))
    nivel = os.path.join(carpeta(m), m["nivel"])
    if os.path.isdir(nivel):
        # session.lock lo tiene tomado el server prendido: no se copia (no es parte del mundo)
        shutil.copytree(nivel, os.path.join(dst, "mundo"), ignore=shutil.ignore_patterns("session.lock"))
    caliente = escucha(m["puerto"])
    with open(os.path.join(dst, "respaldo.json"), "w", encoding="utf-8") as f:   # combo y cartas: volver tambien vuelve lo elegido en Mods
        json.dump({"mundo": m["id"], "fecha": stamp, "en_caliente": caliente, "tipo": tipo, "nombre": nombre, "combo": m.get("combo"), "cartas": m.get("cartas", [])}, f, ensure_ascii=False)
    log(f"respaldo {tipo} de {m['nombre']}: {dst}" + (" (server prendido: en caliente)" if caliente else ""))
    return dst


def respaldos(mid):
    """Los de antes de cada cambio de mods (los que usa 'volver al de ayer'), del mas viejo al mas nuevo."""
    d = os.path.join(RESPALDOS, mid)
    return sorted(os.path.join(d, x) for x in os.listdir(d) if not x.startswith(("diario-", "forzado-", "partido-", "mano-"))) if os.path.isdir(d) else []


def diarios(mid):
    d = os.path.join(RESPALDOS, mid)
    return sorted(os.path.join(d, x) for x in os.listdir(d) if x.startswith("diario-")) if os.path.isdir(d) else []


def ultimo_respaldo(mid):
    """'2026-12-05 18:20' del respaldo mas nuevo (de cualquier tipo), o None. Lo muestra el semaforo del programa."""
    fechas = [os.path.basename(r).replace("diario-", "") for r in respaldos(mid) + diarios(mid)]
    fechas = [f for f in fechas if re.fullmatch(r"\d{8}-\d{6}", f)]
    if not fechas:
        return None
    f = max(fechas)
    return f"{f[:4]}-{f[4:6]}-{f[6:8]} {f[9:11]}:{f[11:13]}"


def respaldar_quieto(m, tipo, log=print, nombre=None):
    """Con el server prendido, guarda en el momento (save-off, save-all flush), copia y vuelve a save-on. Si no puede escribir en
    la consola, o el server esta apagado, copia igual."""
    pudo = consola(m["id"], "save-off")
    try:
        if pudo and consola(m["id"], "save-all flush"):
            time.sleep(15)   # save-all flush escribe todos los chunks antes de devolver; 15 s alcanza con mundos de cientos de MB
        return respaldar(m, log, tipo=tipo, nombre=nombre)
    finally:
        if pudo:   # si se apago el autoguardado, vuelve SIEMPRE
            consola(m["id"], "save-on")


def respaldo_diario(m, log=print):
    """E2: el del dia; deja los ultimos DIARIOS_QUE_QUEDAN."""
    dst = respaldar_quieto(m, "diario", log)
    for viejo in diarios(m["id"])[:-DIARIOS_QUE_QUEDAN]:
        shutil.rmtree(viejo, ignore_errors=True)
        log(f"respaldo diario viejo de {m['nombre']} borrado: {os.path.basename(viejo)} (quedan {DIARIOS_QUE_QUEDAN})")
    return dst


def volver(mid, log=print, cual=None):
    """Deja la lista y el mundo como estaban antes del ultimo cambio de mods, o como en la copia 'cual' (el nombre de su carpeta; la
    copia elegida queda donde estaba). Lo de ahora se aparta, no se borra.
    Con el server prendido no se hace: el server pisaria el mundo devuelto al guardar."""
    import relevo as R
    with R.candado(mid):
        return _volver(mid, log, cual)


def _volver(mid, log, cual=None):
    import relevo as R
    m = uno(mid)
    if escucha(m["puerto"]):
        raise Error(f"el server de {m['nombre']} esta prendido (:{m['puerto']}): apagarlo antes de volver al de ayer")
    R.traer(mid, log) if R.activo(m) else None   # docs/25: solo se toca el mundo donde esta el testigo
    rs = [r for r in ([os.path.join(RESPALDOS, mid, cual)] if cual else respaldos(mid)) if os.path.exists(os.path.join(r, "lista.json"))]
    if not rs:
        raise Error(f"{m['nombre']} no tiene respaldos")
    r = rs[-1]
    aparte = os.path.join(APARTADOS, f"{mid}-antes-de-volver-{time.strftime('%Y%m%d-%H%M%S')}")
    os.makedirs(aparte, exist_ok=True)
    if os.path.exists(lista_de(mid)):
        shutil.move(lista_de(mid), os.path.join(aparte, "lista.json"))
    shutil.copy2(os.path.join(r, "lista.json"), lista_de(mid))
    for f in m.get("legado", []):
        shutil.copy2(lista_de(mid), os.path.join(PUBLICADO, f))
    nivel = os.path.join(carpeta(m), m["nivel"])
    if os.path.isdir(os.path.join(r, "mundo")):
        if os.path.isdir(nivel):
            shutil.move(nivel, os.path.join(aparte, "mundo"))
        shutil.copytree(os.path.join(r, "mundo"), nivel)
    try:
        era = json.load(open(os.path.join(r, "respaldo.json"), encoding="utf-8"))
    except (OSError, ValueError):
        era = {}
    m = {k: v for k, v in uno(mid).items() if k != "pendientes"}   # lo que esperaba al server era para el mundo de antes
    actualizar(dict(m, combo=era.get("combo"), cartas=era["cartas"]) if "cartas" in era else m)
    if not cual:
        os.replace(r, os.path.join(aparte, "respaldo-usado"))   # el respaldo usado sale de la pila: el siguiente es el anterior
    log(f"{m['nombre']} volvio al respaldo {os.path.basename(r)}; lo de antes quedo en {aparte}")
    return aparte


def apartar(mid, log=print):
    """Saca un mundo del registro sin borrar nada: carpeta, lista y respaldos van a apartados\\."""
    ms = leer()
    import relevo as R
    m = uno(mid, ms)
    if escucha(m["puerto"]):
        raise Error(f"el server de {m['nombre']} esta prendido: apagarlo antes de apartarlo")
    R.exigir(mid)
    aparte = os.path.join(APARTADOS, f"{mid}-{time.strftime('%Y%m%d-%H%M%S')}")
    os.makedirs(aparte)
    for src in (carpeta(m) if not os.path.isabs(m["carpeta"]) else None, lista_de(mid), os.path.join(RESPALDOS, mid)):
        if src and os.path.exists(src):
            shutil.move(src, os.path.join(aparte, os.path.basename(src)))
    json.dump(m, open(os.path.join(aparte, "entrada.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    escribir([x for x in ms if x["id"] != mid])
    log(f"{m['nombre']} apartado en {aparte}")
    return aparte


# --- memoria y servers (L1-52) ---

def libre_gb():
    class M(ctypes.Structure):
        _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong), ("ullTotalPhys", ctypes.c_ulonglong),
                    ("ullAvailPhys", ctypes.c_ulonglong), ("ullTotalPageFile", ctypes.c_ulonglong),
                    ("ullAvailPageFile", ctypes.c_ulonglong), ("ullTotalVirtual", ctypes.c_ulonglong),
                    ("ullAvailVirtual", ctypes.c_ulonglong), ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]
    m = M(); m.dwLength = ctypes.sizeof(M)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return m.ullAvailPhys / 2**30


def aviso_memoria(m, libre=None):
    """L1-52: '' si entra; el aviso si la memoria libre queda debajo de la del server mas MARGEN_GB."""
    import relevo as R
    libre, ram = libre_gb() if libre is None else libre, R.ram_gb(m)
    falta = ram + MARGEN_GB
    if libre < falta:
        return (f"no entra: el server de {m['nombre']} pide {ram} GB y quedan {libre:.1f} GB libres "
                f"(hacen falta {falta} GB con el margen de {MARGEN_GB} GB): apaga otro server o cerra programas")
    return ""


_procesos = {}   # id -> Popen de los servers que prendio este proceso (se apagan escribiendo stop)
CTRL_C_S = 15    # a los 15 s del stop con el puerto abierto, el stop no llego: Ctrl+C a su consola (herramientas/ctrl-c.ps1)
HERR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "herramientas")
JDK = r"C:\Program Files\Java\jdk-21\bin"
AGENTE = os.path.join(RAIZ, "jvm", "agente.jar")   # herramientas/jvm/SaveAgent.java compilado (fuera del repo)
_k32 = ctypes.WinDLL("kernel32", use_last_error=True) if os.name == "nt" else None
if _k32:
    _k32.OpenProcess.restype, _k32.OpenProcess.argtypes = ctypes.c_void_p, [ctypes.c_uint32, ctypes.c_int, ctypes.c_uint32]
    _k32.WaitForSingleObject.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
    _k32.CloseHandle.argtypes = [ctypes.c_void_p]


def _vivo(pid):
    """True mientras el proceso exista (se lo mira, no se lo toca)."""
    h = _k32.OpenProcess(0x00100000 | 0x1000, 0, pid)   # SYNCHRONIZE | PROCESS_QUERY_LIMITED_INFORMATION
    if not h:
        return ctypes.get_last_error() == 5              # 5: acceso denegado (existe); 87: ya no existe
    try:
        return _k32.WaitForSingleObject(h, 0) == 0x102   # WAIT_TIMEOUT: sigue corriendo
    finally:
        _k32.CloseHandle(h)


def jugadores(m):
    """Quienes estan adentro segun logs/latest.log del server (sin RCON): joined menos left."""
    log = os.path.join(carpeta(m), "logs", "latest.log")
    adentro = []
    try:
        for l in open(log, encoding="utf-8", errors="replace"):
            j = re.search(r"\]: (\S+) joined the game", l) or re.search(r"\]: (\S+) left the game", l)
            if j:
                (adentro.append if "joined" in l else (lambda n: n in adentro and adentro.remove(n)))(j.group(1))
    except OSError:
        pass
    return adentro


def sello(mid):
    """Cambia cuando se publica algo de ese mundo (mods, shaders, texturas): el programa lo mira cada 5 s y se pone al dia."""
    return "-".join(str(os.stat(f).st_mtime_ns) for f in (lista_de(mid), estilo_de(mid)) if os.path.exists(f))


def estado():
    """/api/mundos: el registro mas si cada server esta prendido y quien juega."""
    import relevo as R
    out = []
    # la Casa de la PC recien instalada todavia no tiene ningun mundo: no es un error
    for m in (leer() if os.path.exists(REGISTRO) or R.publica() else []):
        prendido = escucha(m["puerto"])
        out.append(dict(m, prendido=prendido, jugadores=jugadores(m) if prendido else [],
                        lista=os.path.exists(lista_de(m["id"])), sello=sello(m["id"]), respaldos=len(respaldos(m["id"])),
                        ultimo_respaldo=ultimo_respaldo(m["id"])))
    R.completar(out)   # donde esta prendido y quien tiene el testigo, si hay mas de una Casa (docs/25)
    return {"mundos": out, "libre_gb": round(libre_gb(), 1), "margen_gb": MARGEN_GB}


def prender(mid, log=print, libre=None, forzar=False, esperar=True, extras=()):
    """Pone al dia el server del mundo (los vivos) y lo prende sin ventana; avisa y no prende si no entra en memoria.
    extras: jars que van a mods/ solo esta vez (Chunky al pregenerar); el proximo prender los saca."""
    import armar as A, relevo as R
    m = uno(mid)
    if escucha(m["puerto"]):
        return {"ok": True, "motivo": "ya estaba prendido"}
    # un mundo a la vez (Fran, 2026-12-05): el que este prendido se apaga guardando si esta vacio; con gente adentro no
    # se saca a nadie: se avisa quien esta y se apaga con su boton
    for o in leer():
        if o["id"] == mid or not escucha(o["puerto"]):
            continue
        adentro = jugadores(o)
        if adentro:
            return {"ok": False, "ocupado": o["id"], "motivo": f"{o['nombre']} está prendido con {', '.join(adentro)} "
                    f"adentro: que salgan, o apagalo con «Apagar server», y después JUGAR"}
        log(f"un mundo a la vez: apago {o['nombre']} (vacío) antes de prender {m['nombre']}")
        r = apagar(o["id"], log)
        if not r["ok"]:
            return {"ok": False, "motivo": f"no pude apagar {o['nombre']} antes de prender {m['nombre']}: {r['motivo']}"}
    aviso = aviso_memoria(m, libre)
    if aviso and not forzar:
        log(f"AVISO: {aviso}")
        return {"ok": False, "motivo": aviso}
    with R.candado(mid):   # desde que se mira el testigo hasta que el proceso existe, nadie lo puede ceder
        if R.activo(m):
            R.retener(mid)      # prendido desde una consola: la Casa no lo sube mientras arranca
            R.traer(mid, log)   # si lo tiene la otra maquina, viene con el mundo; si no contesta, levanta y no se prende
            m = uno(mid)
        d = carpeta(m)
        if m["estado"] == "vivo":
            if R.publica():
                A.sincronizar_server(log, mundo=mid)
            else:
                R.preparar_local(m)
            for j in extras:
                shutil.copy2(j, os.path.join(d, "mods", os.path.basename(j)))
            cmd, cwd = A.comando_server(), d
        else:   # los congelados se prenden con lo suyo, sin tocarles los mods
            bat = next((os.path.join(d, b) for b in ("start.bat", "iniciar-server.bat", "run.bat") if os.path.exists(os.path.join(d, b))), None)
            if not bat:
                return {"ok": False, "motivo": f"{m['nombre']} no tiene start.bat en {d}"}
            cmd, cwd = ["cmd", "/c", bat], d
        R.nuevo_turno(mid)
        salida = open(os.path.join(d, "server-prendido-por-la-casa.log"), "w", encoding="utf-8")
        p = subprocess.Popen(cmd, cwd=cwd, stdin=subprocess.PIPE, stdout=salida, stderr=subprocess.STDOUT, text=True,
                             # prioridad normal explicita: sin esto hereda la de la Casa, y baja lo traba (2026-12-17)
                             creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0) | getattr(subprocess, "NORMAL_PRIORITY_CLASS", 0))
        _procesos[mid] = p
    log(f"prendiendo {m['nombre']} en :{m['puerto']}")
    if not esperar:
        return {"ok": True, "motivo": ""}
    t0 = time.time()
    while time.time() - t0 < 300 and p.poll() is None:
        if escucha(m["puerto"]):
            log(f"{m['nombre']} escuchando en :{m['puerto']} ({time.time() - t0:.0f} s)")
            import reglas, threading
            threading.Thread(target=reglas.al_prender, args=(mid, log), daemon=True).start()
            return {"ok": True, "motivo": "", "segundos": time.time() - t0}
        time.sleep(2)
    return {"ok": False, "motivo": f"{m['nombre']} no escucho en :{m['puerto']} (mirar {salida.name})"}


def _pid_del_puerto(puerto):
    r = subprocess.run(["powershell", "-NoProfile", "-Command",
                        f"(Get-NetTCPConnection -LocalPort {puerto} -State Listen -ErrorAction SilentlyContinue | Select-Object -First 1).OwningProcess"],
                       capture_output=True, text=True, errors="replace")
    return int(r.stdout.strip()) if r.stdout.strip().isdigit() else None


def consola(mid, texto):
    """Escribe una linea en la consola del server del mundo (los de la tienda no tienen RCON): por su entrada si lo prendio
    esta Casa, o pegandose a su ventana (escribir-en-consola.ps1). True si la escribio."""
    m = uno(mid)
    if not escucha(m["puerto"]):
        return False
    p = _procesos.get(mid)
    if p and p.poll() is None:
        try:
            p.stdin.write(texto + "\n"); p.stdin.flush()
            return True
        except OSError:
            return False
    pid = _pid_del_puerto(m["puerto"])
    if not pid:
        return False
    script = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "herramientas", "escribir-en-consola.ps1")
    r = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", script, "-Proceso", str(pid),
                        "-Texto", texto], capture_output=True, text=True, errors="replace")
    return r.returncode == 0


def apagar(mid, log=print, tope=120):
    """Apaga el server del mundo guardando, y da ok recien cuando el PROCESO termino: el puerto se cierra al empezar el
    apagado, antes de guardar. 1) stop: por su entrada si lo prendio esta Casa, o escrito en su consola (los prendidos
    con su .bat). 2) Si a los CTRL_C_S s el puerto sigue abierto, el stop no llego (la entrada quedo atada a una Casa
    anterior, medido 2026-12-05): Ctrl+C a su consola; el gancho de apagado de Minecraft guarda igual. 3) Si al tope
    sigue vivo, se trabo guardando (Vegeta, 29/11): _forzar (Fran, 2026-12-05: «fuerza y cierra», avisando)."""
    m = uno(mid)
    if not escucha(m["puerto"]):
        return {"ok": True, "motivo": "ya estaba apagado"}
    pid = _pid_del_puerto(m["puerto"])
    if not pid:
        return {"ok": False, "motivo": f"no encuentro el proceso que escucha en :{m['puerto']}"}
    nivel = os.path.join(carpeta(m), m["nivel"], "level.dat")
    t0, ctrl_c = time.time(), False
    p = _procesos.get(mid)
    if p and p.poll() is None:
        try:
            p.stdin.write("stop\n"); p.stdin.flush()
        except OSError:
            pass
    else:
        subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", os.path.join(HERR, "escribir-en-consola.ps1"),
                        "-Proceso", str(pid)], capture_output=True, text=True, errors="replace")
    while time.time() - t0 < tope:
        if not _vivo(pid):
            _procesos.pop(mid, None)
            guardado = os.path.exists(nivel) and os.path.getmtime(nivel) >= t0 - 1
            log(f"{m['nombre']} apagado en {time.time() - t0:.0f} s" + (" (con Ctrl+C)" if ctrl_c else "")
                + ("" if guardado else f": OJO, no vi {nivel} escrito al cerrar"))
            return {"ok": True, "motivo": "" if guardado else "se cerró, pero no vi el mundo escrito al cerrar"}
        if not ctrl_c and time.time() - t0 > CTRL_C_S and escucha(m["puerto"]):
            ctrl_c = True
            r = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", os.path.join(HERR, "ctrl-c.ps1"),
                                "-Proceso", str(pid)], capture_output=True, text=True, errors="replace",
                               creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            log(f"{m['nombre']} no contesto al stop en {CTRL_C_S} s: {r.stdout.strip() or r.stderr.strip()}")
        time.sleep(2)
    return _forzar(m, pid, log)


def _agente(log):
    """El jar de herramientas/jvm/SaveAgent.java, compilado con el JDK 21 la primera vez (y cuando cambia la fuente)."""
    fuente = os.path.join(HERR, "jvm", "SaveAgent.java")
    if os.path.exists(AGENTE) and os.path.getmtime(AGENTE) >= os.path.getmtime(fuente):
        return AGENTE
    clases = os.path.join(os.path.dirname(AGENTE), "clases")
    shutil.rmtree(clases, ignore_errors=True)
    os.makedirs(clases)
    subprocess.run([os.path.join(JDK, "javac.exe"), "--release", "21", "-d", clases, fuente], check=True, capture_output=True, text=True)
    man = os.path.join(os.path.dirname(AGENTE), "man.txt")
    with open(man, "w", encoding="ascii") as f:
        f.write("Agent-Class: SaveAgent\n")
    subprocess.run([os.path.join(JDK, "jar.exe"), "cfm", AGENTE, man, "-C", clases, "."], check=True, capture_output=True, text=True)
    log(f"agente de guardado compilado: {AGENTE}")
    return AGENTE


def _guardar_a_la_fuerza(m, pid, log, tope=45):
    """Le carga al java trabado el agente que encola un guardado de todos los chunks sin esperar a los que no terminaron
    (herramientas/jvm/LEEME.md; asi se salvo Vegeta el 29/11). True si el agente dice que guardo."""
    salida = os.path.join(os.path.dirname(AGENTE), f"guardado-{m['id']}-{time.strftime('%Y%m%d-%H%M%S')}.txt")
    try:
        r = subprocess.run([os.path.join(JDK, "java.exe"), os.path.join(HERR, "jvm", "Attach.java"), str(pid), _agente(log),
                            "auto;" + salida], capture_output=True, text=True, errors="replace", timeout=60)
        log(f"agente en {m['nombre']}: {r.stdout.strip() or r.stderr.strip()[-300:]}")
    except Exception as e:
        log(f"agente de guardado: {e}")
        return False
    t0 = time.time()
    while time.time() - t0 < tope:
        try:
            with open(salida, encoding="utf-8", errors="replace") as f:
                if "guardado en el hilo del server: true" in f.read():
                    return True
        except OSError:
            pass
        time.sleep(2)
    return False


def _forzar(m, pid, log):
    """Trabado guardando al apagar: respaldo del mundo como esta en disco, guardado a la fuerza con el agente y se cierra
    el proceso. Avisa que tuvo que forzar, y si no pudo confirmar el guardado lo dice."""
    log(f"{m['nombre']} sigue vivo y trabado al apagar: respaldo, guardado a la fuerza y cierre")
    try:
        destino = respaldar(m, log, tipo="forzado")
    except Exception as e:
        destino = None
        log(f"respaldo antes de forzar: fallo ({e})")
    guardo = _guardar_a_la_fuerza(m, pid, log)
    if guardo:
        time.sleep(10)   # el guardado sin flush deja la escritura de los chunks al hilo de E/S: tiempo antes de cerrar
    subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], capture_output=True, text=True, errors="replace")
    for _ in range(15):
        if not _vivo(pid):
            break
        time.sleep(1)
    _procesos.pop(m["id"], None)
    if _vivo(pid):
        return {"ok": False, "motivo": f"{m['nombre']} se trabó al apagar y no lo pude cerrar (proceso {pid})"}
    resp = f"respaldo en {destino}" if destino else "SIN respaldo"
    if guardo:
        return {"ok": True, "forzado": True, "motivo": f"Se trabó guardando: lo guardé a la fuerza y lo cerré ({resp})."}
    return {"ok": False, "forzado": True, "motivo": f"Se trabó guardando y NO pude confirmar el guardado; lo cerré igual "
            f"({resp}): puede faltar lo de los últimos minutos."}


ESTILOS = os.path.join(RAIZ, "estilos")   # shaders\\ y texturas\\: los que tienen TODAS las compus


def _fuentes_estilo(m):
    """De donde salen: la carpeta de estilos, la misma para todo mundo vivo; en uno congelado, su instancia en la note."""
    if m["estado"] == "vivo":
        return (("shader", os.path.join(ESTILOS, "shaders")), ("resourcepack", os.path.join(ESTILOS, "texturas")))
    mc = os.path.join(os.environ["APPDATA"], "PrismLauncher", "instances", m["instancia"] or m["nombre"], ".minecraft")
    return (("shader", os.path.join(mc, "shaderpacks")), ("resourcepack", os.path.join(mc, "resourcepacks")))


def _zips_estilo(m):
    return [(tipo, n, os.path.join(d, n)) for tipo, d in _fuentes_estilo(m) for n in (sorted(os.listdir(d)) if os.path.isdir(d) else [])
            if n.lower().endswith(".zip") and os.path.isfile(os.path.join(d, n))]


def _firma_estilo(m):
    return [[tipo, n, os.path.getsize(f), os.stat(f).st_mtime_ns] for tipo, n, f in _zips_estilo(m)]


def estilo_atrasado(m):
    """Cambio la carpeta de estilos y la lista de este mundo todavia no lo sabe. Los estilos son de 1.21.1."""
    if m["estado"] != "vivo" or not m["version"].startswith("1.21.1") or not os.path.isdir(ESTILOS):
        return False
    try:
        return json.load(open(estilo_de(m["id"]), encoding="utf-8")).get("firma") != _firma_estilo(m)
    except (OSError, ValueError):
        return True


def publicar_estilo(mid, log=print):
    """Los shaders y texturas de un mundo, para todas las compus. Fran, 2026-12-24: «todos deberian tenerlas en sus maquinas y poder
    elegir en la app cuales usar». Van a estilo-<id>.json, aparte del pack (publicar mods no los borra); la Casa los suma al servir
    la lista y el exe los baja sin prenderlos ('opcional'): cada uno elige. La Casa lo corre sola cuando cambia la carpeta
    (tienda._estilos). En un mundo congelado ('solo_estilo'), los de su instancia: python mundos.py --estilo vegeta.
    Los archivos se publican por su SHA-1: nombres con espacios y simbolos no viajan bien en una URL."""
    import hashlib
    m = uno(mid)
    vivo, firma = m["estado"] == "vivo", _firma_estilo(m)
    destino = os.path.join(PUBLICADO, f"estilo-{mid}")
    os.makedirs(destino, exist_ok=True)
    entradas = []
    for tipo, n, f in _zips_estilo(m):
        with open(f, "rb") as z:
            sha = hashlib.sha1(z.read()).hexdigest()
        if not os.path.exists(os.path.join(destino, sha + ".zip")):
            shutil.copy2(f, os.path.join(destino, sha + ".zip"))
        entradas.append({"tipo": tipo, "archivo": n, "sha1": sha, "url": f"estilo-{mid}/{sha}.zip", "lado": "client", **({"opcional": True} if vivo else {})})
    lista = {"nombre": m["nombre"], "publicado": time.strftime("%Y-%m-%d %H:%M:%S"), "solo_estilo": not vivo, "mods": entradas,
             **({"firma": firma} if vivo else {})}
    with open(estilo_de(mid) if vivo else lista_de(mid), "w", encoding="utf-8") as f:
        json.dump(lista, f, indent=1)   # ASCII: el exe lee nombres con simbolos sin depender de la codificacion
    log(f"estilo de {m['nombre']}: {len(entradas)} shaders y texturas publicados")
    return lista


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--migrar", action="store_true")
    a.add_argument("--prender"); a.add_argument("--apagar"); a.add_argument("--volver"); a.add_argument("--estilo")
    o = a.parse_args()
    try:
        if o.migrar:
            migrar(); sys.exit(0)
        if o.prender:
            r = prender(o.prender)
            if r["ok"] and _procesos.get(o.prender):   # desde la consola: queda prendido hasta escribir stop aca
                print("prendido: escribir 'stop' para apagarlo")
                p = _procesos[o.prender]
                for l in sys.stdin:
                    p.stdin.write(l); p.stdin.flush()
                    if l.strip() == "stop":
                        break
                p.wait()
            sys.exit(0 if r["ok"] else 1)
        if o.apagar:
            sys.exit(0 if apagar(o.apagar)["ok"] else 1)
        if o.volver:
            volver(o.volver); sys.exit(0)
        if o.estilo:
            publicar_estilo(o.estilo); sys.exit(0)
        for m in estado()["mundos"]:
            print(f"{m['id']:12} {m['estado']:9} :{m['puerto']}  {'PRENDIDO' if m['prendido'] else 'apagado':8} {m['nombre']}")
    except Error as e:
        print(f"ERROR: {e}"); sys.exit(1)
