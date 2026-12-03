"""Baja a un Flashpoint Infinity los juegos de scripts/era-flash.json, como los bajaria el launcher, y los deja
jugables sin internet. Corre en la maquina que tiene el Flashpoint (python -I era-flash.py <modo> ...).

  medir    <lista.json>            que juegos de la lista estan en disco y cuales no (no escribe nada)
  bajar    <lista.json> [--sin X]  baja lo que falta: los paquetes (Data/Games, sha256 verificado, y la base marca
                                   presentOnDisk como hace el launcher) y, para los juegos 'legacy' sin paquete, el
                                   .swf principal al htdocs local. Respalda la base antes de escribirla.
  sabotaje <lista.json>            toma un paquete que da OK, le cambia el tamano esperado y exige el rojo
  playlist <lista.json> [--sin X]  escribe la lista «Friv 2010» del launcher (Data/Playlists/Friv2010.json)
  iconos   <lista.json>            el logo de cada juego como .ico en C:\\Games\\_indice\\iconos\\fp-<id>.ico
--sin: ids separados por coma que no se bajan en esa maquina (Happy Wheels pesa 9 GB).
No ejecuta ningun programa bajado: solo baja datos y escribe la base y archivos de texto.

Convencion medida el 2026-11-29: el archivo es <gameId>-<ms de dateAdded>.zip bajo gameDataSources (200 con el
tamano exacto; +1 ms da 404). Fuente de la lista: era-flash.json (sin rutas: el repo es publico).
"""
import hashlib, json, os, shutil, sqlite3, sys, time, urllib.request
from datetime import datetime
from urllib.parse import urlsplit, unquote

FP = os.environ.get("FLASHPOINT", r"C:\Flashpoint")
sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def prefs():
    return json.load(open(os.path.join(FP, "preferences.json"), encoding="utf-8"))


def base():
    return sqlite3.connect(os.path.join(FP, "Data", "flashpoint.sqlite"))


def nombre_zip(d):
    ms = int(datetime.fromisoformat(d["dateAdded"].replace("Z", "+00:00")).timestamp() * 1000)
    return f"{d['gameId']}-{ms}.zip"


