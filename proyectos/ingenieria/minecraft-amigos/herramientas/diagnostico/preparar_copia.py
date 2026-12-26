"""Copia de prueba de un mundo vivo (NeoForge 1.21.1), para romper ahi y no en el mundo real: puerto propio, start.bat y
los mods de prueba que se pidan (bajados de Modrinth y verificados por SHA-1).
Uso: python preparar_copia.py <mundo> [slug==version ...] [--rehacer] [--nombre <mundo>-otra-copia]
Sale: C:/Users/frans/MinecraftServer/diagnostico/<mundo>-copia (puerto del mundo + 12)"""
import hashlib, json, os, re, shutil, sys, urllib.request
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(AQUI)), "tienda"))
import mundos as M
try: import red  # IPv4 primero: la red de casa no saca IPv6
except ImportError: pass

DIAG = r"C:\Users\frans\MinecraftServer\diagnostico"
CACHE = os.path.join(DIAG, "mods-prueba")
UA = {"User-Agent": "mc-server-check/1.0"}


def traer(slug, ver):
    os.makedirs(CACHE, exist_ok=True)
    u = f"https://api.modrinth.com/v2/project/{slug}/version?loaders=%5B%22neoforge%22%5D&game_versions=%5B%221.21.1%22%5D"
    vs = json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60))
    v = next(x for x in vs if x["version_number"] == ver)
    f = next((x for x in v["files"] if x["primary"]), v["files"][0])
    destino = os.path.join(CACHE, f["filename"])
    if not os.path.exists(destino):
        b = urllib.request.urlopen(urllib.request.Request(f["url"], headers=UA), timeout=120).read()
        if hashlib.sha1(b).hexdigest() != f["hashes"]["sha1"]: sys.exit(f"SHA-1 distinto: {f['filename']}")
        open(destino, "wb").write(b)
    print("mod de prueba:", f["filename"], f["hashes"]["sha1"][:10], v["version_type"])
    return destino


if __name__ == "__main__":
    nombre = sys.argv.pop(sys.argv.index("--nombre") + 1) if "--nombre" in sys.argv else None
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    m = M.uno(args[0]); origen = M.carpeta(m); copia = os.path.join(DIAG, nombre or f"{m['id']}-copia")
    if M.escucha(m["puerto"]): sys.exit("el server real esta prendido: no se copia un mundo que se esta escribiendo")
    if os.path.exists(copia):
        if "--rehacer" not in sys.argv: sys.exit(f"ya existe {copia} (usar --rehacer)")
        shutil.rmtree(copia)
    shutil.copytree(origen, copia, ignore=shutil.ignore_patterns("logs", "crash-reports"))
    p = os.path.join(copia, "server.properties"); t = open(p, encoding="utf-8").read()
    puerto = m["puerto"] + 12
    t = re.sub(r"(?m)^server-port=.*", f"server-port={puerto}", t); t = re.sub(r"(?m)^query\.port=.*", f"query.port={puerto}", t)
    open(p, "w", encoding="utf-8").write(t)
    args_nf = next(os.path.join(r, "win_args.txt") for r, _, f in os.walk(os.path.join(copia, "libraries", "net", "neoforged", "neoforge")) if "win_args.txt" in f)
    with open(os.path.join(copia, "start.bat"), "w", newline="\r\n") as h:
        h.write('@echo off\ncd /d "%~dp0"\n"%APPDATA%\\PrismLauncher\\java\\java-runtime-delta\\bin\\java.exe" @user_jvm_args.txt '
                f'@{os.path.relpath(args_nf, copia).replace(os.sep, "/")} nogui\n')
    for pedido in args[1:]:
        shutil.copy2(traer(*pedido.split("==")), os.path.join(copia, "mods"))
    print("copia lista:", copia, "puerto", puerto)
