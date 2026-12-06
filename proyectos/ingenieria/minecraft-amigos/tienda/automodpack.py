"""AutoModpack: el server de cada mundo le pasa sus mods al cliente cuando se conecta (camino b, docs/22-camino-b.md).

El cliente es UNA instancia de Prism con un solo mod (AutoModpack): al conectarse a un mundo baja lo que ese mundo
pide, y la vez siguiente se pone al dia sola. Sirve igual en la note, en la PC y en la compu de un amigo de otra casa.

  python automodpack.py semilla     arma publicado/Casa.mrpack (NeoForge 1.21.1 + AutoModpack + la lista de mundos);
                                    la Casa lo sirve en http://<note>:8765/pack/Casa.mrpack
  python automodpack.py jar         baja el jar de AutoModpack al cache (una vez)

Del lado del server (mundos con "amp": true en mundos.json, lo llama armar.sincronizar_server): el jar en mods/ y, en
automodpack/host-modpack/main/, lo que va al cliente (mods de lado client y both, shaders, packs de texturas), como
enlaces duros al cache. QUE va al cliente lo decide el catalogo de la Casa, no AutoModpack: from-server vacio.
"""
import hashlib, json, os, re, shutil, struct, sys, urllib.request, zipfile

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)

import red   # noqa: F401  IPv4 primero (la red de casa no saca IPv6)
from perfil import P

RAIZ = os.environ.get("TIENDA_RAIZ", P["raiz"])
CACHE = os.path.join(RAIZ, "cache")
PUBLICADO = os.path.join(RAIZ, "publicado")
VERSION = "5.0.0-rc.7"   # un solo jar para 1.21.1 NeoForge y 1.21.4 Fabric (Modrinth, 2026-10-24; la 4.0.7 es por version)
UA = {"User-Agent": "claude-acceso/minecraft-amigos (casa)"}
CARPETA = {"mod": "mods", "shader": "shaderpacks", "resourcepack": "resourcepacks"}
NOTE_ZT = "10.147.20.2"  # la Casa por ZeroTier: la misma direccion sirve en la note, en la PC y afuera
OPCIONES = "onboardAccessibility:false\nskipMultiplayerWarning:true\njoinedFirstServer:true\n"   # como Lanzador.cs

TOML = """# Lo escribe tienda/automodpack.py (docs/22-camino-b.md). Que va al cliente lo decide el catalogo de la Casa:
# host-modpack/main/ trae los mods de lado client y both, los shaders y los packs de texturas; from-server va vacio.
# require-modpack en false mientras conviven las instancias viejas (sin AutoModpack) con la nueva.
require-modpack = false
nag-un-modded-clients = false

[modpack]
name = "{nombre}"

[groups.main]
selection = "REQUIRED"
from-server = []
"""


