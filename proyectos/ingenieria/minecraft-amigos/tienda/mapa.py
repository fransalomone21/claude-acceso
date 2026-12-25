"""El mapa en 3D del mundo, dentro de Jugar (docs/30 §5, idea 7; L0-23). Lo dibuja BlueMap 5.16 suelto (github.com/BlueMap-Minecraft/BlueMap;
la ultima que anda con Java 21), que tiene que estar en MinecraftServer/tienda/mapa/bluemap.jar: sin ese archivo, el mapa no existe para la app.
Fran acepto el contrato de Mojang que BlueMap pide el 24/12/2026.

  python tienda/mapa.py conejito     lo dibuja ahora, diciendo cuanto tarda y cuanto pesa

  - Trabaja sobre una copia, y la copia lleva SOLO los pedazos que alguien piso: lo que falta descubrir no esta ni en el archivo.
  - Sin cuevas: lo que no ve el cielo no se dibuja.
  - Solo, una vez que jugaron de nuevo: con todo server apagado, sin el juego abierto y con la compu enchufada. Si algo de eso cambia,
    se corta y sigue otro dia por donde iba.
Se saca borrando este archivo y la carpeta MinecraftServer/tienda/mapa.
"""
import ctypes, json, mimetypes, os, re, shutil, struct, subprocess, sys, threading, time, urllib.parse, zlib

import app
import mundos as M
import relevo as R

RAIZ = os.path.join(M.RAIZ, "mapa")
JAR = os.path.join(RAIZ, "bluemap.jar")
PISADO = 200          # ticks (10 s) con alguien cerca
CADA = 1800           # entre un intento y otro
_llave, _andando, _ultimo = threading.Lock(), set(), {}

CORE = 'accept-download: true\ndata: "../data"\nrender-thread-count: 2\nscan-for-mod-resources: true\nmetrics: false\n'
WEBAPP = 'enabled: true\nwebroot: "web"\nupdate-settings-file: true\nuse-cookies: true\ndefault-to-flat-view: false\nmin-zoom-distance: 5\nmax-zoom-distance: 3000\n'
MAPA = '''world: "world"
dimension: "minecraft:overworld"
name: "%s"
sorting: 0
start-pos: { x: %d, z: %d }
sky-color: "#7dabff"
void-color: "#15131b"
sky-light: 1
ambient-light: 0.1
remove-caves-below-y: 10000
cave-detection-ocean-floor: -1
cave-detection-uses-block-light: false
min-inhabited-time: 0
render-edges: true
edge-light-strength: 15
enable-perspective-view: true
enable-flat-view: true
enable-free-flight-view: false
enable-hires: true
storage: "file"
ignore-missing-light-data: false
'''


# ============================== la copia: solo lo pisado ==============================

