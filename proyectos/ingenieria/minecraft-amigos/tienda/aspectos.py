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
  python aspectos.py --calibrar     las combinaciones cumplen su concepto (L1-08, L1-28, L1-45 a L1-48) y la perilla sube de a escalones
                                    (L1-43); con --sabotaje, siete roturas y cada una tiene que dar el rojo suyo
"""
import copy, json, math, os, sys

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


CALIBRES = (("L1-45", "tranqui-male", "dificultad", 0, 3), ("L1-46", "dificil", "dificultad", 7, 10),
            ("L1-47", "full-minecrafty", "minecraftidad", 8, 10), ("L1-48", "mega", "aventura", 8, 10))


def calibrar(tabla, curado, catalogo):
    """Lo que no cumple, cada cosa con su requisito adelante."""
    mal, se_ven = [], [c for c in curado["combos"] if not c.get("oculta")]
    if not 4 <= len(se_ven) <= 8:
        mal.append(f"L1-08: se ofrecen {len(se_ven)} combinaciones; van de 4 a 8")
    for c in se_ven:
        falta = [k for k in ("es", "no_tiene", "balance") if not (c.get("concepto") or {}).get(k)]
        if falta:
            mal.append(f"L1-28: «{c['nombre']}» no dice {', '.join(falta)}")
    por = {c["id"]: c for c in se_ven}
    for req, i, asp, de, a in CALIBRES:
        p = puntajes(por[i]["cartas"], tabla, curado, catalogo)[asp]["puntaje"] if i in por else None
        if p is None or not de <= p <= a:
            mal.append(f"{req}: «{i}» da {p} en {asp}; va de {de} a {a}")
    esc, antes = curado["dificultad"], -1
    if len(esc) != 4:
        mal.append(f"L1-43: la perilla tiene {len(esc)} escalones; van 4")
    for x, y in zip(esc, esc[1:]):
        if not set(x["cartas"]) < set(y["cartas"]):
            mal.append(f"L1-43: «{y['id']}» no tiene todo lo de «{x['id']}» y algo más")
    for x in esc:
        p = puntajes(x["cartas"], tabla, curado, catalogo)["dificultad"]["puntaje"]
        if p <= antes:
            mal.append(f"L1-43: «{x['id']}» no es más peligroso que el de antes ({p} contra {antes})")
        antes = p
    afuera = {c["id"] for c in curado["cartas"] if c["familia"] == "jefes"} ^ set(esc[-1]["cartas"])
    if afuera:
        mal.append(f"L1-43: el último escalón son todos los jefes y enemigos: revisá {', '.join(sorted(afuera))}")
    return mal


def justo_no_suelta(curado):
    """«Ninguno aparece solo», dice la app del escalon Justo: se lee en el archivo de cada mod (fichas.py)."""
    import fichas
    ids = next(x for x in curado["dificultad"] if x["id"] == "justo")["cartas"]
    f = fichas.de_mundo(ids)["cartas"]
    return [f"L1-43: «{i}» está en Justo y su archivo no asegura que espere en su lugar: {f[i]['toca_texto']}" for i in ids if f[i]["toca"] not in ("nuevo", "no")]


def _roturas(c):
    combo = lambda i: next(x for x in c["combos"] if x["id"] == i)
    return (("L1-08", lambda: combo("liviana").pop("oculta")), ("L1-28", lambda: combo("mega").pop("concepto")),
            ("L1-45", lambda: combo("tranqui-male")["cartas"].append("cataclysm")), ("L1-46", lambda: combo("dificil").update(cartas=["yung", "comida"])),
            ("L1-47", lambda: combo("full-minecrafty")["cartas"].extend(["ad-astra", "mutantes", "terror-flores"])), ("L1-48", lambda: combo("mega").update(cartas=["yung", "comida"])),
            ("L1-43", lambda: c["dificultad"].insert(1, c["dificultad"].pop(2))))


def main():
    tabla, curado, catalogo = cargar()
    if "--calibrar" in sys.argv:
        mal = calibrar(tabla, curado, catalogo) + justo_no_suelta(curado)
        for m in mal: print("FALTA", m)
        print("combinaciones y perilla:", "ROJO" if mal else "VERDE")
        if "--sabotaje" in sys.argv:
            for n in range(7):
                c = copy.deepcopy(curado)
                req, romper = _roturas(c)[n]
                romper()
                da = [m for m in calibrar(tabla, c, catalogo) if m.startswith(req)]
                print(f"[{'BIEN' if da else 'MAL'}] rotura de {req}: {da[0] if da else 'nadie la vio'}")
                mal += [] if da else [req]
        sys.exit(1 if mal else 0)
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
