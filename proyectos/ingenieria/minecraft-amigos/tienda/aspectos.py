"""Puntajes por aspecto de una seleccion de cartas (L1-39, L1-41, L1-42, L1-44; concepto 13-concepto-sistema.md 6b).

Cada carta aporta -3..+3 por aspecto: la base por las categorias de Modrinth de sus proyectos (una vez por carta) y por
el tipo (shader, texturas), mas lo curado en datos/aspectos.json con su motivo. Lo que hace el juego mas facil sale de
datos/ayudas.json, mod por mod, y va en su propia barra, «Te ayuda» (lo regalado pesa el doble que lo ganado; Fran, 2026-12-24): restarselo a
los monstruos hacia decir «casi nada» a un mundo con tres mods de jefes. El puntaje 0-10 lleva rendimiento
decreciente: 10 * (1 - e^(-suma/k)); minecraftidad arranca en 10 y baja: 10 * e^(-resta/k). El peso suma ademas cada mod.
Variado no lo aporta ninguna carta sola: cuenta los tipos distintos (subfamilias) que hay. La pagina hace la misma cuenta en vivo
con lo que manda para_pagina() (web/casa.js, contarBarras); probar_mods.py mide que den igual.

  python aspectos.py --combos       el perfil de cada combo (L1-44)
  python aspectos.py --verificar    toda carta con aporte y motivo (L1-41); sale 1 nombrando las que no
  python aspectos.py --sabotaje     una carta sin motivo tiene que dar rojo
"""
import json, math, os, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
DATOS = os.path.join(AQUI, "datos")


def cargar():
    leer = lambda n: json.load(open(os.path.join(DATOS, n), encoding="utf-8"))
    import armar
    cat, cur = armar.cargar()   # con lo que se trajo desde la app
    return leer("aspectos.json"), cur, cat["proyectos"]


def ayudas(mods):
    """Lo que hace mas facil el juego entre esos mods: [{slug, que, como, desde, desde_texto, cuanto}], lo mas fuerte primero."""
    global _AYUDAS
    if _AYUDAS is None:
        _AYUDAS = json.load(open(os.path.join(DATOS, "ayudas.json"), encoding="utf-8"))
    r = [dict(_AYUDAS["mods"][m], slug=m, desde_texto=_AYUDAS["desde"][_AYUDAS["mods"][m]["desde"]]) for m in mods if m in _AYUDAS["mods"]]
    return sorted(r, key=lambda a: (a["desde"] != "gratis", -a["cuanto"]))


_AYUDAS = None


def aporte_carta(carta, tabla, catalogo):
    """{aspecto: (aporte, [motivos])} de una carta."""
    ap, mot = {}, {}
    def sumar(asp, v, m):
        ap[asp] = ap.get(asp, 0) + v; mot.setdefault(asp, []).append(m)
    cats, tipos = set(), set()
    for slug in carta.get("mods", []):
        p = catalogo.get(slug, {})
        cats.update(p.get("categorias", [])); tipos.add(p.get("tipo", "mod"))
    for c in sorted(cats):
        for asp, v in tabla["categorias"].get(c, {}).items():
            sumar(asp, v, "Modrinth: " + c)
    cur = tabla["cartas"].get(carta["id"])
    for t in sorted(tipos):
        if t in tabla["tipos"] and not cur:
            for asp, v in tabla["tipos"][t].items():
                if not asp.startswith("_"): sumar(asp, v, tabla["tipos"][t]["_motivo"])
    for a in ayudas(carta.get("mods", []))[:1]:   # la mas fuerte de la carta: 3 regalada suma 3; 3 ganada suma 1
        cuanto = a["cuanto"] if a["desde"] == "gratis" else a["cuanto"] // 2
        if cuanto: sumar("ayuda", cuanto, f"lo hace mas facil: {a['que']}")
    if cur:
        for asp, v in cur.items():
            if not asp.startswith("_"): sumar(asp, v, cur.get("_motivo", "(sin motivo)"))
    return {a: (max(-3, min(3, v)), mot[a]) for a, v in ap.items() if v}