def recortar(b):
    """Un archivo de region con solo los pedazos pisados -> (bytes o None si no hay ninguno, {(x, z) adentro de la region: ticks})."""
    cuantos, sobre, cuerpo = {}, bytearray(8192), bytearray()
    for i in range(1024 if len(b) >= 8192 else 0):
        lugar = struct.unpack(">I", b[i * 4:i * 4 + 4])[0]
        o = (lugar >> 8) * 4096
        if not o or o + 5 > len(b):
            continue
        n, como = struct.unpack(">IB", b[o:o + 5])
        if como != 2 or n < 2:   # comprimido de otra manera: no se sabe si lo pisaron, asi que no se muestra
            continue
        try:
            x = zlib.decompress(b[o + 5:o + 4 + n])
        except zlib.error:
            continue
        p = x.find(b"\x04\x00\x0dInhabitedTime")
        t = struct.unpack(">q", x[p + 16:p + 24])[0] if p >= 0 else 0
        if t < PISADO:
            continue
        cuantos[i % 32, i // 32] = t
        largo = (4 + n + 4095) // 4096
        sobre[i * 4:i * 4 + 4] = struct.pack(">I", ((2 + len(cuerpo) // 4096) << 8) | largo)
        sobre[4096 + i * 4:4100 + i * 4] = b[4096 + i * 4:4100 + i * 4]
        cuerpo += b[o:o + 4 + n].ljust(largo * 4096, b"\0")
    return (bytes(sobre + cuerpo), cuantos) if cuantos else (None, {})


def copiar(m, d):
    """La copia al dia en d/world. Solo relee las regiones que cambiaron. Devuelve (pedazos pisados, donde mas estuvieron en bloques)."""
    nivel, destino, f = os.path.join(M.carpeta(m), m["nivel"]), os.path.join(d, "world"), os.path.join(d, "regiones.json")
    visto, nuevo = app._leer_json(f, {}), {}
    os.makedirs(os.path.join(destino, "region"), exist_ok=True)
    shutil.copy2(os.path.join(nivel, "level.dat"), destino)
    if os.path.isdir(os.path.join(nivel, "datapacks")):
        shutil.copytree(os.path.join(nivel, "datapacks"), os.path.join(destino, "datapacks"), dirs_exist_ok=True)
    for a in sorted(os.scandir(os.path.join(nivel, "region")), key=lambda a: a.name):
        r = re.fullmatch(r"r\.(-?\d+)\.(-?\d+)\.mca", a.name)
        if not r:
            continue
        s, va = os.stat(a.path), os.path.join(destino, "region", a.name)
        k = [s.st_mtime_ns, s.st_size]
        if visto.get(a.name, [0])[0] == k and (not visto[a.name][1] or os.path.exists(va)):
            nuevo[a.name] = visto[a.name]
            continue
        with open(a.path, "rb") as h:
            b, cuantos = recortar(h.read())
        s = os.stat(a.path)
        if [s.st_mtime_ns, s.st_size] != k or not se_puede(m):
            raise M.Error("empezaron a jugar mientras se copiaba: queda para después")
        if b:
            with open(va, "wb") as h:
                h.write(b)
        elif os.path.exists(va):
            os.remove(va)
        mas = max(cuantos, key=cuantos.get) if cuantos else None
        nuevo[a.name] = [k, len(cuantos), mas and [cuantos[mas], (int(r[1]) * 32 + mas[0]) * 16 + 8, (int(r[2]) * 32 + mas[1]) * 16 + 8]]
    for x in set(os.listdir(os.path.join(destino, "region"))) - set(nuevo):
        os.remove(os.path.join(destino, "region", x))
    app._escribir_json(f, nuevo)
    casa = max((v[2] for v in nuevo.values() if v[2]), default=[0, 0, 0])
    return sum(v[1] for v in nuevo.values()), casa[1:]


# ============================== cuando, y dibujar ==============================

def enchufada():
    b = (ctypes.c_ubyte * 12)()
    return bool(ctypes.windll.kernel32.GetSystemPowerStatus(b)) and b[0] == 1


def jugando():
    """Hay un juego abierto o un server andando en esta maquina."""
    if any(R.en_uso(x) for x in M.leer()):
        return True
    r = subprocess.run(["tasklist", "/fi", "imagename eq javaw.exe", "/nh"], capture_output=True, text=True, errors="replace", creationflags=0x08000000)
    return "javaw.exe" in r.stdout


def se_puede(m):
    return enchufada() and R.quieto(m) and not R._vecina_prendida(m["id"], fresco=False)[0] and not jugando()


def dibujar(m, decir=print):
    d = os.path.join(RAIZ, m["id"])
    if not se_puede(m):
        raise M.Error("Se dibuja con el server apagado, el juego cerrado y la compu enchufada.")
    t0 = time.time()
    fecha = os.path.getmtime(os.path.join(M.carpeta(m), m["nivel"], "level.dat"))
    pedazos, casa = copiar(m, d)
    if not pedazos:
        raise M.Error("todavía no pisaron nada")
    decir(f"copia: {pedazos} pedazos pisados, {time.time() - t0:.0f} s")
    for f, t in (("core.conf", CORE), ("webapp.conf", WEBAPP), ("webserver.conf", "enabled: false\n"), ("storages/file.conf", 'storage-type: file\nroot: "web/maps"\ncompression: gzip\n'),
                 ("maps/mundo.conf", MAPA % (re.sub(r'["\\]', "", m["nombre"]), *casa))):
        f = os.path.join(d, "config", *f.split("/"))
        os.makedirs(os.path.dirname(f), exist_ok=True)
        with open(f, "w", encoding="utf-8") as h:
            h.write(t)
    os.makedirs(os.path.join(d, "config", "packs"), exist_ok=True)
    t1 = time.time()
    with open(os.path.join(d, "salida.txt"), "w") as h:   # 0x4000: prioridad por debajo de lo normal; 0x08000000: sin ventana
        p = subprocess.Popen([os.path.join(M.JDK, "java.exe"), "-Xmx3G", "-jar", JAR, "-c", "config", "-v", "1.21.1", "-n", os.path.join(M.carpeta(m), "mods"), "-g", "-s", "-r"], cwd=d, stdout=h,
                             stderr=subprocess.STDOUT, creationflags=0x4000 | 0x08000000)
        try:
            while p.poll() is None:
                time.sleep(2)
                if not se_puede(m):
                    raise M.Error("empezaron a jugar o se desenchufó: sigue otro día")
        finally:
            if p.poll() is None:
                p.kill()
                p.wait()
    with open(os.path.join(d, "salida.txt"), encoding="utf-8", errors="replace") as h:
        if p.returncode or "up-to-date" not in h.read():
            raise M.Error(f"BlueMap no terminó: mirá {d}\\salida.txt")
    app._escribir_json(os.path.join(d, "listo.json"), {"mundo": fecha, "cuando": time.strftime("%Y-%m-%d %H:%M"), "casa": casa, "pedazos": pedazos})
    mb = sum(os.path.getsize(os.path.join(a, x)) for a, _, fs in os.walk(os.path.join(d, "web")) for x in fs) / 1e6
    decir(f"dibujo: {time.time() - t1:.0f} s; pesa {mb:.0f} MB")


def _solo(m):
    try:
        dibujar(m, lambda t: print(f"mapa de {m['id']}: {t}", flush=True))
    except (M.Error, OSError) as e:
        print(f"mapa de {m['id']}: {e}", flush=True)
    finally:
        with _llave:
            _andando.discard(m["id"])


def get(m):
    """Lo que muestra Jugar. Y si jugaron desde el ultimo dibujo y se puede, arranca solo."""
    if not os.path.isfile(JAR):
        return {}
    d = os.path.join(RAIZ, m["id"])
    listo = app._leer_json(os.path.join(d, "listo.json"), None)
    level = os.path.join(M.carpeta(m), m["nivel"], "level.dat")
    with _llave:
        toca = os.path.exists(level) and (not listo or os.path.getmtime(level) > listo["mundo"] + 60) and m["id"] not in _andando and not _andando and time.time() - _ultimo.get(m["id"], 0) > CADA
        if toca:
            _ultimo[m["id"]] = time.time()
            if se_puede(m):
                _andando.add(m["id"])
                threading.Thread(target=_solo, args=(m,), daemon=True).start()
        r = {"dibujando": m["id"] in _andando}
    if listo and os.path.exists(os.path.join(d, "web", "index.html")):
        x, z = listo["casa"]
        r.update(cuando=listo["cuando"], url=f"/mapa/{m['id']}/index.html#mundo:{x}:75:{z}:260:0.5:0.75:0:0:perspective")
    return r if r["dibujando"] or "url" in r else {}


# ============================== servirlo ==============================

def servir(h):
    """Los archivos de /mapa/<mundo>/, con h el pedido de tienda.py. BlueMap guarda comprimido lo grande: se manda asi y el navegador lo abre."""
    ruta = urllib.parse.unquote(urllib.parse.urlsplit(h.path).path)
    x = re.fullmatch(r"/mapa/([a-z0-9-]+)/(.*)", ruta)
    base = os.path.join(RAIZ, x[1], "web") if x else ""
    f = os.path.normpath(os.path.join(base, x[2] or "index.html")) if x else ""
    adentro = bool(x) and f.startswith(base + os.sep)
    gz = adentro and not os.path.isfile(f) and os.path.isfile(f + ".gz")
    if not adentro or not (gz or os.path.isfile(f)):
        h.send_response(204 if adentro and "/tiles/" in ruta else 404)   # un pedazo que no pisaron no es un error
        h.send_header("Content-Length", "0")
        return h.end_headers()
    with open(f + (".gz" if gz else ""), "rb") as a:
        b = a.read()
    h.send_response(200)
    if gz:
        h.send_header("Content-Encoding", "gzip")
    h.send_header("Content-Type", {".js": "text/javascript", ".json": "application/json"}.get(os.path.splitext(f)[1]) or mimetypes.guess_type(f)[0] or "application/octet-stream")
    h.send_header("Content-Length", str(len(b)))
    h.end_headers()
    h.wfile.write(b)


if __name__ == "__main__":
    try:
        dibujar(M.uno(sys.argv[1]))
    except M.Error as e:
        sys.exit(str(e))
