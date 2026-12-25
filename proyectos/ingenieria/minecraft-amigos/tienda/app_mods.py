"""La pestana Mods, del lado de la Casa (docs/28 §4 y §5, docs/30 §9; L1-07, L1-09, L1-39, L1-40, L1-42). La engancha app.py (PARTES).

  mods    todas las cartas con lo que aportan, las combinaciones y con que se dibujan las barras; y las que tiene ese mundo
  ficha   ?carta=<id>: que trae, como se empieza y que le hace a ESE mundo (fichas.py)
Probar y poner en el mundo, y crear uno, es /api/armar, como siempre. Buscar en Modrinth y «Traer» todavia no estan (buscar, traer).
"""
import app, fichas as F, mundos as M, relevo as R

LIBRES = ()


def get(m, que, q):
    if not R.publica():
        raise M.Error("Los mods se ven con la notebook prendida.")
    if que == "mods":
        return mods(m)
    if que == "ficha":
        return ficha(m, q.get("carta"))
    raise M.Error("Esto todavía no está.")


def post(mid, que, p, log):
    raise M.Error("Esto todavía no está.")


def _tiene(m):
    return app._cartas(m)[2] if m else []


def mods(m):
    import armar as A, aspectos as S, tienda
    cat, cur = A.cargar()
    tabla, c = S.cargar()[0], tienda.catalogo()
    de = {x["id"]: x for x in cur["cartas"]}
    cartas = {}
    for x in c["cartas"]:
        a = S.de_carta(de[x["id"]], tabla, cat["proyectos"])
        cartas[x["id"]] = dict({k: x[k] for k in ("nombre", "familia", "sub", "desc", "fotos", "icono", "mb", "choca", "no_va")}, slugs=de[x["id"]]["mods"], aporte=a["aporte"], ojo=a["ojo"],
                               facilita=[{"que": f["que"], "desde": f["desde_texto"], "gratis": f["desde"] == "gratis"} for f in a["facilita"]])
    return {"cartas": cartas, "combos": c["combos"], "familias": c["familias"], "subfamilias": c["subfamilias"], "info": S.para_pagina(tabla, cur), "tiene": _tiene(m)}


def ficha(m, i):
    import armar as A
    cat, cur = A.cargar()
    if i not in [c["id"] for c in cur["cartas"]]:
        raise M.Error("No conozco ese mod.")
    tiene = _tiene(m)
    try:
        r = F.de_mundo(tiene or [i], candidatas=[] if i in tiene or not tiene else [i], mundo=m["id"] if m else None)
    except A.Bloqueado as e:
        raise M.Error(str(e))
    return {"ficha": {k: v for k, v in r["cartas"][i].items() if k != "hechos"}}
