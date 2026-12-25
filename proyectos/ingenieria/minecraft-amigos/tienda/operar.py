"""La operacion que se repite, en UN programa (E0 de docs/20-plan-hasta-terminar.md; Fran, 2026-12-05: «un buen programa
... que funcione siempre y se use siempre el mismo, mas si vamos a realizar 400 veces la misma operacion»).

Lo pesado corre ADENTRO de la Casa (tienda.py): es el unico proceso que tiene la entrada de los servers que prendio (por
ahi van 'say', 'save-all' y 'stop': los servers de la tienda no tienen RCON). La pagina, el exe y esta consola solo PIDEN
(POST /api/armar) y miran el avance (GET /api/estado). Cortar al que mira no corta el trabajo.

  python operar.py publicar <mundo> [--sumar a,b] [--sacar c] [--sin-pc]
        el unico camino para cambiar los mods de un mundo: barreras 1 y 2; si el pack no cambio, no prueba nada; si
        cambio, UNA prueba (server y cliente a la vez); si falla, nombra la carta culpable; aviso a los de adentro,
        apagar, respaldo, publicar, prender (espera hasta 5 min), la PC al dia por SSH; una linea de resumen.
        Correrlo dos veces no rompe nada: lo que ya esta hecho no se repite.
  python operar.py abrir <mundo> --pc|--note [--cuenta X]    el server prendido y el juego abierto, en segundo plano
  python operar.py estado                                    servers, quien esta adentro, respaldos, el exe en cada maquina

Requisitos: L0-10, L1-02, L1-05, L1-06, L1-38, L1-49 (publicar); L1-04 (la PC al dia); L1-51 (crear).
"""
import argparse, base64, json, os, re, socket, subprocess, sys, time, urllib.error, urllib.parse, urllib.request

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)

from perfil import P

PUERTO_CASA = P["puerto_web"]
CASA = f"http://127.0.0.1:{PUERTO_CASA}"
RAIZ = os.environ.get("TIENDA_RAIZ", P["raiz"])
REGISTROS = os.path.join(RAIZ, "operar")
LLAVE = os.path.join(os.path.expanduser("~"), ".ssh", "pc-cable")
PC = "Fran@10.147.20.3"                     # la PC por ZeroTier (va directo por la red de casa: docs/18-red-v2.md)
PC_EXE = r"C:\Games\_scripts\Minecraft.exe"
NOTE_EXE = os.path.join(os.path.expanduser("~"), "MinecraftServer", "lanzador", "Minecraft.exe")
NOTE_ZT = "10.147.20.2"
AVISO_S = 30                                # lo que tienen los de adentro entre el aviso y el apagado
CULPABLES_MAX = 4                           # cartas nuevas que se prueban sueltas si la prueba falla (2-4 min cada una)


# ============================== lo que corre adentro de la Casa ==============================

def _cartas_actuales(cur, m):
    """El mundo = su combo + sus cartas (armar.cartas_de)."""
    cb = next((c for c in cur["combos"] if c["id"] == m.get("combo")), None)
    base = list(cb["cartas"]) if cb else []
    return base + [c for c in m.get("cartas", []) if c not in base]


def _pedido(cur, m, cartas, reemplazar, sumar, sacar):
    """Del pedido (la pagina manda cartas; la consola manda sumar/sacar) a lo que entiende armar: (cartas, reemplazar,
    todas las cartas que va a tener el mundo)."""
    cb = next((c for c in cur["combos"] if c["id"] == m.get("combo")), None)
    if cartas is not None:   # la pagina: sin reemplazar, las cartas se suman al combo del mundo (como armar)
        if reemplazar or not cb:
            return list(cartas), True, list(cartas)
        return list(cartas), False, list(cb["cartas"]) + [c for c in cartas if c not in cb["cartas"]]
    todas = [c for c in _cartas_actuales(cur, m) if c not in sacar]
    todas += [c for c in sumar if c not in todas]
    if cb and all(c in todas for c in cb["cartas"]):
        return [c for c in todas if c not in cb["cartas"]], False, todas
    return todas, True, todas


