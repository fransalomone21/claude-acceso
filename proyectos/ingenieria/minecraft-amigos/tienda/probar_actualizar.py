"""Que todo se actualice solo al abrir la app (docs/26; L1-03, L1-36): el programa VIEJO, el que tenia la notebook de Male el
2026-12-24, abierto sobre una instancia de juguete y sin tocar nada mas. No abre Minecraft ni toca las instancias de verdad.

  U1  el viejo se cambia por el nuevo y vuelve a abrir
  U2  y la instancia queda con los mods, shaders y texturas de hoy, por SHA-1, sin apretar JUGAR
  U3  con la app abierta, Fran suma un mod y un shader y saca otro mod: llega solo
  U4  Fran vuelve atras: el mod y el shader se van; el shader que puso el jugador queda
  U5  con la app abierta sale otro programa: se cambia solo
  U6  la Casa que atiende ofrece uno mas viejo: no baja de version
  U7  la vuelta atras: el codigo publicado antes (ANTES), compilado de nuevo, reemplaza al de hoy y abre
El viejo se compila de su fuente (el historial del repo) con la carpeta de Prism y el puerto de juguete: es lo unico que cambia.
Uso: python tienda/probar_actualizar.py [mundo]     (la Casa tiene que estar prendida)
"""
import hashlib, json, os, re, shutil, subprocess, sys, tempfile, threading, time
from http.server import ThreadingHTTPServer

import probar_jugar as J

AQUI = os.path.dirname(os.path.abspath(__file__))
MUNDO = sys.argv[1] if len(sys.argv) > 1 else "conejito"
ANTES = "a5b26ca3"   # la fuente de FFE7B0E932, lo que esta publicado hasta la app nueva
VIEJO = "b6ea181f"   # la fuente de D8B5E58CE7, el programa de la notebook de Male
malos = []


def caso(n, bien, que=""):
    print(f"[{'BIEN' if bien else 'MAL'}] {n}" + (f": {que}" if que else ""), flush=True)
    if not bien:
        malos.append(n)


def sha1(b):
    return hashlib.sha1(b).hexdigest().upper()


def compilar(d, nombre, fuente, script, version=None):
    """Una fuente con lo de juguete puesto. version pisa el numero que le pone compilar.ps1."""
    c = os.path.join(d, "fuente-" + nombre)
    l = os.path.join(c, "lanzador")
    os.makedirs(l)
    for x in ("iconos", "web"):
        shutil.copytree(os.path.join(AQUI, x), os.path.join(c, x))
    if os.path.isdir(os.path.join(AQUI, "lanzador", "webview2")):
        shutil.copytree(os.path.join(AQUI, "lanzador", "webview2"), os.path.join(l, "webview2"))
    for viejo, nuevo in (
            ('Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData), "PrismLauncher")', f'@"{d}\\PrismLauncher"'),
            ("const int PUERTO_CASA = 8765;", "const int PUERTO_CASA = 8783;"), ('new Mutex(true, "MinecraftCasa-Lanzador"', 'new Mutex(true, "MinecraftCasa-Prueba"'),
            ('Process.GetProcessesByName("javaw")', "new Process[0]")):
        assert viejo in fuente, viejo
        fuente = fuente.replace(viejo, nuevo)
    # el titulo, segun la version: que Fran no confunda la copia con la suya
    fuente = fuente.replace('Text = "Minecraft Casa";', 'Text = "Minecraft Casa (prueba)";').replace('Text = "Minecraft - "', 'Text = "(prueba) Minecraft - "')
    if version:
        script = re.sub(r"\$\(\(Get-Date\)[^;]*?\)\);", str(version) + ";", script)
        assert str(version) in script
    open(os.path.join(l, "Lanzador.cs"), "w", encoding="utf-8-sig").write(fuente)
    open(os.path.join(l, "compilar.ps1"), "w", encoding="utf-8").write(script)
    sale = os.path.join(d, nombre + ".exe")
    r = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", os.path.join(l, "compilar.ps1"), "-Salida", sale], capture_output=True, text=True, errors="replace")
    assert r.returncode == 0, r.stdout[-800:]
    return open(sale, "rb").read()


