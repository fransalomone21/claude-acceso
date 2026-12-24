"""La llave propia de Google para el Drive de los mundos (docs/25 §5; L1-58, L1-62). Nunca imprime la llave ni el secreto: el archivo
que baja de Google Cloud y la configuracion quedan en ~/.config/rclone, afuera del repo.

  python llave.py guardar <client_secret_*.json>   lo muda de Descargas a su lugar y arma la configuracion de rclone de esta maquina
  python llave.py entrar                           pide el permiso de Google (imprime la direccion local; el Permitir es de Fran)
  python llave.py carpeta                          crea la carpeta nueva ADENTRO de Minecraft/Mundos compartidos y dice de quien es
  python llave.py medir                            de quien es cada cosa de la carpeta nueva: ROJO si entra alguien mas que el duenio
  python llave.py prender                          con la Casa apagada: trae los mundos de la carpeta vieja y anota la nueva
"""
import base64, json, os, re, shutil, subprocess, sys, threading

DIR = os.path.join(os.path.expanduser("~"), ".config", "rclone")
LLAVE = os.path.join(DIR, "minecraft-casa-llave.json")
CONF = os.path.join(DIR, "minecraft-casa.conf")          # el mismo nombre que en la PC (paquete/conectar-drive-pc.ps1)
CONF_FRAN = os.path.join(DIR, "rclone.conf")             # la de siempre: ve todo el Drive; aca solo mide
NOMBRE = "Mundos (llave propia)"                         # con mayuscula y espacio: nube.mundos() no la toma por un mundo


