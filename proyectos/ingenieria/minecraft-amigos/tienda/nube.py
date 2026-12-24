"""Drive como tercero (docs/25 §5; L1-58): el lugar siempre prendido donde quedan el testigo y la ultima copia de un mundo
cuando nadie lo usa. Aca solo se habla con el remoto (rclone); quien decide es relevo.py.

  <remoto>/<mundo>/objetos/<sha1>                  cada archivo una sola vez, con su huella de nombre: no se pisa nada
  <remoto>/<mundo>/manifiestos/<pase>-<huella>.json   que archivos son ese mundo en ese pase
  <remoto>/<mundo>/conservados/                    manifiestos que la limpieza no toca (un mundo que se partio)
  <remoto>/<mundo>/testigo/<pase>.<para>.<turno>.<huella>.<marca>   todo en el nombre: un listado alcanza

El testigo vale el del pase mas alto; si dos maquinas reclaman el mismo pase, gana el que Drive creo primero.

Se prende con "nube" en casa.json (python nube.py prender): {"remoto": "drive-personal:Minecraft/Mundos compartidos",
"carpeta_id": "<id>", "config": "<rclone.conf>", "rclone": "<rclone.exe>"}. Sin eso, nada cambia. La carpeta se nombra por su id y
las de adentro las crea solo quien tiene el testigo: Drive deja crear dos carpetas con el mismo nombre, y con dos maquinas a la vez
cada una reclamaba en la suya y ganaban las dos (medido el 2026-12-24). drive-apuntes es la carpeta PUBLICA: se rechaza.
"""
import json, os, re, shutil, subprocess, sys, time, uuid

import mundos as M

RESERVA_GB = 1.5   # lo que se le deja libre al Drive: si se llena, a Fran le dejan de llegar los mails
SHA = re.compile(r"[0-9a-f]{40}")
_OCULTO = getattr(subprocess, "CREATE_NO_WINDOW", 0)


class SinNube(M.Error):
    """Drive no contesta: no se sabe que dice. Nunca se lee como 'no hay nada'."""


def cfg():
    import relevo as R
    n = (R.casa() or {}).get("nube")
    if n and "apuntes" in n["remoto"].split(":")[0]:
        raise M.Error("ese remoto es la carpeta pública de apuntes: ahí no va un mundo")
    if n and _es_drive(n) and not n.get("carpeta_id"):
        raise M.Error("falta el id de la carpeta de Drive en casa.json: python nube.py prender")
    return n


def _es_drive(c):
    return ":" in c["remoto"][2:]   # C:/algo es una carpeta de esta maquina (las pruebas)


def _base():
    c = cfg()
    return f"{c['remoto'].split(':')[0]},root_folder_id={c['carpeta_id']}:" if _es_drive(c) else c["remoto"].rstrip("/") + "/"


def _ruta(mid, *partes):
    return _base() + "/".join((mid,) + partes)


def _rclone(args, tope=90, entrada=None):
    """Corre rclone y devuelve su salida. Que la carpeta no exista (codigo 3) es una respuesta: ''. Lo demas levanta."""
    c = cfg()
    cmd = [c.get("rclone") or "rclone"] + (["--config", c["config"]] if c.get("config") else [])
    cmd += ["--retries", "1", "--low-level-retries", "10", "--contimeout", "8s", "--timeout", "30s"] + args
    try:
        r = subprocess.run(cmd, input=entrada, capture_output=True, timeout=tope, creationflags=_OCULTO)
    except (subprocess.TimeoutExpired, OSError) as e:
        raise SinNube(f"Drive no contesta ({type(e).__name__})")
    if r.returncode == 3:
        return ""
    if r.returncode:
        error = [l for l in r.stderr.decode("utf-8", "replace").splitlines() if "NOTICE" not in l]
        raise SinNube("Drive no contesta: " + (error[-1][-200:] if error else f"rclone salió {r.returncode}"))
    return r.stdout.decode("utf-8", "replace")


