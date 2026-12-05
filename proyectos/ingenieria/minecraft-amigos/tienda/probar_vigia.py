"""El Doctor del cliente, del lado del programa (docs/16 §5.5: 'cliente que revienta: el Doctor nombra el mod'; V2).

Compila Lanzador.cs a una copia aparte (no publica) y corre 'Minecraft.exe --vigia <mundo> <.minecraft> <seg>', que mira
la carpeta como despues de abrir el juego y escribe vigia.txt ('REVENTO | <lo que dijo la Casa>' o 'NADA'). Se simula
lo que hace Minecraft en disco: rota el debug.log al arrancar y escribe el error. Cruza HTTP contra la Casa viva.
  V1  partida que revienta: debug.log rotado y despues el error con una clase real de Galosphere -> el jar de Galosphere
  V2  control: el debug.log VIEJO trae un error de otra partida y no se rota -> NADA (no culpa por lo de ayer)
  V3  crash report nuevo con 'Suspected Mods: Galosphere (galosphere)' -> galosphere
  V4  control: debug.log rotado y sano -> NADA
No corre con un juego abierto (javaw): el vigia lo usa para saber si revento. Uso: python tienda/probar_vigia.py
"""
import json
import os
import subprocess
import sys
import tempfile
import time
import zipfile

AQUI = os.path.dirname(os.path.abspath(__file__))
T = r"C:\Users\frans\MinecraftServer\tienda"
MUNDO = "apretundo"


def compilar(d):
    exe = os.path.join(d, "Minecraft.exe")
    r = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                        os.path.join(AQUI, "lanzador", "compilar.ps1"), "-Salida", exe], capture_output=True, text=True)
    if r.returncode or not os.path.exists(exe):
        raise RuntimeError("no compila: " + (r.stdout + r.stderr)[-600:])
    return exe


def escribir(ruta, texto, modo="w"):
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    with open(ruta, modo, encoding="utf-8", newline="") as f:
        f.write(texto)


def clase_galosphere():
    pack = json.load(open(os.path.join(T, "publicado", f"mundo-{MUNDO}.json"), encoding="utf-8"))
    galo = next(e["archivo"] for e in pack["mods"] if e["archivo"].lower().startswith("galosphere"))
    with zipfile.ZipFile(os.path.join(T, "cache", galo)) as z:
        cls = next(n[:-6].replace("/", ".") for n in z.namelist()
                   if n.endswith(".class") and n.count("/") >= 4 and "$" not in n and not n.startswith(("net/minecraft", "META-INF")))
    return galo, cls


def vigia(exe, mc, seg, simular):
    """corre el vigia y, mientras mira, 'simular(mc)' hace en disco lo que haria el juego"""
    sal = os.path.join(os.path.dirname(exe), "vigia.txt")
    if os.path.exists(sal):
        os.remove(sal)
    t0 = time.time()
    p = subprocess.Popen([exe, "--vigia", MUNDO, mc, str(seg)])
    simular(mc)
    p.wait(timeout=seg + 90)
    return open(sal, encoding="utf-8").read().strip() if os.path.exists(sal) else "SIN vigia.txt", time.time() - t0


def caso(nombre, out, bien, seg):
    print(f"[{'BIEN' if bien else 'MAL'}] {nombre} ({seg:.0f} s): {out[:200]}")
    return bien


def linea(t, nivel, txt):
    return f"[{t}] [Render thread/{nivel}] [ne.ne.bu.EventBus/EVENTBUS]: {txt}\n"


def main():
    if subprocess.run(["tasklist", "/FI", "IMAGENAME eq javaw.exe", "/NH"], capture_output=True, text=True).stdout.count("javaw.exe"):
        print("[NO CORRE] hay un juego abierto (javaw): el vigia lo usa para saber si revento")
        return 2
    galo, cls = clase_galosphere()
    viejo = linea("04Dec2026 21:10:00.001", "INFO", "otra partida") + linea("04Dec2026 21:12:00.000", "ERROR",
             "Caught exception during event net.neoforged.neoforge.client.event.EntityRenderersEvent$AddLayers") + \
        f"java.lang.ClassCastException: class {cls} cannot be cast to class net.minecraft.client.model.EntityModel\n"
    error = linea("05Dec2026 22:01:22.000", "ERROR", "Caught exception during event "
                  "net.neoforged.neoforge.client.event.EntityRenderersEvent$AddLayers") + \
        f"java.lang.ClassCastException: class {cls} cannot be cast to class net.minecraft.client.model.EntityModel\n"
    r = []
    with tempfile.TemporaryDirectory(prefix="mc-vigia-") as d:
        exe = compilar(d)

        def rotar(mc, sano=True):
            time.sleep(2)
            dbg = os.path.join(mc, "logs", "debug.log")
            if os.path.exists(dbg):
                os.replace(dbg, os.path.join(mc, "logs", "debug-1.log"))
            escribir(dbg, linea("05Dec2026 22:00:00.001", "INFO", "ModLauncher running: args [...]") +
                     linea("05Dec2026 22:00:30.000", "INFO", "Loading 214 mods"))

        def revienta(mc):
            rotar(mc)
            time.sleep(2)
            escribir(os.path.join(mc, "logs", "debug.log"), error, "a")

        mc = os.path.join(d, "v1")
        escribir(os.path.join(mc, "logs", "debug.log"), viejo)
        out, seg = vigia(exe, mc, 40, revienta)
        r.append(caso("V1 revienta despues de rotar", out, out.startswith("REVENTO") and galo in out, seg))

        mc = os.path.join(d, "v2")
        escribir(os.path.join(mc, "logs", "debug.log"), viejo)
        out, seg = vigia(exe, mc, 8, lambda mc: None)
        r.append(caso("V2 control: el error es de la partida de ayer", out, out == "NADA", seg))

        def crash(mc):
            time.sleep(2)
            escribir(os.path.join(mc, "crash-reports", "crash-2026-12-05_22.01.30-client.txt"),
                     "---- Minecraft Crash Report ----\n// Oops.\n\nTime: 2026-12-05 22:01:30\nDescription: Rendering entity in world\n\n"
                     f"java.lang.NullPointerException: Cannot invoke \"Object.hashCode()\"\n\tat {cls}.render({cls.rsplit('.', 1)[-1]}.java:41)\n\n"
                     "-- Head --\nThread: Render thread\nSuspected Mods: Galosphere (galosphere)\n")

        mc = os.path.join(d, "v3")
        escribir(os.path.join(mc, "logs", "debug.log"), viejo)
        out, seg = vigia(exe, mc, 40, crash)
        r.append(caso("V3 crash report nuevo", out, out.startswith("REVENTO | el mod galosphere: el informe del cuelgue"), seg))

        mc = os.path.join(d, "v4")
        escribir(os.path.join(mc, "logs", "debug.log"), viejo)
        out, seg = vigia(exe, mc, 8, rotar)
        r.append(caso("V4 control: rotado y sano", out, out == "NADA", seg))
    print(f"{sum(r)} de {len(r)} casos bien")
    return 0 if all(r) else 1


if __name__ == "__main__":
    sys.exit(main())
