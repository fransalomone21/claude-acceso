"""Ajustes de VODKA para la PC de Fran (RTX 3090, 5700G, 16 GB, 1440p): la placa da imagen, el procesador se alivia.

  python ajustar-vodka.py            muestra que cambiaria
  python ajustar-vodka.py aplicar    lo escribe (con el juego y el lanzador cerrados)
  python ajustar-vodka.py aplicar note <carpeta>   los de la notebook (RTX 4060 de 8 GB), sobre una copia

Por que cada valor: docs/gta-vi-comunidad.md, secciones 4 y 6. Respaldo previo:
C:/Games/_respaldos/vodka-config-2026-12-17-077 (volver atras = copiar los dos archivos de ahi).
"""
import json
import subprocess
import sys
from pathlib import Path

V = Path("C:/Games/GTA VI - VODKA")
INI = V / "data/7952987A/settings.ini"
JSON = V / "launcher-config.json"

# clave: (seccion, valor)
# Medido el 15 y 16/12 en la ciudad: 28 FPS con el procesador al 94 % y la placa al 72-78 %; cada mil dibujos cuestan
# 2,4 ms y bajar el DLSS no sumo nada. Por eso: DLSS Calidad, y menos dibujos (distancia, gente, trafico).
AJUSTES = {
    "frame_rate": ("picture", "40"),
    "draw_scale": ("picture", "80%"),
    "crowd_density": ("picture", "75%"),
    "traffic_density": ("picture", "65%"),
    "upscaler": ("picture", "dlss"),
    "upscaler_mode": ("picture", "quality"),
    "upscaler_sharpening": ("picture", "0.2"),
    "frame_generation": ("picture", "off"),
    "frame_generator": ("picture", "default"),
    # 2026-12-21, 0.9.0-rc.4: la placa tiene ~25 % libre con el procesador al tope, asi que la gasta la reconstruccion de rayos
    # (reflejos y luz mas limpios, sin costo de procesador). Si F9 muestra la placa arriba del 95 % y menos de 30 FPS, va "off".
    "ray_reconstruction": ("picture", "on"),
    "neural_rendering": ("picture", "off"),
    "reflex": ("picture", "boost"),
    "motion_blur": ("picture", "off"),
    "texture_detail": ("picture", "full"),
    "directional_shadow_quality": ("untested", "high"),
    "desired_fps": ("untested", "default"),
    "texture_quality": ("untested", "default"),
}
LANZADOR = {"useMfgUnlocker": False}

# La notebook: con esa placa otros sacan unos 20 FPS reales, asi que va Series S, 1080p y el cuadro generado de
# fabrica de la serie 40 (sin desbloqueo). Se apaga con F10 si deja estelas.
AJUSTES_NOTE = {
    **AJUSTES,
    "frame_rate": ("picture", "30"),
    "draw_scale": ("picture", "default"),      # sin medir en la note
    "crowd_density": ("picture", "default"),
    "traffic_density": ("picture", "default"),
    "frame_generation": ("picture", "2x"),
    "frame_generator": ("picture", "dlss"),
    "directional_shadow_quality": ("untested", "default"),
}
LANZADOR_NOTE = {"useMfgUnlocker": False, "console": "series-s", "resolution": "1920x1080"}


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
    global AJUSTES, LANZADOR, INI, JSON
    aplicar = sys.argv[1:2] == ["aplicar"]
    if sys.argv[2:3] == ["note"]:
        raiz = Path(sys.argv[3])      # sin carpeta revienta: los valores de la note nunca van al juego de la PC
        if raiz.resolve() == V.resolve():
            raise SystemExit("esa carpeta es el VODKA de esta PC")
        AJUSTES, LANZADOR = AJUSTES_NOTE, LANZADOR_NOTE
        INI, JSON = raiz / "data/7952987A/settings.ini", raiz / "launcher-config.json"
    elif sys.argv[2:]:
        raise SystemExit(__doc__)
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
