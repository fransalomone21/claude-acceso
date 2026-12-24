"""Aparta del Flashpoint los juegos que salieron de la lista de Friv, sin borrarlos (R-02), y sabe volver atras.

  retirar  <antes.json> <ahora.json> <carpeta>   mueve a <carpeta> los archivos de los juegos que estan en <antes> y no
                                                 en <ahora>, desmarca su paquete en la base y anota planilla.json
  deshacer <carpeta>                             devuelve cada archivo a su lugar y lo vuelve a marcar en la base
  medir    <carpeta>                             cuantos archivos y cuanto pesa lo apartado (no escribe nada)

Mover es un rename en el mismo disco: tarda segundos y no libera espacio hasta que Fran diga de vaciar la carpeta.
Un .swf 'legacy' que tambien usa un juego que se queda no se mueve. Con Flashpoint abierto no corre (la base esta tomada).
"""
import importlib.util, json, os, shutil, subprocess, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("era_flash", os.path.join(AQUI, "era-flash.py"))
ef = importlib.util.module_from_spec(_s)
_s.loader.exec_module(ef)
ICONOS = os.environ.get("FRIV_ICONOS", r"C:\Games\_indice\iconos")


def abierto():
    t = subprocess.run(["tasklist", "/fo", "csv", "/nh"], capture_output=True, text=True, errors="replace").stdout.lower()
    return [p for p in ("flashpoint.exe", "flashpointnavigator.exe", "clifp.exe", "clifp-c.exe", "flashplayer") if p in t]


def archivos(db, j):
    """[(que es, ruta)] de lo que ese juego tiene en el disco."""
    tipo, x = ef.estado(db, j["id"])
    r = []
    if tipo == "paquete":
        r.append(("paquete", os.path.join(ef.FP, "Data", "Games", ef.nombre_zip(x))))
    elif tipo == "legacy" and "?" not in os.path.basename(ef.ruta_legacy(x)) and '"' not in x:
        r.append(("legacy", ef.ruta_legacy(x)))
    r.append(("icono", os.path.join(ICONOS, f"fp-{j['id']}.ico")))
    return [(q, p) for q, p in r if os.path.isfile(p)]


def marcar(db, gid, en_disco, nombre):
    d = db.execute("select activeDataId from game where id=?", (gid,)).fetchone()[0]
    db.execute("update game_data set presentOnDisk=?, path=? where id=?", (int(en_disco), nombre if en_disco else "", d))
    db.execute("update game set activeDataOnDisk=? where id=?", (int(en_disco), gid))


def main():
    modo = sys.argv[1] if len(sys.argv) > 1 else ""
    if modo in ("retirar", "deshacer") and abierto():
        sys.exit(f"Hay un juego de Flashpoint abierto ({', '.join(abierto())}): cerrarlo y volver a correr.")
    if modo == "retirar":
        antes, ahora = (json.load(open(p, encoding="utf-8"))["juegos"] for p in sys.argv[2:4])
        dest = os.path.abspath(sys.argv[4])
        plan = os.path.join(dest, "planilla.json")
        if os.path.exists(plan):
            sys.exit("Esa carpeta ya tiene una planilla: usar otra, o deshacer primero.")
        db = ef.base()
        quedan = {j["id"] for j in ahora}
        usados = {os.path.normcase(p) for j in ahora for _, p in archivos(db, j)}
        filas, vistos = [], set()
        for j in antes:
            if j["id"] in quedan or j["id"] in vistos:
                continue
            vistos.add(j["id"])
            for que, p in archivos(db, j):
                if os.path.normcase(p) in usados:
                    continue
                usados.add(os.path.normcase(p))
                rel = os.path.relpath(p, ef.FP) if que != "icono" else os.path.join("iconos", os.path.basename(p))
                filas.append({"id": j["id"], "nombre": j["nombre"], "grupo": j["grupo"], "que": que, "origen": p,
                              "destino": os.path.join(dest, rel), "bytes": os.path.getsize(p),
                              "marcado": que == "paquete" and ef.presente(*ef.estado(db, j["id"]))[0]})
        os.makedirs(dest, exist_ok=True)
        # la planilla se escribe ANTES de mover: si se corta a la mitad, deshacer sabe donde va cada cosa
        json.dump({"retirados": len(vistos), "filas": filas}, open(plan, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
        for f in filas:
            os.makedirs(os.path.dirname(f["destino"]), exist_ok=True)
            shutil.move(f["origen"], f["destino"])
            if f["que"] == "paquete":
                marcar(db, f["id"], False, "")
        db.commit()
        print(f"retirados: {len(vistos)} juegos, {len(filas)} archivos, {sum(f['bytes'] for f in filas) / 1e9:.2f} GB -> {dest}")
    elif modo in ("deshacer", "medir"):
        dest = os.path.abspath(sys.argv[2])
        filas = json.load(open(os.path.join(dest, "planilla.json"), encoding="utf-8"))["filas"]
        if modo == "medir":
            ok = [f for f in filas if os.path.isfile(f["destino"]) and os.path.getsize(f["destino"]) == f["bytes"]]
            print(f"{len(ok)} de {len(filas)} archivos apartados, {sum(f['bytes'] for f in ok) / 1e9:.2f} GB")
            sys.exit(0 if len(ok) == len(filas) else 1)
        db = ef.base()
        n = 0
        for f in filas:
            if not os.path.isfile(f["destino"]) or os.path.exists(f["origen"]):
                continue
            os.makedirs(os.path.dirname(f["origen"]), exist_ok=True)
            shutil.move(f["destino"], f["origen"])
            if f["marcado"]:
                marcar(db, f["id"], True, os.path.basename(f["origen"]))
            n += 1
        db.commit()
        os.replace(os.path.join(dest, "planilla.json"), os.path.join(dest, "planilla.deshecha.json"))
        print(f"devueltos: {n} de {len(filas)} archivos")
    else:
        print(__doc__)
        sys.exit(2)


if __name__ == "__main__":
    main()