def _server_al_dia(m, lista):
    """El server prendido tiene en mods/ exactamente los jars de lado server/both de lo publicado (por nombre)."""
    import mundos as M
    d = os.path.join(M.carpeta(m), "mods")
    quiero = {e["archivo"] for e in lista["mods"] if e.get("lado") != "client" and e.get("tipo", "mod") == "mod"}
    try:
        tengo = {f for f in os.listdir(d) if f.endswith(".jar")}
    except OSError:
        return False
    return tengo == quiero


def _bajar_server(m, log):
    """Aviso a los de adentro (por la consola, 'say') y apagar guardando. Levanta si no se apaga: no se publica nada."""
    import mundos as M
    if not M.escucha(m["puerto"]):
        return
    adentro = M.jugadores(m)
    if adentro:
        M.consola(m["id"], f"say Se reinicia el server en {AVISO_S} segundos para sumar mods. Vuelvan a entrar en unos minutos.")
        log(f"adentro: {', '.join(adentro)}: aviso por la consola y {AVISO_S} s")
        time.sleep(AVISO_S)
    r = M.apagar(m["id"], log)
    if not r["ok"]:
        raise RuntimeError(f"no pude apagar el server de {m['nombre']}: {r['motivo']}")


def _culpable(cur, viejas, todas, log):
    """La prueba fallo: primero el Doctor sobre los logs de la prueba; si no nombra a nadie, las cartas nuevas sueltas
    (con el nucleo), hasta CULPABLES_MAX. Devuelve la frase para el resumen ('' si no pudo nombrar a nadie)."""
    import armar as A, cliente as C, doctor as D
    cat, _ = A.cargar()
    jars = [os.path.join(A.CACHE, v["archivo"]) for v in cat["versiones"].values() if os.path.exists(os.path.join(A.CACHE, v["archivo"]))]
    for ruta in (os.path.join(A.PRUEBA, "ultimo-fallo.log"), os.path.join(C.MC_DIR, "logs", "debug.log")):
        if os.path.exists(ruta) and time.time() - os.path.getmtime(ruta) < 1800:
            dx = D.diagnosticar(D.leer(ruta), jars)
            if dx:
                return f"el Doctor nombra a {dx[0][0]}: {dx[0][1]}"
    nuevas = [c for c in todas if c not in viejas]
    if not nuevas:
        return ""
    if len(nuevas) > CULPABLES_MAX:
        return f"son {len(nuevas)} cartas nuevas: sumalas de a {CULPABLES_MAX} o menos para que pueda nombrar la que falla"
    callado = lambda _m: None
    for c in nuevas:
        log(f"buscando la culpable: pruebo la carta {c} sola (con los de base)...")
        r = A.armar([c], None, log=callado, hasta="jars")
        if not r["ok"]:
            return f"la carta {c} sola ya no pasa: {r['motivo']}"
        es = r["es"]
        A.lado_por_jar(es, callado)
        malos = A.pruebas(es, callado)
        if malos:
            return f"la culpable es la carta {c}: {' | '.join(malos)}"
        log(f"la carta {c} sola anda")
    return "cada carta nueva anda sola: choca con algo que el mundo ya tiene (mandale el log a la sesion)"