# ============================== el testigo ==============================

def _nombre(pase, para, turno, huella):
    return f"{pase:08d}.{para}.{turno}.{huella}.{uuid.uuid4().hex[:12]}"


def testigos(mid):
    """Todos los que hay, del que vale al mas viejo: pase mas alto y, en el mismo pase, el creado primero segun Drive."""
    out = []
    for f in json.loads(_rclone(["lsjson", "--files-only", "--metadata", _ruta(mid, "testigo")]) or "[]"):
        p = f["Name"].split(".")
        if len(p) != 5 or not p[0].isdigit() or not p[2].isdigit():
            continue
        creado = (f.get("Metadata") or {}).get("btime") or f["ModTime"]
        out.append({"pase": int(p[0]), "para": p[1], "turno": int(p[2]), "huella": p[3], "nombre": f["Name"], "creado": creado})
    return sorted(out, key=lambda t: (-t["pase"], _instante(t["creado"]), t["nombre"]))


def _instante(t):
    """Un instante comparable: rclone escribe fracciones de largo variable y a veces con el huso de la maquina."""
    import datetime
    m = re.fullmatch(r"(.{19})(?:\.(\d+))?(Z|[+-]\d\d:\d\d)", t)
    base = datetime.datetime.fromisoformat(m.group(1) + (m.group(3) if m.group(3) != "Z" else "+00:00"))
    return (base.timestamp(), (m.group(2) or "").ljust(9, "0"))


def testigo(mid):
    ts = testigos(mid)
    return ts[0] if ts else None


def carpetas(mid):
    return [l.strip().rstrip("/") for l in _rclone(["lsf", "--dirs-only", _ruta(mid)]).splitlines()]


def preparar(mid):
    """Las carpetas de un mundo. Solo desde relevo.dejar, con el testigo en la mano: nunca dos a la vez."""
    hay = carpetas(mid)
    for c in ("objetos", "manifiestos", "testigo"):
        if c not in hay:
            _rclone(["mkdir", _ruta(mid, c)])
    hay = carpetas(mid)
    if len(hay) != len(set(hay)) or mundos().count(mid) != 1:
        raise M.Error(f"en Drive hay carpetas repetidas de {mid}: hay que mirarlo a mano antes de guardar nada")


def anotar(mid, pase, para, turno, huella):
    n = _nombre(pase, para, turno, huella)
    _rclone(["rcat", _ruta(mid, "testigo", n)], entrada=time.strftime("%Y-%m-%d %H:%M:%S").encode())
    return n


def reclamar(mid, visto, para):
    """El pase siguiente al que se vio, para 'para'. Devuelve el testigo si gano, None si otro lo reclamo antes. Si Drive
    se corta en el medio levanta SinNube: no se sabe, y el reclamo (si llego) se completa la proxima vez."""
    mio = anotar(mid, visto["pase"] + 1, para, visto["turno"], visto["huella"])
    limite = time.time() + 40
    while True:
        # la espera deja ver un reclamo creado antes que el mio y que todavia no aparecia (medido: docs/25 §5)
        time.sleep(cfg().get("asentar", 4))
        ts = testigos(mid)
        if any(t["nombre"] == mio for t in ts):
            return ts[0] if ts[0]["nombre"] == mio else None
        if time.time() > limite:
            raise SinNube("Drive guardó el pedido y no lo muestra")


# ============================== el mundo ==============================

def objetos(mid):
    """{sha1: bytes} de lo que esta en Drive y es lo que dice su nombre (contra el SHA-1 que calcula Drive)."""
    out = {}
    for f in json.loads(_rclone(["lsjson", "--files-only", "--hash", "--hash-type", "sha1", "--no-modtime", _ruta(mid, "objetos")], 180) or "[]"):
        if (f.get("Hashes") or {}).get("sha1") == f["Name"]:
            out[f["Name"]] = f["Size"]
    return out


