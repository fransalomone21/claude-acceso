"""La puesta al dia de JUGAR, por su efecto y sin ventanas (docs/16 §5.5; L1-03, L1-26, L1-27, L1-34, L1-50).

Compila Lanzador.cs aparte (no publica) y corre 'Minecraft.exe --al-dia <mundo> <carpeta>' sobre una carpeta
temporal: ninguna instancia de Fran se toca.
  A1  en frio: carpeta vacia -> trae cada mod de cliente de la lista del mundo, SHA-1 igual
  A2  jar a medias: uno cortado a la mitad -> lo vuelve a bajar y queda con su SHA-1
  A3  en caliente: nada cambio -> al dia dentro de los 15 s de L1-26
Y contra una Casa de juguete en :8783 que le pasa todo a la de verdad, cuenta de donde sale cada mod y le cambia las direcciones de Modrinth
por unas que no existen (lo mismo que ve el programa sin internet):
  A4  en casa: los mods salen todos de la notebook
  A5  sin internet y creyendose lejos: igual llegan todos, sin insistir con cada uno
  A6  sin internet y sin que la notebook los tenga: lo dice y nombra los que faltan (el rojo)
Uso: python tienda/probar_aldia.py [mundo]  (por defecto conejito; sale 0 si los tres dan lo esperado)
"""
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

AQUI = os.path.dirname(os.path.abspath(__file__))
CASA = "http://127.0.0.1:8765"


def sha1(f):
    return hashlib.sha1(open(f, "rb").read()).hexdigest().upper()


def correr(exe, mundo, mc):
    t0 = time.time()
    rc = subprocess.run([exe, "--al-dia", mundo, mc], timeout=900).returncode
    linea = open(os.path.join(os.path.dirname(exe), "al-dia.txt"), encoding="utf-8").read().strip()
    return rc, linea, time.time() - t0


def faltan(lista, mods):
    """Los mods de cliente de la lista que no estan en la carpeta con su SHA-1."""
    out = []
    for e in lista["mods"]:
        if e.get("lado") == "server" or (e.get("tipo") or "mod") != "mod":
            continue
        f = os.path.join(mods, e["archivo"])
        if not os.path.exists(f) or sha1(f) != e["sha1"].upper():
            out.append(e["archivo"])
    return out


class Puente(BaseHTTPRequestHandler):
    """La Casa de juguete de A4 a A6."""
    sin_internet, tiene, de_aca = False, True, 0

    def log_message(self, *a):
        pass

    def do_GET(self):
        jar = self.path.startswith("/pack/sha1/")
        try:
            if jar and not Puente.tiene:
                raise urllib.error.HTTPError(self.path, 404, "no", {}, None)
            b, code = urllib.request.urlopen(CASA + self.path, timeout=120).read(), 200
            Puente.de_aca += jar
            if self.path.startswith("/pack/mundo-") and Puente.sin_internet:
                b = b.replace(b"https://cdn.modrinth.com/", b"https://modrinth.invalid/")
        except urllib.error.HTTPError as e:
            b, code = b"", e.code
        self.send_response(code)
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)


def compilar(d, nombre, cambios):
    """El programa con otro puerto, para que hable con el puente."""
    import shutil
    c = os.path.join(d, nombre)
    for x in ("iconos", "web", "lanzador"):
        shutil.copytree(os.path.join(AQUI, x), os.path.join(c, x), ignore=shutil.ignore_patterns("*.exe", "*.exe.*"))
    f = os.path.join(c, "lanzador", "Lanzador.cs")
    t = open(f, encoding="utf-8-sig").read()
    for a, b in cambios:
        assert t.count(a) == 1, a
        t = t.replace(a, b)
    open(f, "w", encoding="utf-8-sig").write(t)
    exe = os.path.join(d, "bin", nombre + ".exe")
    r = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", os.path.join(c, "lanzador", "compilar.ps1"), "-Salida", exe], capture_output=True, text=True, errors="replace")
    assert r.returncode == 0, (r.stdout + r.stderr)[-400:]
    return exe