def publicar(mid, cartas=None, reemplazar=False, sumar=(), sacar=(), log=print, pc=True):
    """El unico camino para cambiar los mods de un mundo. Devuelve {ok, motivo, segundos, mundo, resumen}."""
    import armar as A, mundos as M
    t0 = time.time()
    os.makedirs(REGISTROS, exist_ok=True)
    archivo = os.path.join(REGISTROS, f"{time.strftime('%Y%m%d-%H%M%S')}-{mid}.log")
    reg = open(archivo, "w", encoding="utf-8", buffering=1)

    def dicho(t):
        reg.write(time.strftime("%H:%M:%S ") + t + "\n")
        log(t)

    def fin(ok, motivo=""):
        resumen = (f"{'LISTO' if ok else 'NO'} {mid}: {motivo or 'publicado y prendido'} ({time.time() - t0:.0f} s; log {archivo})")
        dicho(resumen)
        reg.close()
        return {"ok": ok, "motivo": motivo, "segundos": time.time() - t0, "mundo": mid, "resumen": resumen}

    try:
        m = M.uno(mid)
        if m["estado"] != "vivo":
            return fin(False, f"{m['nombre']} esta congelado: se juega como esta, no recibe mods (R-05)")
        import relevo as R
        if R.activo(m) and not R.tiene(mid):   # el mundo esta en la otra maquina: primero vuelve (docs/25)
            R.traer(mid, dicho)
            m = M.uno(mid)
        cat, cur = A.cargar()
        ids = {c["id"] for c in cur["cartas"]}
        malas = [c for c in list(sumar) + list(sacar) + list(cartas or []) if c not in ids]
        if malas:
            return fin(False, f"no existen las cartas {', '.join(malas)} (estan en datos/curado.json)")
        viejas = _cartas_actuales(cur, m)
        cs, reemp, todas = _pedido(cur, m, cartas, reemplazar, list(sumar), list(sacar))
        dicho(f"{m['nombre']}: {len(todas)} cartas" + (f" (suma {', '.join(c for c in todas if c not in viejas)})" if set(todas) - set(viejas) else "")
              + (f" (saca {', '.join(c for c in viejas if c not in todas)})" if set(viejas) - set(todas) else ""))

        # 1. barreras 1 y 2, y si el pack es el mismo que el publicado no se prueba nada
        r = A.armar(cs, None, mundo=mid, reemplazar=reemp, hasta="jars", log=dicho)
        if not r["ok"]:
            return fin(False, f"no pasa las barreras: {r['motivo']}")
        lista_pub = json.load(open(M.lista_de(mid), encoding="utf-8")) if os.path.exists(M.lista_de(mid)) else None
        igual = lista_pub is not None and {e["sha1"] for e in r["es"]} == {e["sha1"] for e in lista_pub["mods"]}
        if igual:
            dicho("el pack es el mismo que el publicado: no pruebo nada")
            nuevo = dict(m, combo=None if reemp else m.get("combo"), cartas=cs if (cs or reemp) else m.get("cartas", []))
            if (nuevo.get("combo"), nuevo.get("cartas")) != (m.get("combo"), m.get("cartas")):
                M.actualizar(nuevo)
                dicho("cartas del mundo anotadas")
        else:
            # 2. UNA prueba (server y cliente a la vez); 3. antes de publicar, aviso y apagar; respaldo y publicar (armar)
            try:
                r = A.armar(cs, None, mundo=mid, reemplazar=reemp, log=dicho, antes_de_publicar=lambda: _bajar_server(m, dicho))
            except RuntimeError as e:
                return fin(False, str(e))
            if not r["ok"]:
                culpa = _culpable(cur, viejas, todas, dicho) if r.get("fallo") == "pruebas" else ""
                return fin(False, r["motivo"] + (f" -- {culpa}" if culpa else ""))
            lista_pub = json.load(open(M.lista_de(mid), encoding="utf-8"))

        # 4. el server con lo publicado, prendido (el que quedo prendido con otros mods se reinicia)
        m = M.uno(mid)
        if M.escucha(m["puerto"]) and not _server_al_dia(m, lista_pub):
            dicho("el server esta prendido con otros mods: lo reinicio")
            try:
                _bajar_server(m, dicho)
            except RuntimeError as e:
                return fin(False, str(e))
        if not M.escucha(m["puerto"]):
            p = M.prender(mid, dicho)
            if not p["ok"]:
                import doctor as D
                dx = D.de_mundo(mid)["resumen"]
                return fin(False, f"publicado, pero el server no prendio: {p['motivo']} (Doctor: {dx})")
        else:
            dicho(f"el server de {m['nombre']} ya estaba prendido con lo publicado")

        # 5. la PC al dia, sin ventanas
        if pc:
            dicho("la PC: " + pc_al_dia(m))
        return fin(True)
    except Exception as e:   # nunca un publicado a medias sin decirlo
        return fin(False, f"error: {e}")