def _sha1(ruta):
    h = hashlib.sha1()
    with open(ruta, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def _enlazar(origen, destino):
    """Enlace duro (no ocupa disco: el cache y los servers estan en C:); si no se puede, copia."""
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    if os.path.exists(destino):
        os.remove(destino)
    try:
        os.link(origen, destino)
    except OSError:
        shutil.copy2(origen, destino)


def info():
    """El archivo de AutoModpack VERSION en Modrinth (nombre, url, sha1, sha512, bytes), guardado al lado del jar."""
    meta = os.path.join(CACHE, f"automodpack-{VERSION}.json")
    if os.path.exists(meta):
        return json.load(open(meta, encoding="utf-8"))
    req = urllib.request.Request("https://api.modrinth.com/v2/project/automodpack/version", headers=UA)
    v = next(x for x in json.load(urllib.request.urlopen(req, timeout=60)) if x["version_number"] == VERSION)
    f = next((x for x in v["files"] if x.get("primary")), v["files"][0])
    i = {"archivo": f["filename"], "url": f["url"], "sha1": f["hashes"]["sha1"], "sha512": f["hashes"]["sha512"],
         "bytes": f["size"]}
    os.makedirs(CACHE, exist_ok=True)
    json.dump(i, open(meta, "w", encoding="utf-8"), indent=1)
    return i


def jar(log=print):
    """El jar en el cache, con el SHA-1 que publica Modrinth."""
    i = info()
    ruta = os.path.join(CACHE, i["archivo"])
    if not (os.path.exists(ruta) and _sha1(ruta) == i["sha1"]):
        datos = urllib.request.urlopen(urllib.request.Request(i["url"], headers=UA), timeout=300).read()
        if hashlib.sha1(datos).hexdigest() != i["sha1"]:
            raise RuntimeError("el jar de AutoModpack bajado no tiene el SHA-1 que publica Modrinth")
        open(ruta + ".tmp", "wb").write(datos)
        os.replace(ruta + ".tmp", ruta)
        log(f"AutoModpack {VERSION} bajado al cache")
    return ruta


def _toml(dir_, nombre):
    """server.toml: se escribe si falta; si AutoModpack ya lo escribio, se le corrigen solo las tres claves nuestras."""
    ruta = os.path.join(dir_, "automodpack", "server.toml")
    if not os.path.exists(ruta):
        os.makedirs(os.path.dirname(ruta), exist_ok=True)
        open(ruta, "w", encoding="utf-8").write(TOML.format(nombre=nombre.replace('"', "")))
        return
    t = open(ruta, encoding="utf-8").read()
    n = re.sub(r"(?m)^(\s*require-modpack\s*=\s*)true\b", r"\1false", t)
    n = re.sub(r"(?m)^(\s*nag-un-modded-clients\s*=\s*)true\b", r"\1false", n)
    n = re.sub(r"(?m)^(\s*from-server\s*=\s*)\[[^\]]*\]", r"\1[]", n)
    if n != t:
        open(ruta, "w", encoding="utf-8").write(n)


def preparar(dir_, mods, nombre, log=print):
    """El server de dir_ sirviendo su pack: el jar en mods/ y host-modpack/main/ igual (por SHA-1) a lo que va al
    cliente. Lo llama armar.sincronizar_server DESPUES de preparar_server, que deja mods/ igual a lo publicado."""
    a = jar(log)
    _enlazar(a, os.path.join(dir_, "mods", os.path.basename(a)))
    base = os.path.join(dir_, "automodpack", "host-modpack", "main")
    quiero = {os.path.join(CARPETA.get(e.get("tipo", "mod"), "mods"), e["archivo"]): e
              for e in mods if e.get("lado") != "server"}
    for sub in set(CARPETA.values()):
        d = os.path.join(base, sub)
        for f in (os.listdir(d) if os.path.isdir(d) else []):
            if os.path.join(sub, f) not in quiero:
                os.remove(os.path.join(d, f))
    for rel, e in quiero.items():
        dst = os.path.join(base, rel)
        if not (os.path.exists(dst) and _sha1(dst) == e["sha1"]):
            _enlazar(os.path.join(CACHE, e["archivo"]), dst)
    _toml(dir_, nombre)
    log(f"AutoModpack: {len(quiero)} archivos para el cliente en {base}")


def _nbt(s):
    b = s.encode("utf-8")
    return struct.pack(">H", len(b)) + b


def _servers_dat(servers):
    """servers.dat (NBT sin comprimir): la lista de Multijugador ya armada con cada mundo."""
    out = b"\x0a" + _nbt("") + b"\x09" + _nbt("servers") + b"\x0a" + struct.pack(">i", len(servers))
    for nombre, ip in servers:
        out += b"\x08" + _nbt("name") + _nbt(nombre) + b"\x08" + _nbt("ip") + _nbt(ip) + b"\x00"
    return out + b"\x00"


def semilla(log=print):
    """publicado/Casa.mrpack: Minecraft 1.21.1 + NeoForge + AutoModpack, la lista de mundos y sin la pantalla de la
    primera vez. Se importa en Prism (o en cualquier launcher que lea .mrpack) y nada mas."""
    import mundos as M
    i = info()
    jar(log)
    idx = {"formatVersion": 1, "game": "minecraft", "versionId": f"casa-{VERSION}", "name": "Casa",
           "summary": "Minecraft de la Casa: cada mundo trae sus mods solo al conectarse",
           "files": [{"path": f"mods/{i['archivo']}", "hashes": {"sha1": i["sha1"], "sha512": i["sha512"]},
                      "env": {"client": "required", "server": "unsupported"}, "downloads": [i["url"]],
                      "fileSize": i["bytes"]}],
           "dependencies": {"minecraft": P["mc"], "neoforge": P["cargador_version"]}}
    servers = [(m["nombre"], f"{NOTE_ZT}:{m['puerto']}") for m in M.leer() if m.get("amp")]
    os.makedirs(PUBLICADO, exist_ok=True)
    ruta = os.path.join(PUBLICADO, "Casa.mrpack")
    with zipfile.ZipFile(ruta + ".tmp", "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("modrinth.index.json", json.dumps(idx, indent=1))
        z.writestr("overrides/servers.dat", _servers_dat(servers))
        z.writestr("overrides/options.txt", OPCIONES)
    os.replace(ruta + ".tmp", ruta)
    log(f"semilla: {ruta} ({', '.join(n for n, _ in servers) or 'sin mundos con AutoModpack todavia'})")
    return ruta


if __name__ == "__main__":
    que = sys.argv[1] if len(sys.argv) > 1 else ""
    if que == "semilla":
        semilla()
    elif que == "jar":
        print(jar())
    else:
        print(__doc__)
        sys.exit(1)
