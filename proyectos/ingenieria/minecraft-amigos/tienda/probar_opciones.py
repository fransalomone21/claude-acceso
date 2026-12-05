"""Prueba de options.txt despues de sincronizar.ps1 (rojo 2 de V1, docs/17 3b; L1-03, L1-26).

Corre el sincronizar.ps1 REAL (proceso de PowerShell 5.1, archivo, pack por file://) sobre una instancia de juguete en
una carpeta temporal y mira la linea resourcePacks de options.txt: el juego la lee solo si es una lista de strings.

  C1  control: lista sana + un pack de texturas nuevo -> sigue de strings y suma "file/<pack>"
  C2  reparacion: una linea que ya quedo rota ({"value":[...],"Count":n}) -> queda aplanada a strings
  S1  sabotaje: el sincronizar.ps1 de antes del arreglo (commit 940e17b) -> ROJO por "elemento no string"

Cada caso dice que llego (si el bloque de texturas corrio) y que linea quedo. Sale 0 solo si los tres dan lo esperado.
Uso: python tienda/probar_opciones.py
"""
import hashlib
import json
import os
import pathlib
import subprocess
import sys
import tempfile

AQUI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(AQUI, "..", "..", "..", ".."))
REL = "proyectos/ingenieria/minecraft-amigos/tienda/sincronizar.ps1"
ANTES_DEL_ARREGLO = "940e17b"
PACK = "texturas-prueba.zip"


def juzgar(linea):
    """(veredicto, motivo, lista) de la linea resourcePacks como la leeria el juego."""
    if not linea.startswith("resourcePacks:"):
        return "rojo", "no hay linea resourcePacks", None
    try:
        lst = json.loads(linea[len("resourcePacks:"):])
    except ValueError as e:
        return "rojo", f"no es JSON: {e}", None
    if not isinstance(lst, list):
        return "rojo", "no es una lista", lst
    malos = [x for x in lst if not isinstance(x, str)]
    if malos:
        return "rojo", f"elemento no string: {json.dumps(malos[0])}", lst
    return "verde", "lista de strings", lst


def correr(script, linea_inicial, tmp):
    inst = os.path.join(tmp, "inst", ".minecraft")
    os.makedirs(os.path.join(inst, "mods"))
    with open(os.path.join(inst, "options.txt"), "w", encoding="utf-8") as f:
        f.write("version:3955\n" + linea_inicial + "\nincompatibleResourcePacks:[]\nlang:es_es\n")
    pack = os.path.join(tmp, "pack")
    os.makedirs(pack)
    datos = b"PK-prueba-de-options " + os.urandom(16)
    open(os.path.join(pack, PACK), "wb").write(datos)
    lista = {"nombre": "prueba options", "publicado": "hoy",
             "mods": [{"archivo": PACK, "sha1": hashlib.sha1(datos).hexdigest(), "tipo": "resourcepack",
                       "url": PACK, "lado": "cliente"}]}
    with open(os.path.join(pack, "lista.json"), "w", encoding="utf-8") as f:
        json.dump(lista, f)
    p = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", script,
                        "-Pack", pathlib.Path(pack, "lista.json").as_uri(), "-Mods", os.path.join(inst, "mods")],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
    llego = os.path.exists(os.path.join(inst, "tienda-texturas-prendidas.txt"))
    lineas = open(os.path.join(inst, "options.txt"), encoding="utf-8-sig").read().splitlines()
    rp = next((l for l in lineas if l.startswith("resourcePacks:")), "")
    return llego, rp, p.returncode, (p.stdout + p.stderr).strip().splitlines()[-1:] or [""]


def caso(nombre, script, linea, esperado, motivo_esperado, lista_esperada=None):
    with tempfile.TemporaryDirectory(prefix="mc-opciones-") as tmp:
        llego, rp, rc, ultima = correr(script, linea, tmp)
    v, motivo, lst = juzgar(rp)
    bien = llego and v == esperado and motivo_esperado in motivo and (lista_esperada is None or lst == lista_esperada)
    print(f"[{'BIEN' if bien else 'MAL'}] {nombre}: {v} ({motivo}); llego al bloque de texturas: "
          f"{'si' if llego else 'NO'}; exit {rc}; quedo {rp}")
    if not llego:
        print(f"       la salida de sincronizar: {ultima[0]}")
    return bien


def main():
    actual = os.path.join(AQUI, "sincronizar.ps1")
    try:
        viejo = subprocess.run(["git", "-C", REPO, "show", f"{ANTES_DEL_ARREGLO}:{REL}"], capture_output=True,
                               check=True).stdout
    except (OSError, subprocess.CalledProcessError) as e:
        print(f"[REVENTO] no se pudo traer el sincronizar.ps1 de {ANTES_DEL_ARREGLO}: {e}")
        return 2
    with tempfile.TemporaryDirectory(prefix="mc-opciones-viejo-") as d:
        mutante = os.path.join(d, "sincronizar.ps1")
        open(mutante, "wb").write(viejo)
        r = [
            caso("C1 control (lista sana)", actual, 'resourcePacks:["vanilla","fabric"]', "verde", "strings",
                 ["vanilla", "fabric", "file/" + PACK]),
            caso("C2 reparacion (linea ya rota)", actual, 'resourcePacks:[{"value":["vanilla","fabric"],"Count":2}]',
                 "verde", "strings", ["vanilla", "fabric", "file/" + PACK]),
            caso(f"S1 sabotaje (sincronizar de {ANTES_DEL_ARREGLO})", mutante, 'resourcePacks:["vanilla","fabric"]',
                 "rojo", "elemento no string"),
        ]
    print(f"{sum(r)} de {len(r)} casos bien")
    return 0 if all(r) else 1


if __name__ == "__main__":
    sys.exit(main())
