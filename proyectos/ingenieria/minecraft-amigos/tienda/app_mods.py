"""La pestana Mods, del lado de la Casa (docs/28 §4 y §5, docs/30 §9; L1-07, L1-09, L1-39, L1-40, L1-42). La engancha app.py (PARTES).

  mods    todas las cartas con lo que aportan, las combinaciones y con que se dibujan las barras; y las que tiene ese mundo
  ficha   ?carta=<id>: que trae, como se empieza y que le hace a ESE mundo (fichas.py)
  buscar  ?texto=: hasta 10 de Modrinth que andan en 1.21.1 con NeoForge (el dueno)
  traer   {"slug"}: baja ese mod y los que necesita, y lo deja como una carta mas. No entra a ningun mundo
Probar y poner en el mundo, y crear uno, es /api/armar, como siempre.
"""
import os

import app, fichas as F, mundos as M, relevo as R

LIBRES = ()


def get(m, que, q):
    if not R.publica():
        raise M.Error("Los mods se ven con la notebook prendida.")
    if que == "mods":
        return mods(m)
    if que == "ficha":
        return ficha(m, q.get("carta"))
    app.exigir_duenio(q.get("quien"), "la lista de mods")
    return buscar((q.get("texto") or "").strip()[:60])


def post(mid, que, p, log):
    if que != "traer" or not R.publica():
        raise M.Error("Se traen con la notebook prendida.")
    return traer(p.get("slug"), log)


def _modrinth(f, *a, **k):
    try:
        return f(*a, **k)
    except OSError:
        raise M.Error("No llego a Modrinth: hace falta internet.")


def buscar(texto):
    import armar as A, modrinth as MR
    if len(texto) < 2:
        raise M.Error("Escribí al menos dos letras.")
    cat, cur = A.cargar()
    de = {s: c["id"] for c in cur["cartas"] for s in c["mods"]}
    return {"hallados": [{"slug": h["slug"], "nombre": h["title"], "desc": h["description"], "icono": h.get("icon_url"), "descargas": h.get("downloads", 0), "carta": de.get(h["slug"]),
                          "no_va": "Es de los que castigan (frío, calor o sed)." if A.es_castigo(h["slug"], cur) else None} for h in _modrinth(MR.buscar, texto, n=10)]}


FAMILIA = (("mobs", "animales"), ("worldgen", "mundo"), ("adventure", "dungeons"), ("equipment", "minerales"), ("food", "vida"), ("decoration", "vida"))   # la primera que tenga; si no, mecanismos


def traer(slug, log):
    import armar as A, catalogar as K
    cat, cur = A.cargar()
    if any(slug in c["mods"] for c in cur["cartas"]):
        raise M.Error("Ese ya está en la lista.")
    t = A.traidas()
    nuevo, ids, cola = {"proyectos": {}, "versiones": {}}, {p["id"]: s for s, p in cat["proyectos"].items()}, [slug]
    while cola:   # el y todo lo que necesita
        falta, cola = [(x, "mod") for x in dict.fromkeys(cola) if x not in ids and x not in nuevo["proyectos"] and x not in cat["proyectos"]], []
        for x, (p, v) in (_modrinth(K.resolver_lote, falta) if falta else {}).items():
            if not p or not v:
                raise M.Error(f"No hay versión de {p['title'] if p else x} para este Minecraft: no lo traje.")
            if A.es_castigo(p["slug"], cur):
                raise M.Error(f"{p['title']} es de los que castigan (frío, calor o sed): no lo traje.")
            K.registrar(nuevo, p, v, "mod", "traida")
            ids[p["id"]] = p["slug"]
            cola += nuevo["versiones"][p["slug"]]["deps"]
    for v in nuevo["versiones"].values():
        v["deps"] = [ids.get(d, d) for d in v["deps"]]
    for v in nuevo["versiones"].values():
        try:
            _modrinth(A.al_cache, v, log)
        except A.Bloqueado as e:
            raise M.Error(str(e))
    if slug in nuevo["proyectos"]:
        p = nuevo["proyectos"][slug]
    else:   # ya estaba como dependencia de otro
        p = cat["proyectos"][slug]
    familia = next((f for c, f in FAMILIA if c in p["categorias"]), "mecanismos")
    t["proyectos"].update(nuevo["proyectos"]); t["versiones"].update(nuevo["versiones"])
    t["cartas"].append({"id": "traida-" + slug, "nombre": p["titulo"], "familia": familia, "mods": [slug], "desc": p["desc_en"]})
    app._escribir_json(os.path.join(A.RAIZ, "traidas.json"), t)
    return {"motivo": f"Traje {p['titulo']}" + (f", con {len(nuevo['proyectos']) - 1} más que necesita" if len(nuevo["proyectos"]) > 1 else "") + ". No entró a ningún mundo: está en «Todos».", "carta": "traida-" + slug}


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
        cartas[x["id"]] = dict({k: x[k] for k in ("nombre", "familia", "sub", "desc", "fotos", "icono", "mb", "choca", "no_va")}, slugs=de[x["id"]]["mods"], traida=bool(de[x["id"]].get("traida")), aporte=a["aporte"], ojo=a["ojo"],
                               facilita=[{"que": f["que"], "desde": f["desde_texto"], "gratis": f["desde"] == "gratis"} for f in a["facilita"]])
    return {"cartas": cartas, "combos": c["combos"], "familias": c["familias"], "subfamilias": c["subfamilias"], "info": S.para_pagina(tabla, cur), "tiene": _tiene(m),
            "peligro": cur["dificultad"]}   # los cuatro escalones de la perilla (L1-43); sus textos, en web/cosas-mods.json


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