def crear(nombre, combo=None, cartas=(), icono=None, ram_gb=8, log=print):
    """L1-51 + E5: el mundo nuevo nace probado, con su primer respaldo y con el apagado solo del cuidador."""
    import armar as A, mundos as M
    _, cur = A.cargar()
    cb = next((c for c in cur["combos"] if c["id"] == combo), None)
    concepto = (cb.get("concepto") or {}).get("es") if cb else ""
    r = A.armar(list(cartas), combo, log=log, nuevo={"nombre": nombre, "combo": combo, "ram_gb": ram_gb,
                                                       "concepto": concepto or (cb["nombre"] if cb else "a medida"), "icono": icono})
    if r.get("ok") and r.get("mundo"):
        M.respaldar(M.uno(r["mundo"]), log)
    return r


def _ssh(comando, tope):
    """PowerShell en la PC por SSH, sin ventanas (como banco_noche: el comando va codificado)."""
    b64 = base64.b64encode(comando.encode("utf-16-le")).decode()
    return subprocess.run(["ssh", "-o", "ConnectTimeout=10", "-o", "BatchMode=yes", "-i", LLAVE, PC,
                           f"powershell -NoProfile -ExecutionPolicy Bypass -EncodedCommand {b64}"],
                          capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=tope,
                          creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))


def _ps(s):
    return "'" + s.replace("'", "''") + "'"


def pc_al_dia(m):
    """Minecraft.exe --al-dia <mundo> <.minecraft> en la PC. Si tiene el juego abierto o no tiene la instancia, lo dice:
    el comando previo de Prism la pone al dia al abrir (L1-04)."""
    if not os.path.exists(LLAVE):
        return f"sin la llave {LLAVE}: se pone al dia sola al abrir"
    inst = m.get("instancia") or m["nombre"]
    cmd = f"""
$mc = Join-Path $env:APPDATA ('PrismLauncher\\instances\\' + {_ps(inst)} + '\\.minecraft')
$exe = {_ps(PC_EXE)}
if (-not (Test-Path -LiteralPath $mc)) {{ 'RES:no tiene la instancia todavia: la crea el primer JUGAR'; return }}
if (Get-Process javaw -ErrorAction SilentlyContinue) {{ 'RES:tiene el juego abierto: se pone al dia sola al volver a abrir'; return }}
if (-not (Test-Path -LiteralPath $exe)) {{ 'RES:no tiene ' + $exe; return }}
$p = Start-Process -FilePath $exe -ArgumentList @('--al-dia', {_ps(m['id'])}, ('"' + $mc + '"')) -Wait -PassThru -WindowStyle Hidden
$t = Get-Content -LiteralPath (Join-Path (Split-Path $exe) 'al-dia.txt') -Encoding UTF8 -ErrorAction SilentlyContinue
'RES:salida ' + $p.ExitCode + ' | ' + ($t -join ' ')
"""
    try:
        r = _ssh(cmd, 900)
    except subprocess.TimeoutExpired:
        return "no termino en 15 min: se pone al dia sola al abrir"
    res = [l[4:] for l in r.stdout.splitlines() if l.startswith("RES:")]
    if res:
        return res[-1]
    return f"no contesta por SSH (salida {r.returncode}): se pone al dia sola al abrir"


# ============================== el cuidador (E2): corre en un hilo de la Casa ==============================

