"""La puesta al dia de JUGAR, por su efecto y sin ventanas (docs/16 §5.5; L1-03, L1-26, L1-50).

Compila Lanzador.cs aparte (no publica) y corre 'Minecraft.exe --al-dia <mundo> <carpeta>' sobre una carpeta
temporal: ninguna instancia de Fran se toca.
  A1  en frio: carpeta vacia -> trae cada mod de cliente de la lista del mundo, SHA-1 igual
  A2  jar a medias: uno cortado a la mitad -> lo vuelve a bajar y queda con su SHA-1
  A3  en caliente: nada cambio -> al dia dentro de los 15 s de L1-26
Uso: python tienda/probar_aldia.py [mundo]  (por defecto conejito; sale 0 si los tres dan lo esperado)
"""
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time
import urllib.request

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
    print(f"{sum(r)} de {len(r)} casos bien")
    return 0 if all(r) else 1


if __name__ == "__main__":
    sys.exit(main())