def libre_gb():
    r = json.loads(_rclone(["about", "--json", _base()]) if _es_drive(cfg()) else "{}")
    return r["free"] / 2**30 if "free" in r else None   # un remoto que es una carpeta (las pruebas) no tiene cupo


def _transferir(origen, destino, nombres, dir_lista, avance, cancelar):
    """rclone copy de esos nombres, contando el avance. True si termino; False si se cancelo."""
    c = cfg()
    lista = os.path.join(dir_lista, "lista.txt")
    with open(lista, "w", encoding="utf-8") as f:
        f.write("\n".join(nombres))
    cmd = [c.get("rclone") or "rclone"] + (["--config", c["config"]] if c.get("config") else [])
    cmd += ["copy", origen, destino, "--files-from-raw", lista, "--ignore-times", "--no-update-modtime", "--transfers", "8", "--checkers", "8",
            "--drive-chunk-size", "32M", "--retries", "3", "--low-level-retries", "20", "--contimeout", "10s", "--timeout", "60s",
            "--use-json-log", "--stats", "2s", "--stats-log-level", "NOTICE"]
    p = subprocess.Popen(cmd, stderr=subprocess.PIPE, stdout=subprocess.DEVNULL, creationflags=_OCULTO)
    ultimo = ""
    try:
        for l in p.stderr:   # una linea cada 2 s: alcanza para enterarse de que hay que parar
            if cancelar():
                p.kill()
                return False
            try:
                d = json.loads(l)
            except ValueError:
                continue
            if "stats" in d:
                avance(d["stats"].get("bytes", 0))
            elif d.get("level") == "error":
                ultimo = d.get("msg", "")
    finally:
        p.wait()
    if p.returncode:
        raise SinNube(f"se cortó la copia con Drive: {ultimo[-200:]}")
    return True


def subir(mid, faltan, saliente, avance=lambda b: None, cancelar=lambda: False):
    """faltan: {sha1: ruta en el disco}. Suben enlaces duros con el SHA-1 de nombre. False si se cancelo."""
    shutil.rmtree(saliente, ignore_errors=True)
    os.makedirs(os.path.join(saliente, "o"))
    try:
        for sha, f in faltan.items():
            d = os.path.join(saliente, "o", sha)
            try:
                os.link(f, d)
            except OSError:
                shutil.copy2(f, d)
        return _transferir(os.path.join(saliente, "o"), _ruta(mid, "objetos"), list(faltan), saliente, avance, cancelar)
    finally:
        shutil.rmtree(saliente, ignore_errors=True)


def bajar(mid, shas, entrante, avance=lambda b: None):
    os.makedirs(entrante, exist_ok=True)
    _transferir(_ruta(mid, "objetos"), entrante, list(shas), entrante, avance, lambda: False)
    os.remove(os.path.join(entrante, "lista.txt"))


def guardar_manifiesto(mid, pase, man):
    _rclone(["rcat", _ruta(mid, "manifiestos", f"{pase:08d}-{man['huella']}.json")], 120, json.dumps(man, ensure_ascii=False).encode("utf-8"))


def _manifiestos(mid, carpeta="manifiestos"):
    ns = [l.strip() for l in _rclone(["lsf", "--files-only", _ruta(mid, carpeta)]).splitlines()]
    return sorted(n for n in ns if re.fullmatch(r"\d{8}-[0-9a-f]{40}\.json", n))


def manifiesto(mid, huella):
    for carpeta in ("manifiestos", "conservados"):
        n = next((n for n in reversed(_manifiestos(mid, carpeta)) if n[9:49] == huella), None)
        if n:
            return json.loads(_rclone(["cat", _ruta(mid, carpeta, n)], 120))
    raise M.Error("Drive no tiene la lista de archivos de esa versión del mundo")