APAGAR_VACIO_MIN = float(os.environ.get("CASA_APAGAR_VACIO_MIN", "20"))
# el respaldo diario (save-off / save-all / copia / save-on) queda apagado hasta probarlo con un server de verdad
RESPALDO_DIARIO = os.environ.get("CASA_RESPALDO_DIARIO") == "1"
_vacio_desde = {}


def cuidar(log=print, ocupado=lambda: False):
    """Una vuelta (la Casa la llama cada minuto). Apagado solo: TODO server prendido del registro (Apretundo, conejito y
    tambien Vegeta) que lleva APAGAR_VACIO_MIN sin nadie se apaga guardando; si alguien entra, la cuenta vuelve a cero.
    Los minutos cuentan desde que la Casa lo ve vacio: recien prendido, los jugadores tienen ese tiempo para entrar.
    Respaldo diario de los vivos prendidos, solo con CASA_RESPALDO_DIARIO=1."""
    import mundos as M
    if ocupado():   # publicando: no se apaga ni se respalda por debajo
        return
    hoy = time.strftime("%Y%m%d")
    for m in M.leer():
        mid = m["id"]
        if not M.escucha(m["puerto"]):
            _vacio_desde.pop(mid, None)
            continue
        try:
            if RESPALDO_DIARIO and m["estado"] == "vivo" and not any(os.path.basename(d).startswith("diario-" + hoy) for d in M.diarios(mid)):
                M.respaldo_diario(m, log)
            if M.jugadores(m):
                _vacio_desde.pop(mid, None)
                continue
            desde = _vacio_desde.setdefault(mid, time.time())
            if time.time() - desde >= APAGAR_VACIO_MIN * 60:
                log(f"cuidador: {m['nombre']} lleva {APAGAR_VACIO_MIN:g} min sin nadie: lo apago")
                M.apagar(mid, log)
                _vacio_desde.pop(mid, None)
        except Exception as e:
            log(f"cuidador: {m['nombre']}: {e}")


# ============================== la consola: pide a la Casa y mira ==============================

def _escucha(puerto, host="127.0.0.1"):
    try:
        socket.create_connection((host, puerto), timeout=0.5).close()
        return True
    except OSError:
        return False


def _http(metodo, ruta, cuerpo=None, tope=30):
    datos = json.dumps(cuerpo).encode() if cuerpo is not None else None
    q = urllib.request.Request(CASA + ruta, data=datos, method=metodo, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(q, timeout=tope) as r:
            return r.status, json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b"{}")


def asegurar_casa():
    """La Casa prendida (la misma que arranca la tarea mc-casa: casa_sola.pyw, sin ventana)."""
    if _escucha(PUERTO_CASA):
        return True
    print("la Casa esta apagada: la prendo")
    pyw = os.path.join(os.path.dirname(sys.executable), "pythonw.exe")
    subprocess.Popen([pyw if os.path.exists(pyw) else sys.executable, os.path.join(AQUI, "casa_sola.pyw")], cwd=AQUI,
                     creationflags=0x00000008 | 0x00000200)   # DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP
    for _ in range(60):
        time.sleep(0.5)
        if _escucha(PUERTO_CASA):
            return True
    print("la Casa no prendio: mirar MinecraftServer\\tienda\\casa.log")
    return False


def seguir():
    """Imprime el avance de la Casa hasta que termina; devuelve el resultado."""
    n = 0
    while True:
        try:
            _, e = _http("GET", "/api/estado", tope=10)
        except OSError:
            time.sleep(2)
            continue
        for l in e.get("log", [])[n:]:
            if not l.startswith("bajado "):
                print(l, flush=True)
        n = len(e.get("log", []))
        if not e.get("ocupado") and e.get("resultado") is not None:
            return e["resultado"]
        time.sleep(1.5)


