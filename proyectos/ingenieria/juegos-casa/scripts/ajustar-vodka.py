"""Ajustes de VODKA para la PC de Fran (RTX 3090, 5700G, 16 GB, 1440p): imagen limpia primero.

  python ajustar-vodka.py            muestra que cambiaria
  python ajustar-vodka.py aplicar    lo escribe (con el juego y el lanzador cerrados)

Por que cada valor: docs/gta-vi-comunidad.md, seccion 4. Respaldo previo:
C:/Games/_respaldos/vodka-config-2026-12-15-pre075 (volver atras = copiar los dos archivos de ahi).
"""
import json
import subprocess
import sys
from pathlib import Path

V = Path("C:/Games/GTA VI - VODKA")
INI = V / "data/7952987A/settings.ini"
JSON = V / "launcher-config.json"

# clave: (seccion, valor)
AJUSTES = {
    "frame_rate": ("picture", "60"),
    "upscaler": ("picture", "dlss"),
    "upscaler_mode": ("picture", "quality"),
    "upscaler_sharpening": ("picture", "0.2"),
    "frame_generation": ("picture", "off"),
    "frame_generator": ("picture", "default"),
    "ray_reconstruction": ("picture", "off"),
    "neural_rendering": ("picture", "off"),
    "reflex": ("picture", "on"),
    "motion_blur": ("picture", "off"),
    "texture_detail": ("picture", "full"),
    "directional_shadow_quality": ("untested", "high"),
    "desired_fps": ("untested", "default"),
    "texture_quality": ("untested", "default"),
}
LANZADOR = {"useMfgUnlocker": False}


def ajustar_ini(texto):
    lineas = texto.split("\n")
    seccion, donde, fin = None, {}, {}
    for i, l in enumerate(lineas):
        s = l.strip()
        if s.startswith("[") and s.endswith("]"):
            seccion = s[1:-1]
            fin[seccion] = i
        elif s and not s.startswith(";") and "=" in s:
            k = s.split("=", 1)[0].strip()
            if (seccion, k) in donde:
                raise SystemExit(f"clave repetida en el archivo: {k}")
            donde[(seccion, k)] = i
            fin[seccion] = i
    cambios, nuevas = [], {}
    for k, (sec, val) in AJUSTES.items():
        if sec not in fin:
            raise SystemExit(f"falta la seccion [{sec}]: el formato cambio")
        i = donde.get((sec, k))
        if i is None:
            cambios.append((k, "(no estaba)", val))
            nuevas.setdefault(sec, []).append(f"{k} = {val}")
        else:
            viejo = lineas[i].split("=", 1)[1].strip()
            if viejo != val:
                cambios.append((k, viejo, val))
                lineas[i] = f"{k} = {val}" + ("\r" if lineas[i].endswith("\r") else "")
    for sec in sorted(nuevas, key=lambda s: -fin[s]):
        cr = "\r" if lineas[fin[sec]].endswith("\r") else ""
        lineas[fin[sec] + 1:fin[sec] + 1] = [n + cr for n in nuevas[sec]]
    return "\n".join(lineas), cambios


def main():
    aplicar = sys.argv[1:] == ["aplicar"]
    crudo = INI.read_bytes().decode("utf-8")
    nuevo, cambios = ajustar_ini(crudo)
    conf_crudo = JSON.read_bytes().decode("utf-8")
    conf = json.loads(conf_crudo)
    for k, v in LANZADOR.items():
        if conf["launch"].get(k) != v:
            cambios.append((f"lanzador: {k}", conf["launch"].get(k), v))
            conf["launch"][k] = v
    for k, a, b in cambios:
        print(f"  {k}: {a} -> {b}")
    print(f"{len(cambios)} cambio(s)")
    if not aplicar or not cambios:
        return
    abiertos = subprocess.run(["tasklist"], capture_output=True, text=True, errors="replace").stdout.lower()
    if "vodka.exe" in abiertos or "vodka-launcher.exe" in abiertos:
        raise SystemExit("NO se aplico: el juego o el lanzador estan abiertos y pisarian el archivo")
    INI.write_bytes(nuevo.encode("utf-8"))
    JSON.write_bytes(json.dumps(conf, indent=2, ensure_ascii=False).encode("utf-8"))
    otra, resto = ajustar_ini(INI.read_bytes().decode("utf-8"))
    print("releido: " + ("OK, todo quedo escrito" if not resto else f"MAL, faltan {resto}"))


main()
