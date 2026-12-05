"""El Doctor v1 (docs/16 §5.5): de un log que fallo, el mod que lo causo y por que, en castellano.

Lee logs de server (latest.log, server-prendido-por-la-casa.log, crash-reports) y de cliente (latest.log, debug.log).
Del mas seguro al menos:
  1. NeoForge: '-- Mod loading issue for: X --' con su 'Failure message'
  2. dependencia que falta: 'Mod X requires Y' y "Mod ID: 'Y', Requested by: 'X'"
  3. 'Mixin apply for mod X failed' y 'Suspected Mod(s): ... (X)' del informe del cuelgue
  4. una excepcion ('Caught exception during event', ClassCastException...): los mods de los marcos 'modid@version'
     del stack y, con la carpeta de mods, los jars que traen los paquetes que nombra (asi sale aunque el log no lo diga)
Uso: python tienda/doctor.py <log> [--mods <carpeta de jars>]  |  la Casa: GET /api/doctor/<mundo>
"""
import os
import re
import sys
import zipfile

NO_MOD = ("net.minecraft.", "net.neoforged.", "java.", "javax.", "jdk.", "sun.", "com.mojang.", "org.spongepowered.",
          "cpw.mods.", "com.google.", "io.netty.", "it.unimi.", "org.apache.", "com.llamalad7.", "net.fabricmc.",
          "org.objectweb.", "org.slf4j.", "com.sun.", "org.lwjgl.", "net.minecraftforge.", "org.jetbrains.")
NO_MODID = {"minecraft", "neoforge", "fml", "java.base", "mixinextras", "forge"}
FALLA = ("Caught exception during event", "Failed to start the minecraft server", "Crash report saved",
         "---- Minecraft Crash Report ----", "/FATAL]", "Game crashed")
EXCEPCION = re.compile(r"(Caught exception during event[^\r\n]*|[\w.$]+(?:Exception|Error)\b[^\r\n]*)")
CLASE = re.compile(r"\b((?:[a-z_][\w]*\.){2,}[a-z_][\w]*)\.[A-Z][\w$]*")


def diagnosticar(texto, mods=None):
    """[(mod, motivo)] del mas seguro al menos; [] si no hay nada que nombrar (un log sano)."""
    r = []

    def sumar(mod, motivo):
        if mod and mod not in NO_MODID and all(m != mod for m, _ in r):
            r.append((mod, motivo))

    for m in re.finditer(r"-- Mod loading issue for: (\S+) --.*?Failure message: ([^\r\n]+)", texto, re.S):
        sumar(m.group(1), m.group(2).strip())
    for m in re.finditer(r"\bMod (\S+) requires (\S+)", texto):
        sumar(m.group(1), f"le falta el mod {m.group(2)} (una dependencia)")
    for m in re.finditer(r"Mod ID: '([^']+)', Requested by: '([^']+)'", texto):
        sumar(m.group(2), f"le falta el mod {m.group(1)} (una dependencia)")
    for m in re.finditer(r"Mixin apply for mod (\S+) failed", texto):
        sumar(m.group(1), "un mixin del mod fallo al aplicarse")
    for m in re.finditer(r"Suspected Mods?: ([^\r\n]+)", texto):
        for _, modid in re.findall(r"([^,()]+?) \(([\w\-]+)\)", m.group(1)):
            sumar(modid, "el informe del cuelgue lo da como sospechoso")
    if r:
        return r
    # un log sano tambien trae excepciones (advertencias): el paso 4 solo mira desde la primera marca de falla de verdad
    marcas = [texto.find(x) for x in FALLA if x in texto]
    if not marcas:
        return []
    e = EXCEPCION.search(texto, max(0, min(marcas) - 200))
    if not e:
        return []
    tramo = texto[e.start():e.start() + 6000]
    exc = e.group(1).strip()[:200]
    for modid in re.findall(r"\bat [\w\-]+/([a-z0-9_\-]+)@", tramo):
        sumar(modid, f"aparece en el error: {exc}")
    if mods and os.path.isdir(mods):
        paquetes = []
        for p in CLASE.findall(tramo):
            if not p.startswith(NO_MOD) and p not in paquetes:
                paquetes.append(p)
        for jar, pkgs in _jars_con(mods, paquetes[:12]).items():
            sumar(jar, f"trae {', '.join(pkgs)}, que aparece en el error: {exc}")
    return r


def _jars_con(carpeta, paquetes):
    """{jar: [paquetes que trae]}; un paquete se busca tambien por sus prefijos de 3 partes (el raiz del mod)."""
    rutas = {p: {p.replace(".", "/") + "/", ".".join(p.split(".")[:3]).replace(".", "/") + "/"} for p in paquetes}
    out = {}
    for f in sorted(os.listdir(carpeta)):
        if not f.endswith(".jar"):
            continue
        try:
            nombres = zipfile.ZipFile(os.path.join(carpeta, f)).namelist()
        except (OSError, zipfile.BadZipFile):
            continue
        for p, prefijos in rutas.items():
            if any(n.startswith(tuple(prefijos)) for n in nombres):
                out.setdefault(f, []).append(p)
    return out


def leer(ruta):
    try:
        return open(ruta, encoding="utf-8", errors="replace").read()
    except OSError:
        return ""


def de_mundo(mid):
    """Para la Casa: el diagnostico del server de un mundo (su log de la Casa, su latest.log y el ultimo crash report)."""
    import mundos as M
    m = M.uno(mid)
    d = M.carpeta(m)
    texto = "\n".join(leer(os.path.join(d, f)) for f in ("server-prendido-por-la-casa.log", os.path.join("logs", "latest.log")))
    cr = os.path.join(d, "crash-reports")
    if os.path.isdir(cr):
        ult = sorted((os.path.join(cr, f) for f in os.listdir(cr)), key=os.path.getmtime)[-1:]
        texto += "\n" + "\n".join(leer(f) for f in ult)
    dx = diagnosticar(texto, os.path.join(d, "mods"))
    return {"mundo": mid, "diagnostico": [{"mod": a, "motivo": b} for a, b in dx],
            "resumen": (f"el mod {dx[0][0]}: {dx[0][1]}" if dx else "no encuentro un mod en el log: mandalo a la sesion")}


if __name__ == "__main__":
    a = sys.argv[1:]
    mods = a[a.index("--mods") + 1] if "--mods" in a else None
    dx = diagnosticar(leer(a[0]), mods)
    for mod, motivo in dx:
        print(f"{mod}: {motivo}")
    if not dx:
        print("no encuentro un mod en el log")
    sys.exit(1 if dx else 0)