def cli_publicar(o):
    if not asegurar_casa():
        return 1
    pedido = {"quien": "fran", "mundo": o.mundo, "sumar": [c for c in o.sumar.split(",") if c], "sacar": [c for c in o.sacar.split(",") if c],
              "pc": not o.sin_pc}
    code, r = _http("POST", "/api/armar", pedido)
    if code == 409:
        print("ya hay una operacion en curso en la Casa: sigo esa (despues corre esto de nuevo si era otra cosa)")
    elif code != 202:
        print(f"la Casa no lo empezo ({code}): {r.get('error') or r}")
        return 1
    res = seguir()
    print(res.get("resumen") or ("LISTO" if res.get("ok") else f"NO: {res.get('motivo')}"))
    return 0 if res.get("ok") else 1


def _mundo(mid):
    _, r = _http("GET", "/api/mundos", tope=15)
    m = next((x for x in r.get("mundos", []) if x["id"] == mid), None)
    if not m:
        raise SystemExit(f"no hay un mundo '{mid}' (estan: {', '.join(x['id'] for x in r.get('mundos', []))})")
    return m


def cli_abrir(o):
    if not asegurar_casa():
        return 1
    m = _mundo(o.mundo)
    cuenta = o.cuenta or ("APRETIN1" if o.pc else "fran")
    if not re.fullmatch(r"[A-Za-z0-9_]{3,16}", cuenta):
        print(f"cuenta invalida para el server: {cuenta!r} (letras, numeros y _, de 3 a 16)")
        return 1
    print(f"prendiendo {m['nombre']}...", flush=True)
    code, r = _http("POST", f"/api/server/{m['id']}/prender", {}, tope=330)
    if code != 200 or not r.get("ok"):
        print(f"el server no prendio: {r.get('motivo')}")
        return 1
    inst = m.get("instancia") or m["nombre"]
    if o.note:
        mc = os.path.join(os.environ["APPDATA"], "PrismLauncher", "instances", inst, ".minecraft")
        if os.path.exists(NOTE_EXE) and os.path.isdir(mc):
            subprocess.run([NOTE_EXE, "--al-dia", m["id"], mc])
        prism = os.path.join(os.environ["LOCALAPPDATA"], "Programs", "PrismLauncher", "prismlauncher.exe")
        subprocess.Popen([prism, "--launch", inst, "--server", f"127.0.0.1:{m['puerto']}", "--profile", cuenta])
        print(f"abierto en la note: {inst} como {cuenta}")
        return 0
    print("la PC: " + pc_al_dia(m), flush=True)
    args = f'--launch "{inst}" --server {NOTE_ZT}:{m["puerto"]} --profile "{cuenta}"'
    cmd = f"""
if (Get-Process javaw -ErrorAction SilentlyContinue) {{ 'RES:ya hay un Minecraft abierto en la PC: no abro otro'; return }}
$prism = Join-Path $env:LOCALAPPDATA 'Programs\\PrismLauncher\\prismlauncher.exe'
$s = 'C:\\Games\\_scripts\\operar-abrir.ps1'
[IO.File]::WriteAllText($s, "Start-Process -FilePath '$prism' -ArgumentList '" + {_ps(args.replace("'", "''"))} + "' -WindowStyle Minimized")
$tn = 'operar-abrir'
$a = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument "-NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File `"$s`""
$p = New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType Interactive -RunLevel Limited
Register-ScheduledTask -TaskName $tn -Action $a -Principal $p -Force | Out-Null
Start-ScheduledTask -TaskName $tn
Start-Sleep 4
Unregister-ScheduledTask -TaskName $tn -Confirm:$false
'RES:abierto en la PC'
"""
    r = _ssh(cmd, 60)
    res = [l[4:] for l in r.stdout.splitlines() if l.startswith("RES:")]
    print((res[-1] if res else f"no contesto por SSH (salida {r.returncode})") + f": {inst} como {cuenta}")
    return 0 if res and res[-1].startswith("abierto") else 1


def _sha1(ruta):
    import hashlib
    try:
        return hashlib.sha1(open(ruta, "rb").read()).hexdigest().upper()
    except OSError:
        return None