def sin_internet(d, mundo, lista):
    """A4 a A6."""
    r, puerto = [], ("const int PUERTO_CASA = 8765;", "const int PUERTO_CASA = 8783;")
    aca = compilar(d, "en-casa", [puerto])
    lejos = compilar(d, "lejos", [puerto, ("t.ElapsedMilliseconds < 10) return true;", "t.ElapsedMilliseconds < -1) return true;")])
    s = ThreadingHTTPServer(("127.0.0.1", 8783), Puente)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    van = [e for e in lista["mods"] if e.get("lado") != "server" and e["url"].startswith("http")]
    try:
        for n, exe, que, sin, tiene in (("A4", aca, "en casa, de la notebook", False, True), ("A5", lejos, "lejos y sin internet", True, True), ("A6", lejos, "sin internet y sin que la notebook los tenga", True, False)):
            Puente.sin_internet, Puente.tiene, Puente.de_aca = sin, tiene, 0
            mc = os.path.join(d, n, ".minecraft")
            os.makedirs(os.path.join(mc, "mods"))
            rc, linea, seg = correr(exe, mundo, mc)
            f = faltan(lista, os.path.join(mc, "mods"))
            bien = (rc == 0 and not f and Puente.de_aca == len(van) and seg < 60) if tiene else (rc == 1 and len(f) > 90 and "faltan" in linea)
            print(f"[{'BIEN' if bien else 'MAL'}] {n} {que} ({seg:.0f} s): {linea[:90]}; de la notebook {Puente.de_aca} de {len(van)}; faltan {len(f)}", flush=True)
            r.append(bien)
    finally:
        s.shutdown()
    return r


def main():
    mundo = sys.argv[1] if len(sys.argv) > 1 else "conejito"
    lista = json.load(urllib.request.urlopen(f"{CASA}/pack/mundo-{mundo}.json", timeout=15))
    r = []
    with tempfile.TemporaryDirectory(prefix="mc-aldia-") as d:
        exe = os.path.join(d, "bin", "Minecraft.exe")
        os.makedirs(os.path.dirname(exe))
        c = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                            os.path.join(AQUI, "lanzador", "compilar.ps1"), "-Salida", exe], capture_output=True, text=True)
        if c.returncode:
            print("[REVENTO] no compila: " + (c.stdout + c.stderr)[-400:])
            return 2
        mc = os.path.join(d, "inst", ".minecraft")
        mods = os.path.join(mc, "mods")
        os.makedirs(mods)
        rc, linea, seg = correr(exe, mundo, mc)
        f = faltan(lista, mods)
        bien = rc == 0 and not f
        print(f"[{'BIEN' if bien else 'MAL'}] A1 en frio ({seg:.0f} s): {linea}; faltan {len(f)}" + (f" ({', '.join(f[:3])})" if f else ""))
        r.append(bien)
        jars = sorted(x for x in os.listdir(mods) if x.endswith(".jar"))
        if jars:
            v = os.path.join(mods, jars[0])
            b = open(v, "rb").read()
            open(v, "wb").write(b[:len(b) // 2])
            rc, linea, seg = correr(exe, mundo, mc)
            f = faltan(lista, mods)
            bien = rc == 0 and not f and sha1(v) == hashlib.sha1(b).hexdigest().upper()
            print(f"[{'BIEN' if bien else 'MAL'}] A2 jar a medias ({jars[0]}, {seg:.1f} s): {linea}; faltan {len(f)}")
            r.append(bien)
        rc, linea, seg = correr(exe, mundo, mc)
        bien = rc == 0 and seg <= 15
        print(f"[{'BIEN' if bien else 'MAL'}] A3 en caliente ({seg:.1f} s, tope 15 s de L1-26): {linea}")
        r.append(bien)
        r += sin_internet(d, mundo, lista)
    print(f"{sum(r)} de {len(r)} casos bien")
    return 0 if all(r) else 1


if __name__ == "__main__":
    sys.exit(main())