def sha(ruta):
    h = hashlib.sha256()
    with open(ruta, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def ruta_legacy(url):
    p = urlsplit(url)
    return os.path.join(FP, "Legacy", "htdocs", p.netloc, *unquote(p.path).lstrip("/").split("/"))


def estado(db, gid):
    """('paquete', dato) si tiene paquete activo; ('legacy', url) si no."""
    g = db.execute("select activeDataId, launchCommand from game where id=?", (gid,)).fetchone()
    if g is None:
        return ("no-existe", None)
    if g[0]:
        cols = [r[1] for r in db.execute("PRAGMA table_info(game_data)")]
        d = dict(zip(cols, db.execute("select * from game_data where id=?", (g[0],)).fetchone()))
        return ("paquete", d)
    return ("legacy", g[1])


def presente(tipo, x):
    if tipo == "paquete":
        r = os.path.join(FP, "Data", "Games", nombre_zip(x))
        if not os.path.exists(r):
            return False, "falta"
        if os.path.getsize(r) != x["size"]:
            return False, "tamano distinto"
        return (True, "ok") if (x["presentOnDisk"] == 1) else (False, "en disco, la base no lo marca")
    if tipo == "legacy":
        r = ruta_legacy(x)
        return (os.path.exists(r) and os.path.getsize(r) > 0), r
    return False, "no existe en la base"


def app_url(db, app_id):
    """El .swf de una version alternativa (additional_app de Flashpoint: la premium, la de trucos, otro idioma)."""
    r = db.execute("select launchCommand from additional_app where id=?", (app_id,)).fetchone()
    return r[0].split("?")[0] if r else None


def en_zip(d, url):
    """La version alternativa viene adentro del paquete del juego (content/<host>/<ruta>)?"""
    import zipfile
    z = os.path.join(FP, "Data", "Games", nombre_zip(d))
    if not os.path.exists(z):
        return False
    p = urlsplit(url)
    buscado = ("content/" + p.netloc + unquote(p.path)).lower()
    with zipfile.ZipFile(z) as f:
        return any(n.lower() == buscado for n in f.namelist())


def presente_app(db, j):
    """Una version alternativa esta lista si el juego esta y su .swf esta en el paquete o en el htdocs local."""
    tipo, x = estado(db, j["id"])
    ok, por = presente(tipo, x)
    if not ok:
        return False, "falta el juego: " + por
    url = app_url(db, j["app"])
    if url is None:
        return False, "la version no existe en la base"
    if tipo == "paquete" and en_zip(x, url):
        return True, "en el paquete"
    r = ruta_legacy(url)
    return (os.path.exists(r) and os.path.getsize(r) > 0), r


def bajar_url(url, destino):
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    tmp = destino + ".parcial"
    req = urllib.request.Request(url, headers={"User-Agent": "Flashpoint Launcher"})
    with urllib.request.urlopen(req, timeout=120) as r, open(tmp, "wb") as f:
        shutil.copyfileobj(r, f, 1 << 20)
    os.replace(tmp, destino)


def main():
    modo, lista = sys.argv[1], json.load(open(sys.argv[2], encoding="utf-8"))["juegos"]
    sin = set(sys.argv[sys.argv.index("--sin") + 1].split(",")) if "--sin" in sys.argv else set()
    db = base()
    if modo == "medir" or modo == "sabotaje":
        if modo == "sabotaje":
            # copia de trabajo del Flashpoint no: se corrompe el tamano esperado en memoria y se exige el rojo
            # un paquete que HOY da OK (si no, el rojo saldria por 'falta' y no probaria el control de tamano)
            j = next(j for j in lista if estado(db, j["id"])[0] == "paquete" and presente(*estado(db, j["id"]))[0])
            tipo, d = estado(db, j["id"])
            d = dict(d, size=d["size"] + 1)
            ok, por = presente(tipo, d)
            print(("ROJO como debe" if not ok else "VERDE: el control esta ciego") + f": {j['nombre']} ({por})")
            sys.exit(0 if not ok else 1)
        faltan = 0
        for j in lista:
            if j["id"] in sin:
                continue
            tipo, x = estado(db, j["id"])
            ok, por = presente_app(db, j) if j.get("app") else presente(tipo, x)
            tipo = "version" if j.get("app") else tipo
            faltan += not ok
            print(f"{'OK ' if ok else 'NO '} {tipo:8} {j['nombre']}" + ("" if ok else f"  <- {por}"))
        print(f"{len(lista) - len(sin) - faltan} de {len(lista) - len(sin)} en disco")
        sys.exit(0 if faltan == 0 else 1)
    if modo == "playlist":
        # la lista «Friv 2010» dentro del launcher de Flashpoint (Data/Playlists), con la forma de las que trae
        pid = "f1a5d010-2010-4f1a-a5d0-f1a5d0102010"
        pl = {"id": pid, "title": "Friv 2010", "description": "Los juegos Flash y de Facebook de la carpeta Friv 2010 "
              "(juegos-casa, era-flash.json).", "author": "Fran", "library": "arcade", "extreme": False, "icon": None,
              "games": [{"id": 900000 + i, "playlistId": pid, "order": i, "notes": j["nombre"], "gameId": j["id"]}
                        for i, j in enumerate(x for x in lista if x["id"] not in sin and not x.get("app"))]}
        dest = os.path.join(FP, "Data", "Playlists", "Friv2010.json")
        json.dump(pl, open(dest, "w", encoding="utf-8"), ensure_ascii=False, indent="\t")
        print("lista escrita:", dest, len(pl["games"]), "juegos"); return
    if modo == "iconos":
        # el logo de cada juego (el que muestra el launcher) como .ico para su acceso: C:\Games\_indice\iconos\fp-<id>.ico
        from PIL import Image
        import io
        base_img = prefs().get("onDemandBaseUrl", "").rstrip("/") + "/"
        dest = r"C:\Games\_indice\iconos"
        os.makedirs(dest, exist_ok=True)
        def uno(j):
            ico = os.path.join(dest, f"fp-{j['id']}.ico")
            if os.path.exists(ico):
                return
            gid = j["id"]
            try:
                req = urllib.request.Request(f"{base_img}Logos/{gid[:2]}/{gid[2:4]}/{gid}.png", headers={"User-Agent": "Flashpoint Launcher"})
                im = Image.open(io.BytesIO(urllib.request.urlopen(req, timeout=60).read())).convert("RGBA")
                lado = max(im.size)
                cuadro = Image.new("RGBA", (lado, lado), (0, 0, 0, 0))
                cuadro.paste(im, ((lado - im.width) // 2, (lado - im.height) // 2))
                cuadro.save(ico, sizes=[(256, 256), (64, 64), (48, 48), (32, 32), (16, 16)])
                print("icono:", j["nombre"], flush=True)
            except Exception as e:
                print("SIN ICONO:", j["nombre"], "->", e, flush=True)
        # el servidor tarda ~10 s por pedido (2026-12-03): de a 12 a la vez
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(12) as ex:
            list(ex.map(uno, lista))
        return
    if modo != "bajar":
        print(__doc__); sys.exit(2)
    p = prefs()
    fuente = p["gameDataSources"][0]["arguments"][0]
    # los juegos 'legacy' (sin paquete) los sirve el game server desde estos htdocs en linea (Server/proxySettings.json)
    texto = open(os.path.join(FP, "Server", "proxySettings.json"), encoding="utf-8").read()
    import re
    legacy_base = next(u for u in re.findall(r'https?://[^"\s]+', texto) if "Legacy/htdocs" in u and u.startswith("https"))
    resp = os.path.join(FP, "Data", f"flashpoint.sqlite.antes-era-flash-{time.strftime('%Y%m%d-%H%M')}")
    # un solo respaldo: el de antes de la primera escritura (453 MB cada uno)
    if not any(n.startswith("flashpoint.sqlite.antes-era-flash") for n in os.listdir(os.path.join(FP, "Data"))):
        db.close(); shutil.copy2(os.path.join(FP, "Data", "flashpoint.sqlite"), resp); db = base()
        print("respaldo de la base:", resp)
    from urllib.parse import quote
    if "--hilos" in sys.argv:
        return bajar_en_paralelo(db, lista, sin, fuente, legacy_base, int(sys.argv[sys.argv.index("--hilos") + 1]))
    for j in lista:
        if j["id"] in sin:
            print("salteado:", j["nombre"]); continue
        if j.get("app"):
            # version alternativa: el juego base lo baja su propia entrada; aca solo su .swf si no viene en el paquete
            ok, por = presente_app(db, j)
            if ok:
                print("ya estaba:", j["nombre"]); continue
            if por.startswith("falta el juego"):
                print("FALTA EL JUEGO BASE de:", j["nombre"]); continue
            try:
                url = app_url(db, j["app"])
                u = urlsplit(url)
                bajar_url(legacy_base.rstrip("/") + "/" + u.netloc + quote(unquote(u.path)), ruta_legacy(url))
                print("bajado (version):", j["nombre"])
            except Exception as e:
                print("FALLO:", j["nombre"], "->", e)
            continue
        tipo, x = estado(db, j["id"])
        ok, por = presente(tipo, x)
        if ok:
            print("ya estaba:", j["nombre"]); continue
        try:
            if tipo == "paquete":
                nz = nombre_zip(x)
                dest = os.path.join(FP, "Data", "Games", nz)
                if not (os.path.exists(dest) and os.path.getsize(dest) == x["size"]):
                    bajar_url(fuente + nz, dest)
                h = sha(dest)
                if h.lower() != x["sha256"].lower():
                    os.remove(dest)
                    print("SHA DISTINTO, borrado:", j["nombre"]); continue
                db.execute("update game_data set presentOnDisk=1, path=? where id=?", (nz, x["id"]))
                db.execute("update game set activeDataOnDisk=1 where id=?", (j["id"],))
                db.commit()
                print(f"bajado: {j['nombre']} ({x['size'] / 1e6:.1f} MB, sha256 ok)")
            elif tipo == "legacy":
                u = urlsplit(x)
                # la ruta va citada: hay .swf con espacios («zombie trailer park.swf»)
                bajar_url(legacy_base.rstrip("/") + "/" + u.netloc + quote(unquote(u.path)), ruta_legacy(x))
                print("bajado (legacy, swf principal):", j["nombre"])
            else:
                print("NO EXISTE en la base:", j["nombre"])
        except Exception as e:
            print("FALLO:", j["nombre"], "->", e)


def bajar_en_paralelo(db, lista, sin, fuente, legacy_base, hilos):
    """Lo mismo que el bucle de 'bajar', con N descargas a la vez: el servidor de Flashpoint tarda ~10 s en
    contestar cada pedido (medido el 2026-12-03), y de a uno 1.390 juegos llevaban horas. La base se lee y se
    escribe solo en este hilo; los hilos solo bajan y calculan el sha256."""
    from concurrent.futures import ThreadPoolExecutor, as_completed
    from urllib.parse import quote
    trabajo = []   # (juego, tipo, dato, url, destino)
    for j in lista:
        if j["id"] in sin or j.get("app"):
            continue    # las versiones alternativas las baja el modo secuencial
        tipo, x = estado(db, j["id"])
        if presente(tipo, x)[0]:
            continue
        if tipo == "paquete":
            nz = nombre_zip(x)
            trabajo.append((j, tipo, x, fuente + nz, os.path.join(FP, "Data", "Games", nz)))
        elif tipo == "legacy":
            u = urlsplit(x)
            trabajo.append((j, tipo, x, legacy_base.rstrip("/") + "/" + u.netloc + quote(unquote(u.path)), ruta_legacy(x)))
        else:
            print("NO EXISTE en la base:", j["nombre"], flush=True)
    print(f"a bajar: {len(trabajo)} con {hilos} hilos", flush=True)

    def uno(t):
        j, tipo, x, url, dest = t
        try:
            if not (tipo == "paquete" and os.path.exists(dest) and os.path.getsize(dest) == x["size"]):
                bajar_url(url, dest)
            return t, (sha(dest) if tipo == "paquete" else None)
        except Exception as e:
            raise RuntimeError(f"{j['nombre']} -> {e}")

    ok = mal = 0
    with ThreadPoolExecutor(hilos) as ex:
        for f in as_completed([ex.submit(uno, t) for t in trabajo]):
            try:
                (j, tipo, x, url, dest), h = f.result()
            except Exception as e:
                mal += 1; print("FALLO:", e, flush=True); continue
            if tipo == "paquete":
                if h.lower() != x["sha256"].lower():
                    os.remove(dest); mal += 1; print("SHA DISTINTO, borrado:", j["nombre"], flush=True); continue
                db.execute("update game_data set presentOnDisk=1, path=? where id=?", (os.path.basename(dest), x["id"]))
                db.execute("update game set activeDataOnDisk=1 where id=?", (j["id"],))
                db.commit()
            ok += 1
            if ok % 50 == 0:
                print(f"  ... {ok} bajados", flush=True)
    print(f"listo: {ok} bajados, {mal} con falla", flush=True)


if __name__ == "__main__":
    main()