def cli_estado(o):
    if not _escucha(PUERTO_CASA):
        print("la Casa esta APAGADA (se prende sola al abrir Minecraft en la note, o con 'operar.py publicar')")
        return 1
    _, r = _http("GET", "/api/mundos", tope=15)
    print(f"memoria libre en la note: {r.get('libre_gb')} GB")
    for m in r.get("mundos", []):
        print(f"  {m['id']:14} {m['estado']:9} :{m['puerto']}  {'PRENDIDO' if m.get('prendido') else 'apagado ':8}"
              f"  adentro: {', '.join(m.get('jugadores') or []) or '-':20} ultimo respaldo: {m.get('ultimo_respaldo') or 'ninguno'}")
    _, v = _http("GET", "/api/programa", tope=10)
    pub = (v.get("sha1") or "")[:10]
    nota = _sha1(NOTE_EXE)
    print(f"programa publicado {pub}; note {('al dia' if nota and nota.startswith(pub) else (nota or 'sin exe')[:10])}", end="; ")
    try:
        s = _ssh(f"if (Test-Path {_ps(PC_EXE)}) {{ 'RES:' + (Get-FileHash -Algorithm SHA1 {_ps(PC_EXE)}).Hash }} else {{ 'RES:sin exe' }}", 30)
        res = [l[4:] for l in s.stdout.splitlines() if l.startswith("RES:")]
        print(f"PC {('al dia' if res and res[-1].startswith(pub) else (res[-1][:10] if res else 'no contesta por SSH'))}")
    except subprocess.TimeoutExpired:
        print("PC no contesta por SSH")
    return 0


def _de_modrinth(slug, cargador, mc):
    """El jar mas nuevo de un proyecto de Modrinth para cargador y version, al cache con su SHA-1. Devuelve la ruta."""
    import hashlib, armar as A
    q = urllib.parse.urlencode({"loaders": json.dumps([cargador]), "game_versions": json.dumps([mc])})
    req = urllib.request.Request(f"https://api.modrinth.com/v2/project/{slug}/version?{q}", headers={"User-Agent": "casa-minecraft"})
    v = json.load(urllib.request.urlopen(req, timeout=60))[0]
    f = next((x for x in v["files"] if x.get("primary")), v["files"][0])
    ruta = os.path.join(A.CACHE, f["filename"])
    if not (os.path.exists(ruta) and hashlib.sha1(open(ruta, "rb").read()).hexdigest() == f["hashes"]["sha1"]):
        datos = urllib.request.urlopen(urllib.request.Request(f["url"], headers={"User-Agent": "casa-minecraft"}), timeout=300).read()
        if hashlib.sha1(datos).hexdigest() != f["hashes"]["sha1"]:
            raise SystemExit(f"{slug}: el jar bajado no tiene el SHA-1 de Modrinth")
        open(ruta, "wb").write(datos)
    return ruta