class Casa(J.Falsa):
    """La de verdad, con otro programa publicado y con lo que cada caso le cambia a la lista del mundo."""
    programa, version, lista, sello, extra = b"", 0, None, "1", {}

    def do_GET(self):
        r = self.path.split("?")[0]
        if r == "/api/programa":
            return self._json({"sha1": sha1(Casa.programa), "version": Casa.version, "bytes": len(Casa.programa), "url": "/programa/Minecraft.exe", "red_casa": []})
        if r == "/api/mundos":
            d = json.loads(J.get("/api/mundos"))
            for m in d["mundos"]:
                m["sello"] = Casa.sello if m["id"] == MUNDO else "x"
            return self._json(dict(d, programa=Casa.version))
        b = Casa.programa if r == "/programa/Minecraft.exe" else json.dumps(Casa.lista).encode() if r == f"/pack/mundo-{MUNDO}.json" else Casa.extra.get(r) or J.get(self.path)
        self.send_response(200); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)


def espera(f, tope):
    t0 = time.time()
    while time.time() - t0 < tope:
        try:
            if f():
                return time.time() - t0
        except OSError:   # el programa esta moviendo ese archivo ahora
            pass
        time.sleep(0.5)
    return None


def main():
    # el de Fran puede estar abierto: la copia tiene su Mutex, su puerto y su carpeta, y se la cierra por su ruta (2026-12-24)
    if any("(prueba)" in J.texto(h) and "Minecraft" in J.texto(h) for h in J.hijos(0)):
        print("[NO CORRE] hay otra prueba del programa andando"); return 2
    d = tempfile.mkdtemp(prefix="mc-actualizar-")
    s = ThreadingHTTPServer(("127.0.0.1", 8783), Casa)
    s.handle_error = lambda *a: None
    threading.Thread(target=s.serve_forever, daemon=True).start()
    exe = os.path.join(d, "app", "Minecraft.exe")
    en_exe = lambda: sha1(open(exe, "rb").read()) if os.path.exists(exe) else None
    try:
        git = lambda f: subprocess.run(["git", "show", f"{VIEJO}:./lanzador/{f}"], cwd=AQUI, capture_output=True, check=True).stdout.decode("utf-8-sig")
        viejo = compilar(d, "viejo", git("Lanzador.cs"), git("compilar.ps1"))
        hoy, script = open(os.path.join(AQUI, "lanzador", "Lanzador.cs"), encoding="utf-8-sig").read(), open(os.path.join(AQUI, "lanzador", "compilar.ps1"), encoding="utf-8").read()
        nuevo, otro = compilar(d, "nuevo", hoy, script, 202612250001), compilar(d, "otro", hoy, script, 202612250002)

        m = next(x for x in json.loads(J.get("/api/mundos"))["mundos"] if x["id"] == MUNDO)
        inst = m["instancia"] or m["nombre"]
        real = os.path.join(os.environ["APPDATA"], "PrismLauncher", "instances", inst, ".minecraft")
        mc = os.path.join(d, "PrismLauncher", "instances", inst, ".minecraft")
        base = json.loads(J.get(f"/pack/mundo-{MUNDO}.json"))
        carpeta = {"mod": "mods", "shader": "shaderpacks", "resourcepack": "resourcepacks"}
        for c in carpeta.values():
            os.makedirs(os.path.join(mc, c))
        json.dump({"accounts": [{"profile": {"name": "prueba"}}]}, open(os.path.join(d, "PrismLauncher", "accounts.json"), "w"))
        open(os.path.join(mc, "options.txt"), "w").write("lang:es_ar\nresourcePacks:[]\n")
        van = [e for e in base["mods"] if e["lado"] != "server"]
        mods = sorted((e for e in van if (e.get("tipo") or "mod") == "mod"), key=lambda e: e["bytes"])
        # una maquina atrasada: le faltan tres mods y los shaders, y tiene uno que ya no va
        for e in mods[3:]:
            f = os.path.join(real, "mods", e["archivo"])
            if os.path.exists(f):
                shutil.copy2(f, os.path.join(mc, "mods"))
        open(os.path.join(mc, "mods", "ya-no-va.jar"), "wb").write(b"viejo")
        open(os.path.join(mc, "shaderpacks", "el del jugador.zip"), "wb").write(b"mio")

        def igual(lista):
            """La instancia contra la lista, por SHA-1. '' si es igual."""
            for t, c in carpeta.items():
                quiero = {e["archivo"]: e["sha1"].upper() for e in lista["mods"] if e["lado"] != "server" and (e.get("tipo") or "mod") == t}
                hay = {n: sha1(open(os.path.join(mc, c, n), "rb").read()) for n in os.listdir(os.path.join(mc, c)) if not n.endswith(".part") and n != "el del jugador.zip"}
                if hay != quiero:
                    return f"{c}: faltan {sorted(set(quiero) - set(hay))[:3]}, sobran {sorted(set(hay) - set(quiero))[:3]}, distintos {[n for n in quiero if n in hay and hay[n] != quiero[n]][:3]}"
            return ""

        os.makedirs(os.path.dirname(exe))
        open(exe, "wb").write(viejo)
        open(os.path.join(d, "app", "lanzador.ini"), "w").write(f"{MUNDO}\nprueba\nnormal\nauto\n")
        Casa.programa, Casa.version, Casa.lista = nuevo, 202612250001, base
        subprocess.Popen([exe])
        t = espera(lambda: en_exe() == sha1(nuevo), 60)
        caso("U1 el viejo se cambia por el nuevo", t is not None, f"{t:.0f} s" if t else str(en_exe()))
        t = espera(lambda: igual(base) == "", 180)
        caso("U2 la instancia queda como hoy, sin tocar JUGAR", t is not None, f"{t:.0f} s, {len(mods)} mods y {len(van) - len(mods)} de estilo" if t is not None else igual(base))

        jar, zip_ = b"un mod nuevo", b"un shader nuevo"
        Casa.extra = {"/pack/prueba/nuevo.jar": jar, "/pack/prueba/nuevo.zip": zip_}
        mas = dict(base, mods=[e for e in base["mods"] if e is not mods[0]] + [
            {"archivo": "nuevo.jar", "sha1": sha1(jar), "bytes": len(jar), "url": "prueba/nuevo.jar", "lado": "both"},
            {"archivo": "nuevo.zip", "sha1": sha1(zip_), "bytes": len(zip_), "url": "prueba/nuevo.zip", "lado": "client", "tipo": "shader", "opcional": True}])
        Casa.lista, Casa.sello = mas, "2"
        t = espera(lambda: igual(mas) == "", 60)
        caso("U3 con la app abierta, lo que Fran suma y saca llega solo", t is not None, f"{t:.0f} s" if t else igual(mas))
        Casa.lista, Casa.sello = base, "3"
        t = espera(lambda: igual(base) == "", 60)
        caso("U4 y vuelve atras; el shader del jugador queda", t is not None and os.path.exists(os.path.join(mc, "shaderpacks", "el del jugador.zip"))
             and os.path.exists(os.path.join(mc, "estilo_fuera_de_pack", "nuevo.zip")), f"{t:.0f} s" if t else igual(base))
        Casa.programa, Casa.version = otro, 202612250002
        t = espera(lambda: en_exe() == sha1(otro), 60)
        caso("U5 con la app abierta sale otro programa: se cambia solo", t is not None, f"{t:.0f} s" if t else "")
        time.sleep(4)
        Casa.programa, Casa.version = nuevo, 202612250001
        cerrar(exe)
        subprocess.Popen([exe])
        time.sleep(15)
        caso("U6 le ofrecen uno mas viejo: no baja de version", en_exe() == sha1(otro) and vivos(exe))
        de = lambda f: subprocess.run(["git", "show", f"{ANTES}:./lanzador/{f}"], cwd=AQUI, capture_output=True, check=True).stdout.decode("utf-8-sig")
        Casa.programa, Casa.version = compilar(d, "antes", de("Lanzador.cs"), de("compilar.ps1"), 202612250003), 202612250003
        t = espera(lambda: en_exe() == sha1(Casa.programa) and vivos(exe), 60); time.sleep(5)
        caso("U7 la vuelta atras: vuelve al de antes y abre", t is not None and bool(vivos(exe)), f"{t:.0f} s" if t else "")
        print("   " + " / ".join(open(os.path.join(d, "app", "lanzador.log"), encoding="utf-8").read().splitlines()[-4:]))
    finally:
        cerrar(exe)
        s.shutdown(); time.sleep(1); shutil.rmtree(d, ignore_errors=True)
    print("TODO BIEN" if not malos else f"{len(malos)} MAL")
    return 1 if malos else 0


def vivos(exe):
    r = subprocess.run(["powershell", "-NoProfile", "-Command", f"(Get-Process Minecraft -ErrorAction SilentlyContinue | Where-Object {{ $_.Path -eq '{exe}' }}).Id"], capture_output=True, text=True)
    return r.stdout.split()


def cerrar(exe):
    for p in vivos(exe):
        subprocess.run(["taskkill", "/PID", p, "/F"], capture_output=True)
    time.sleep(1)


if __name__ == "__main__":
    sys.exit(main())
