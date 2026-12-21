"""Lee TODO lo que eligio Fran en el lanzador de VODKA y en F10, sin fotos, en cualquier version (2026-12-21).

  python leer-vodka.py              tabla de todo, y que cambio desde la ultima lectura
  python leer-vodka.py --cambios    solo lo que cambio (opciones, valores, opciones nuevas de una version)
  python leer-vodka.py --guardar    ademas guarda esta lectura como la nueva referencia
  python leer-vodka.py --autotest

De donde sale (VODKA portatil, C:/Games/GTA VI - VODKA):
  data/7952987A/settings.ini   los graficos y opciones del juego (lo que se ve en Ajustes > Graficos y en F10). El propio
                               archivo describe cada opcion en sus comentarios: nombre, valores posibles y variable que la
                               pisa. Por eso una opcion nueva de una version futura se lee sin tocar este script.
  launcher-config.json         lo del lanzador: consola, resolucion, rayos, desbloqueo de cuadros, perfiles.
  C:/Games/_herramientas/vodka-variables.txt   los interruptores que pone el acceso (le ganan al archivo).
Las lecturas viejas quedan en C:/Games/_registros/vodka-ajustes (no van al repo: son de esta PC).
"""
import json
import re
import subprocess
import sys
import time
from pathlib import Path

V = Path("C:/Games/GTA VI - VODKA")
INI = V / "data/7952987A/settings.ini"
JSON = V / "launcher-config.json"
VARS = Path("C:/Games/_herramientas/vodka-variables.txt")
REGISTRO = Path("C:/Games/_registros/vodka-ajustes")


def leer_ini(texto):
    """[(seccion, clave, valor, nombre, valores_posibles, variable)] en el orden del archivo."""
    salida, seccion, notas = [], "", []
    for linea in texto.splitlines():
        s = linea.strip()
        if s.startswith(";"):
            notas.append(s[1:].strip())
            continue
        if s.startswith("[") and s.endswith("]"):
            seccion, notas = s[1:-1], []
            continue
        if "=" in s:
            clave, valor = (x.strip() for x in s.split("=", 1))
            nota = " ".join(notas)
            nombre = nota.split(".")[0][:60] if nota else ""
            m = re.search(r"Values?: ([^.]*)", nota)
            posibles = m.group(1).strip() if m else ""
            m = re.search(r"(LARP_[A-Z0-9_]+) wins", nota)
            salida.append((seccion, clave, valor, nombre, posibles, m.group(1) if m else ""))
            notas = []
        elif not s:
            notas = []      # un bloque termina en un renglon vacio: la opcion que no se guardo no le pasa su nombre a la siguiente
    return salida


def leer_lanzador(texto):
    conf = json.loads(texto)
    plano = {}
    for k, v in conf.get("launch", {}).items():
        plano[f"lanzador.{k}"] = json.dumps(v, ensure_ascii=False)
    for k in ("activeProfile", "language"):
        if k in conf:
            plano[f"lanzador.{k}"] = json.dumps(conf[k], ensure_ascii=False)
    for nombre, perfil in (conf.get("profiles") or {}).items():
        plano[f"perfil.{nombre}"] = json.dumps(perfil, ensure_ascii=False)[:200]
    return plano


def leer_vars(texto):
    return {l.split("=", 1)[0].strip(): l.split("=", 1)[1].strip()
            for l in texto.splitlines() if re.match(r"^LARP_[A-Z0-9_]+=", l.strip())}


def version():
    try:
        r = subprocess.run([str(V / "vodka.exe"), "--version"], capture_output=True, text=True, timeout=30)
        return (r.stdout.strip().splitlines() or ["?"])[-1]
    except Exception as e:
        return f"? ({e})"


def foto(ini_txt, json_txt, vars_txt, ver):
    opciones = leer_ini(ini_txt)
    return {
        "version": ver,
        "juego": {f"{s}.{k}": v for s, k, v, *_ in opciones},
        "detalle": {f"{s}.{k}": [n, p, e] for s, k, v, n, p, e in opciones},
        "lanzador": leer_lanzador(json_txt),
        "variables": leer_vars(vars_txt),
    }


