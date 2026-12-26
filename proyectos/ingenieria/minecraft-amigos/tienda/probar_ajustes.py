"""Lo de esta maquina en la pestana Ajustes (L1-65 a L1-67): el programa de verdad, compilado aparte, leyendo y escribiendo una
instancia de juguete. No abre ninguna ventana. Con Minecraft abierto no corre: el programa se niega a guardar, y esta bien.

  python tienda/probar_ajustes.py
"""
import json, os, shutil, subprocess, sys, tempfile

AQUI = os.path.dirname(os.path.abspath(__file__))
d = tempfile.mkdtemp(prefix="mc-ajustes-")
mc, malos = os.path.join(d, "mc"), []
OPCIONES = 'version:3955\nlang:en_us\nrenderDistance:26\nmaxFps:120\ngamma:0.5\nresourcePacks:["fabric","file/Viejo.zip"]\nincompatibleResourcePacks:[]\nkey_key.jump:key.keyboard.space\n'


def caso(n, bien, que=""):
    print(f"[{'BIEN' if bien else 'MAL'}] {n}" + (f": {que}" if que else ""), flush=True)
    if not bien:
        malos.append(n)


def pedir(**p):
    f = os.path.join(d, "pedido.json")
    json.dump(p, open(f, "w", encoding="utf-8"))
    subprocess.run([os.path.join(d, "Minecraft.exe"), "--ajustes", mc, f], timeout=60)
    return json.load(open(os.path.join(d, "ajustes.txt"), encoding="utf-8"))


def lineas(*f):
    return open(os.path.join(mc, *f), encoding="utf-8").read().splitlines()


try:
    if "javaw.exe" in subprocess.run(["tasklist"], capture_output=True, text=True, errors="replace").stdout:
        sys.exit("NO CORRI: hay un Minecraft abierto")
    r = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", os.path.join(AQUI, "lanzador", "compilar.ps1"),
                        "-Salida", os.path.join(d, "Minecraft.exe")], capture_output=True, text=True, errors="replace")
    assert r.returncode == 0, r.stdout[-600:]
    os.makedirs(mc)
    r = pedir(que="leer")
    caso("A1 una instancia que nunca se abrio: lo dice", not r["ok"] and "JUGAR una vez" in r["motivo"], r.get("motivo"))
    for c in ("shaderpacks", "resourcepacks", "config"):
        os.makedirs(os.path.join(mc, c))
    for f in (("shaderpacks", "Photon ñ.zip"), ("shaderpacks", "BSL.zip"), ("resourcepacks", "Viejo.zip"), ("resourcepacks", "Nuevo.zip")):
        open(os.path.join(mc, *f), "w").close()
    open(os.path.join(mc, "options.txt"), "w", encoding="utf-8").write(OPCIONES)
    open(os.path.join(mc, "config", "iris.properties"), "w").write("#Iris\nmaxShadowRenderDistance=32\nenableShaders=true\nshaderPack=BSL.zip\n")
    r = pedir(que="leer")
    caso("A2 lee lo que hay", r["ok"] and r["opciones"] == {"lang": "en_us", "renderDistance": "26", "maxFps": "120", "gamma": "0.5"} and r["shader"] == "BSL.zip"
         and r["texturas"] == [{"archivo": "Nuevo.zip", "si": False}, {"archivo": "Viejo.zip", "si": True}] and r["skins"] is None, json.dumps(r, ensure_ascii=False)[:160])
    r = pedir(que="guardar", opciones={"lang": "es_ar", "renderDistance": "12", "soundCategory_music": "0.35"}, shader="Photon ñ.zip", texturas=["Nuevo.zip"])
    quiero = OPCIONES.replace("en_us", "es_ar").replace("renderDistance:26", "renderDistance:12").replace('"file/Viejo.zip"', '"file/Nuevo.zip"').splitlines() + ["soundCategory_music:0.35"]
    caso("A3 guarda lo pedido y no toca ninguna otra linea", r["ok"] and lineas("options.txt") == quiero, "" if lineas("options.txt") == quiero else str(lineas("options.txt")))
    caso("A4 el shader, escrito como lo lee Java, y el programa lo vuelve a leer", lineas("config", "iris.properties") == ["#Iris", "maxShadowRenderDistance=32", "enableShaders=true", "shaderPack=Photon \\u00f1.zip"]
         and pedir(que="leer")["shader"] == "Photon ñ.zip", str(lineas("config", "iris.properties")[-1:]))
    caso("A5 quedo la copia de antes", lineas("options.txt.antes-ajustes") == OPCIONES.splitlines())
    # la ultima de la lista es la que queda arriba en el juego (PackSelectionModel la da vuelta): los agregados van arriba de lo que agregan
    pedir(que="guardar", texturas=["Viejo.zip", "Nuevo.zip"])
    fila = next(l for l in lineas("options.txt") if l.startswith("resourcePacks:"))
    caso("A8 las texturas quedan en el orden pedido aunque una ya estuviera prendida", fila == 'resourcePacks:["fabric","file/Viejo.zip","file/Nuevo.zip"]', fila)
    r = pedir(que="guardar", shader="")
    caso("A6 sin shader: se apaga y recuerda cual era", r["ok"] and lineas("config", "iris.properties")[2:] == ["enableShaders=false", "shaderPack=Photon \\u00f1.zip"])
    antes = lineas("options.txt")
    for que, p in (("un valor que no va", {"opciones": {"renderDistance": "99"}}), ("una opcion que no es de aca", {"opciones": {"key_key.jump": "x"}}),
                   ("un renglon colado", {"opciones": {"lang": "es_ar\nfov:9"}}), ("un shader que no esta", {"shader": "..\\\\otro.zip"})):
        r = pedir(que="guardar", **p)
        caso(f"A7 {que}: rechazado y nada cambia", not r["ok"] and lineas("options.txt") == antes, r.get("motivo"))
finally:
    shutil.rmtree(d, ignore_errors=True)
print("TODO BIEN" if not malos else f"{len(malos)} MAL")
sys.exit(1 if malos else 0)