def conservar(mid, huella):
    """Esa version no la borra la limpieza."""
    for n in _manifiestos(mid):
        if n[9:49] == huella:
            _rclone(["copyto", _ruta(mid, "manifiestos", n), _ruta(mid, "conservados", n)])


def limpiar(mid, hay, nuevo):
    """Quedan la version nueva, la anterior y las conservadas. SOLO lo corre quien tiene el testigo, antes de soltarlo:
    asi nadie esta subiendo ni bajando a la vez. Borra de verdad (la papelera de Drive tambien ocupa cupo), y unicamente
    lo que subio esta herramienta: nombres de 40 hexadecimales adentro de objetos/.
    La anterior es la que marca el testigo de Drive, no la ultima lista: una subida cortada deja una lista mas nueva, y se borraba
    la que valia antes de anotar la otra (2026-12-24; probar_relevo.limpieza)."""
    ns, ts = _manifiestos(mid), testigos(mid)
    otros = [n for n in ns if n[9:49] != nuevo["huella"]]
    guardo = [n for n in otros if ts and n[9:49] == ts[0]["huella"]] or otros[-1:]
    quedan = {a["sha1"] for a in nuevo["archivos"]}
    for carpeta, n in [("manifiestos", n) for n in guardo] + [("conservados", n) for n in _manifiestos(mid, "conservados")]:
        quedan |= {a["sha1"] for a in json.loads(_rclone(["cat", _ruta(mid, carpeta, n)], 120))["archivos"]}
    sobran = [s for s in hay if SHA.fullmatch(s) and s not in quedan]
    if sobran:
        _borrar(_ruta(mid, "objetos"), sobran)
    if len(otros) > len(guardo):
        _borrar(_ruta(mid, "manifiestos"), [n for n in otros if n not in guardo])
    viejos = [t["nombre"] for t in ts if t["pase"] < ts[0]["pase"] - 6]
    if viejos:
        _borrar(_ruta(mid, "testigo"), viejos)
    return len(sobran)


def _borrar(carpeta, nombres):
    _rclone(["delete", carpeta, "--files-from-raw", "-", "--drive-use-trash=false"], 600, "\n".join(nombres).encode())


def mundos():
    """Los mundos que hay en Drive (la Casa de la PC conoce asi los que nunca tuvo)."""
    return [l.strip().rstrip("/") for l in _rclone(["lsf", "--dirs-only", _base()]).splitlines() if re.fullmatch(r"[a-z0-9-]+/", l.strip())]


def _prender():
    """Una vez, en la note: crea la carpeta en el Drive privado si falta y la anota en casa.json con su id."""
    import relevo as R
    c = R.casa()
    n = {"remoto": "drive-personal:Minecraft/Mundos compartidos", "config": os.path.join(os.path.expanduser("~"), ".config", "rclone", "rclone.conf"),
         "rclone": shutil.which("rclone")}
    correr = lambda *a: subprocess.run([n["rclone"], "--config", n["config"], *a], capture_output=True, text=True, encoding="utf-8", check=True).stdout
    padre, nombre = n["remoto"].rsplit("/", 1)
    hay = [d["ID"] for d in json.loads(correr("lsjson", "--dirs-only", padre)) if d["Name"] == nombre]
    if not hay:
        correr("mkdir", n["remoto"])
        hay = [d["ID"] for d in json.loads(correr("lsjson", "--dirs-only", padre)) if d["Name"] == nombre]
    if len(hay) != 1:
        raise M.Error(f"hay {len(hay)} carpetas '{nombre}' en Drive: tiene que haber una")
    c["nube"] = dict(n, carpeta_id=hay[0])
    tmp = R.CASA_JSON + ".tmp"
    json.dump(c, open(tmp, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    os.replace(tmp, R.CASA_JSON)
    print(f"Drive prendido: {n['remoto']} ({hay[0]}). La Casa lo toma sola.")


if __name__ == "__main__":
    if sys.argv[1:] == ["prender"]:
        _prender()
    else:
        print(__doc__)