def puntajes(ids, tabla=None, curado=None, catalogo=None):
    """ids de cartas -> {aspecto: {"puntaje": 0-10, "suben": [(carta, aporte)], "bajan": [...]}}."""
    if tabla is None: tabla, curado, catalogo = cargar()
    cartas = {c["id"]: c for c in curado["cartas"]}
    suma = {a: 0.0 for a in tabla["aspectos"]}
    quien = {a: [] for a in tabla["aspectos"]}
    mods = set(curado.get("nucleo", []))
    for i in ids:
        c = cartas[i]; mods.update(c.get("mods", []))
        for a, (v, _) in aporte_carta(c, tabla, catalogo).items():
            suma[a] += v; quien[a].append((c["nombre"], v))
    suma["peso"] += tabla["peso_por_mod"] * len(mods)
    suma["diversidad"] = len({(cartas[i]["familia"], cartas[i].get("sub")) for i in ids})
    r = {}
    for a in tabla["aspectos"]:
        k = tabla["k"][a]
        if a == "minecraftidad":
            p = 10 * math.exp(-max(0.0, -suma[a]) / k)
        else:
            p = 10 * (1 - math.exp(-max(0.0, suma[a]) / k))
        orden = sorted(quien[a], key=lambda x: -abs(x[1]))
        r[a] = {"puntaje": round(p, 1), "suben": [x for x in orden if x[1] > 0][:3], "bajan": [x for x in orden if x[1] < 0][:3]}
    return r


OJO = [("dificultad", lambda v: v >= 3, "Aumenta mucho la dificultad"), ("dificultad", lambda v: v == 2, "Aumenta la dificultad"),
       ("ternura", lambda v: v <= -2, "Da miedo"), ("minecraftidad", lambda v: v <= -3, "Se aleja mucho del Minecraft de siempre"),
       ("peso", lambda v: v >= 2, "Le pide bastante a la compu")]


def ojo(aporte):
    """Los avisos de una carta o de un candidato, a partir de lo que aporta ({aspecto: -3..+3})."""
    return [t for a, va, t in OJO if va(aporte.get(a, 0))]


def de_carta(carta, tabla, catalogo):
    ap = {a: v for a, (v, _) in aporte_carta(carta, tabla, catalogo).items()}
    return {"aporte": ap, "ojo": ojo(ap), "motivo": tabla["cartas"].get(carta["id"], {}).get("_motivo", ""), "facilita": ayudas(carta.get("mods", []))}


def para_pagina(tabla, curado):
    """Con que se dibujan las barras: orden, nombre, que es y la constante de cada una."""
    return {"barras": [{"id": a, "nombre": tabla["nombres"][a], "que_es": tabla["que_es"][a], "k": tabla["k"][a]} for a in tabla["aspectos"]],
            "peso_por_mod": tabla["peso_por_mod"], "nucleo": sorted(curado.get("nucleo", []))}


def verificar(tabla, curado, catalogo):
    """L1-41: cada carta con al menos un aporte y cada aporte con motivo. Devuelve las que fallan."""
    mal = []
    for c in curado["cartas"]:
        ap = aporte_carta(c, tabla, catalogo)
        cur = tabla["cartas"].get(c["id"], {})
        if cur and not cur.get("_motivo"):
            mal.append(c["id"] + ": curada sin motivo")
        elif not ap and not cur and not ayudas(c.get("mods", [])):
            mal.append(c["id"] + ": sin aporte (ninguna categoria de Modrinth suma y no esta curada)")
    return mal


def main():
    tabla, curado, catalogo = cargar()
    if "--verificar" in sys.argv or "--sabotaje" in sys.argv:
        if "--sabotaje" in sys.argv:
            tabla["cartas"]["cataclysm"] = {"dificultad": 3}
        mal = verificar(tabla, curado, catalogo)
        for m in mal: print("FALTA", m)
        print("cartas %d: %s" % (len(curado["cartas"]), "ROJO" if mal else "VERDE"))
        sys.exit(1 if mal else 0)
    for combo in curado["combos"]:
        r = puntajes(combo["cartas"], tabla, curado, catalogo)
        print("%-24s " % combo["nombre"][:24] + "  ".join("%s %4.1f" % (a[:5], r[a]["puntaje"]) for a in tabla["aspectos"]))


if __name__ == "__main__":
    main()