def comparar(viejo, nuevo):
    cambios = []
    for grupo in ("juego", "lanzador", "variables"):
        a, b = viejo.get(grupo, {}), nuevo.get(grupo, {})
        for k in sorted(set(a) | set(b)):
            if k not in a:
                cambios.append((grupo, k, "(no existia)", b[k]))
            elif k not in b:
                cambios.append((grupo, k, a[k], "(ya no existe)"))
            elif a[k] != b[k]:
                cambios.append((grupo, k, a[k], b[k]))
    return cambios


def mostrar(f, solo_cambios, anterior):
    print(f"VODKA {f['version']}  ({V})")
    if anterior:
        print(f"comparado con la lectura del {anterior[0]} (version {anterior[1].get('version')})")
        cambios = comparar(anterior[1], f)
        print(f"\n== Cambios: {len(cambios)}")
        for g, k, a, b in cambios:
            print(f"  [{g}] {k}: {a} -> {b}")
    else:
        print("(primera lectura: no hay con que comparar)")
    if solo_cambios:
        return
    print("\n== Juego (settings.ini; F10 y Ajustes > Graficos). * = elegido, no de fabrica")
    for k, v in f["juego"].items():
        n, p, e = f["detalle"][k]
        marca = " " if v == "default" else "*"
        extra = f"  [{p}]" if p and v != "default" else ""
        print(f" {marca} {k:45s} {v:14s} {n}{extra}{'  (lo pisa ' + e + ')' if e and e in f['variables'] else ''}")
    print("\n== Lanzador (launcher-config.json)")
    for k, v in f["lanzador"].items():
        print(f"   {k:45s} {v}")
    print("\n== Interruptores que pone el acceso (vodka-variables.txt; le ganan a todo lo de arriba)")
    for k, v in f["variables"].items():
        print(f"   {k} = {v}")


def autotest():
    # como el real: bloques separados por renglon vacio, y uno (Resolution) sin renglon de valor
    ini = ("; Header.\n\n[picture]\n\n; Resolution. Output size.\n; Values: default, 2560x1440. LARP_RESOLUTION wins over it.\n\n"
           "; Frame-rate cap. Cap.\n; Values: default, 30, 40. LARP_FRAME_RATE wins over it.\nframe_rate = 40\n\n"
           "; Upscaler. What upscales.\n; Values: default, off, dlss. LARP_UPSCALER wins over it.\nupscaler = dlss\n")
    js = json.dumps({"launch": {"console": "series-x", "useMfgUnlocker": False}, "profiles": {}})
    a = foto(ini, js, "LARP_X=1\n", "0.9")
    assert a["juego"] == {"picture.frame_rate": "40", "picture.upscaler": "dlss"}, a["juego"]
    assert a["detalle"]["picture.frame_rate"] == ["Frame-rate cap", "default, 30, 40", "LARP_FRAME_RATE"]
    b = foto(ini.replace("frame_rate = 40", "frame_rate = 30") + "; New thing. X.\n; Values: default, on.\nnuevo = on\n",
             js.replace("series-x", "ps5-pro"), "", "1.0")
    c = comparar(a, b)
    claves = {k for _, k, _, _ in c}
    assert claves == {"picture.frame_rate", "picture.nuevo", "lanzador.console", "LARP_X"}, c
    assert comparar(a, a) == []
    print("autotest OK: lee nombre, valores y variable de cada opcion; ve un valor cambiado, una opcion nueva, "
          "un cambio del lanzador y un interruptor sacado; y nada cuando no cambio nada")


def main():
    if "--autotest" in sys.argv:
        return autotest()
    f = foto(INI.read_bytes().decode("utf-8"), JSON.read_bytes().decode("utf-8"),
             VARS.read_bytes().decode("utf-8") if VARS.exists() else "", version())
    REGISTRO.mkdir(parents=True, exist_ok=True)
    previas = sorted(REGISTRO.glob("*.json"))
    anterior = (previas[-1].stem, json.loads(previas[-1].read_text(encoding="utf-8"))) if previas else None
    mostrar(f, "--cambios" in sys.argv, anterior)
    if "--guardar" in sys.argv or not previas:
        destino = REGISTRO / time.strftime("%Y-%m-%d-%H%M%S.json")
        destino.write_text(json.dumps(f, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"\nguardada como referencia: {destino}")


main()