def rclone(conf, *a):
    r = subprocess.run([shutil.which("rclone"), "--config", conf, *a], capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        raise SystemExit("rclone: " + (r.stderr.strip().splitlines() or ["?"])[-1][-300:])
    return r.stdout


def _cliente():
    c = json.load(open(LLAVE, encoding="utf-8"))["installed"]
    return c["client_id"], c["client_secret"]


def _escribir_conf(token=None):
    i, s = _cliente()
    with open(CONF, "w", encoding="utf-8", newline="\n") as f:
        f.write(f"[minecraft]\ntype = drive\nscope = drive.file\nclient_id = {i}\nclient_secret = {s}\n" + (f"token = {token}\n" if token else ""))


def guardar(origen):
    c = json.load(open(origen, encoding="utf-8")).get("installed") or {}
    if not (c.get("client_id", "").endswith(".apps.googleusercontent.com") and c.get("client_secret")):
        raise SystemExit("ese archivo no es una llave de escritorio de Google")
    os.makedirs(DIR, exist_ok=True)
    shutil.move(origen, LLAVE)
    _escribir_conf()
    print("llave guardada fuera del repo; falta entrar")


def entrar():
    """rclone atiende en 127.0.0.1:53682 y espera el Permitir de Fran. El permiso que devuelve va directo al archivo."""
    i, s = _cliente()
    blob = base64.urlsafe_b64encode(json.dumps({"client_id": i, "client_secret": s, "scope": "drive.file"}).encode()).decode().rstrip("=")
    p = subprocess.Popen([shutil.which("rclone"), "--config", CONF, "authorize", "drive", blob, "--auth-no-open-browser"],
                         stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8")
    sale = {}
    t = threading.Thread(target=lambda: sale.update(o=p.stdout.read()))
    t.start()
    for l in p.stderr:
        if "http://127.0.0.1" in l:
            print("ABRIR:", l[l.index("http"):].strip(), flush=True)
    p.wait()
    t.join()
    m = re.search(r"--->\s*(\S.*?)\s*<---", sale["o"], re.S)
    if p.returncode or not m:
        raise SystemExit(f"no entro (rclone salio {p.returncode})")
    r = m.group(1)
    token = r if r.startswith("{") else json.loads(base64.urlsafe_b64decode(r + "=" * (-len(r) % 4)))["token"]
    if "refresh_token" not in json.loads(token):
        raise SystemExit("Google no dio un permiso que dure (sin refresh_token)")
    _escribir_conf(token)
    print("ADENTRO: el permiso quedo guardado", flush=True)


def _padre():
    ds = [d["ID"] for d in json.loads(rclone(CONF_FRAN, "lsjson", "--dirs-only", "drive-personal:Minecraft")) if d["Name"] == "Mundos compartidos"]
    if len(ds) != 1:
        raise SystemExit(f"hay {len(ds)} carpetas 'Mundos compartidos': tiene que haber una")
    return ds[0]


def _nueva(padre):
    ds = [d["ID"] for d in json.loads(rclone(CONF_FRAN, "lsjson", "--dirs-only", f"drive-personal,root_folder_id={padre}:")) if d["Name"] == NOMBRE]
    if len(ds) > 1:
        raise SystemExit(f"hay {len(ds)} carpetas '{NOMBRE}': tiene que haber una")
    return ds[0] if ds else None


def medir():
    """La carpeta y todo lo de adentro, mirado con la cuenta entera: un permiso que no sea del duenio es ROJO."""
    padre = _padre()
    n = _nueva(padre)
    if not n:
        raise SystemExit("no hay carpeta nueva")
    ajenos = objetos = 0
    base = json.loads(rclone(CONF_FRAN, "lsjson", "--metadata", "--drive-metadata-permissions", "read", "--dirs-only", f"drive-personal,root_folder_id={padre}:"))
    adentro = json.loads(rclone(CONF_FRAN, "lsjson", "-R", "--metadata", "--drive-metadata-permissions", "read", f"drive-personal,root_folder_id={n}:"))
    for f in [d for d in base if d["ID"] == n] + adentro:
        ps = json.loads(f.get("Metadata", {}).get("permissions") or "null")
        if not ps:
            raise SystemExit(f"Drive no dijo los permisos de {f['Name']}: no se sabe, no se sube")
        objetos += 1
        ajenos += any(p.get("role") != "owner" for p in ps)
    print(f"{'ROJO' if ajenos else 'VERDE'}: {objetos} objetos, {ajenos} con acceso de alguien mas que el duenio. Carpeta {n}")
    return not ajenos


def carpeta():
    padre = _padre()
    if not _nueva(padre):
        rclone(CONF, "mkdir", f"minecraft,root_folder_id={padre}:{NOMBRE}")
    if not medir():
        raise SystemExit(1)


def prender():
    """Anota la carpeta nueva en casa.json. Con un mundo guardado en la de antes, primero se lo trae con la configuracion de antes:
    si no, su ultimo testigo quedaria en una carpeta que nadie vuelve a mirar. La Casa tiene que estar apagada."""
    import mundos as M
    import relevo as R
    if not medir():
        raise SystemExit(1)
    c = R.casa()
    nueva = {"remoto": f"minecraft:Minecraft/Mundos compartidos/{NOMBRE}", "carpeta_id": _nueva(_padre()), "config": CONF, "rclone": shutil.which("rclone")}
    if c.get("nube") == nueva:
        print("ya estaba")
        return
    for m in M.leer() if c.get("nube") else []:
        if R.activo(m):
            with R.candado(m["id"], 60):
                R.traer(m["id"])
            if not R.tiene(m["id"]):
                raise SystemExit(f"{m['id']} no quedo aca: no cambio nada")
            print(f"{m['id']}: aca, pase {R.leer(m['id'])['pase']}")
    shutil.copy2(R.CASA_JSON, R.CASA_JSON + ".antes-llave-propia")
    with open(R.CASA_JSON + ".tmp", "w", encoding="utf-8") as f:
        json.dump(dict(c, nube=nueva), f, indent=1, ensure_ascii=False)
    os.replace(R.CASA_JSON + ".tmp", R.CASA_JSON)
    print("Drive con la llave propia; al prender la Casa sube todo sola")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["guardar"] and len(a) == 2:
        guardar(a[1])
    elif a in (["entrar"], ["carpeta"], ["prender"]):
        globals()[a[0]]()
    elif a == ["medir"]:
        sys.exit(0 if medir() else 1)
    else:
        print(__doc__)