def cli_pregenerar(o):
    """El lag de los mundos grandes (docs/21 §3): el server genera terreno nuevo en su hilo y se traba 2-16 s. Con nadie
    adentro: respaldo, el server con Chunky (solo esta vez), 'chunky radius', esperar 'Task finished' y apagar. Corre
    horas: lanzarlo en segundo plano. El proximo prender de la Casa saca Chunky."""
    import armar as A, mundos as M
    m = M.uno(o.mundo)
    if M.escucha(m["puerto"]):
        if M.jugadores(m):
            print(f"hay gente adentro de {m['nombre']} ({', '.join(M.jugadores(m))}): pregenerar con nadie adentro")
            return 1
        code, r = _http("POST", f"/api/server/{m['id']}/apagar", {}, tope=200) if _escucha(PUERTO_CASA) else (0, M.apagar(m["id"]))
        if M.escucha(m["puerto"]):
            print(f"no pude apagar {m['nombre']}: {r}")
            return 1
    chunky = _de_modrinth("chunky", A.CARGADOR, A.MC)
    M.respaldar(m)
    r = M.prender(m["id"], extras=[chunky])
    if not r["ok"]:
        print(f"no prendio: {r['motivo']}")
        return 1
    log = os.path.join(M.carpeta(m), "logs", "latest.log")
    desde = os.path.getsize(log)
    for c in ("chunky world minecraft:overworld", "chunky spawn", "chunky shape square", f"chunky radius {o.radio}", "chunky start"):
        M.consola(m["id"], c)
        time.sleep(1)
    print(f"pregenerando {m['nombre']}, radio {o.radio} bloques alrededor del spawn (escribe el avance en {log})", flush=True)
    t0, ultimo = time.time(), 0
    while time.time() - t0 < o.horas * 3600:
        time.sleep(30)
        with open(log, encoding="utf-8", errors="replace") as f:
            f.seek(desde)
            nuevo = f.read()
        if re.search(r"Task finished for minecraft:overworld", nuevo):
            print(f"terminado en {(time.time() - t0) / 60:.0f} min", flush=True)
            break
        avance = re.findall(r"Task running for minecraft:overworld\. Processed: (\d+) chunks \(([\d.]+)%\)", nuevo)
        if avance and time.time() - ultimo > 600:
            print(f"{avance[-1][1]} % ({avance[-1][0]} chunks, {(time.time() - t0) / 60:.0f} min)", flush=True)
            ultimo = time.time()
    else:
        print(f"no termino en {o.horas} h: queda donde llego (Chunky sigue donde quedo la proxima vez)")
    r = M.apagar(m["id"])
    print(f"{m['nombre']}: {'apagado' if r['ok'] else r['motivo']}")
    return 0 if r["ok"] else 1


def cli_semilla(o):
    import automodpack
    automodpack.semilla()
    return 0


def cli_amp(o):
    """Prende o apaga AutoModpack en un mundo (mundos.json). Toma efecto al proximo prender de su server."""
    import mundos as M
    m = M.uno(o.mundo)
    m["amp"] = not o.apagar
    M.actualizar(m)
    print(f"{m['nombre']}: AutoModpack {'prendido' if m['amp'] else 'apagado'} (vale desde el proximo prender del server)")
    return 0


if __name__ == "__main__":
    a = argparse.ArgumentParser(description="la operacion que se repite: publicar, abrir, estado, pregenerar, semilla, amp")
    s = a.add_subparsers(dest="que", required=True)
    p = s.add_parser("publicar")
    p.add_argument("mundo")
    p.add_argument("--sumar", default="", help="cartas a sumar, separadas por coma")
    p.add_argument("--sacar", default="", help="cartas a sacar, separadas por coma")
    p.add_argument("--sin-pc", action="store_true", help="no poner al dia la PC por SSH")
    b = s.add_parser("abrir")
    b.add_argument("mundo")
    g = b.add_mutually_exclusive_group(required=True)
    g.add_argument("--pc", action="store_true")
    g.add_argument("--note", action="store_true")
    b.add_argument("--cuenta")
    s.add_parser("estado")
    g = s.add_parser("pregenerar", help="el terreno generado de antemano, con nadie adentro (horas: en segundo plano)")
    g.add_argument("mundo")
    g.add_argument("--radio", type=int, default=2000, help="bloques alrededor del spawn (2000 = 4 km de lado)")
    g.add_argument("--horas", type=float, default=8)
    s.add_parser("semilla", help="publicado/Casa.mrpack: la instancia que se pone al dia sola (camino b)")
    p = s.add_parser("amp", help="AutoModpack en un mundo (vale desde el proximo prender)")
    p.add_argument("mundo")
    p.add_argument("--apagar", action="store_true")
    o = a.parse_args()
    sys.exit({"publicar": cli_publicar, "abrir": cli_abrir, "estado": cli_estado, "pregenerar": cli_pregenerar,
              "semilla": cli_semilla, "amp": cli_amp}[o.que](o))
