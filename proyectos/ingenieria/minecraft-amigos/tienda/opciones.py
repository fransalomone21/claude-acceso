"""Las opciones de la app, leidas de web/opciones.json: el mismo archivo que las dibuja las valida y dice que escriben (docs/28 §1.9).

  python opciones.py              las cuenta y verifica que cada una diga que hace y que tener en cuenta (sale 1 si falta)
  python opciones.py --textos     rehace web/juego_es.json con los textos en castellano de Minecraft que las opciones nombran, del archivo
                                  de idioma que ya bajo Prism (assets/indexes/17.json: 1.21.1)
"""
import json, os, re, sys

WEB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "web")
PARTES = ("maquinas", "mods", "vida")   # web/cosas-<parte>.json: los textos de cada parte nueva; los mismos nombres en web/casa.js
CARAS = ("conejitos", "gatito", "vegeta", "espacio", "castillo", "granja")


def cargar():
    with open(os.path.join(WEB, "opciones.json"), encoding="utf-8") as f:
        op = json.load(f)
    for p in PARTES:
        f = os.path.join(WEB, f"cosas-{p}.json")
        if os.path.exists(f):
            with open(f, encoding="utf-8") as h:
                mas = json.load(h)
            repetidas = set(mas) & set(op["cosas"])
            if repetidas:
                raise ValueError(f"cosas-{p}.json repite {sorted(repetidas)}")
            op["cosas"].update(mas)
    return op


def del_mundo():
    """{id: opcion} de las que cambian el mundo."""
    return {o["id"]: o for s in cargar()["mundo"] for o in s["ops"] if o["tipo"] != "fijo"}


def traducir(o, v):
    """Un valor de la pagina -> (lo que se escribe {clave: valor}, los comandos que ademas se mandan). ValueError si no va."""
    if "valores" in o:
        x = next((x for x in o["valores"] if x["v"] == v), None)
        if not x:
            raise ValueError(f"«{v}» no va en {o['t']}")
        return dict(x["pone"]), list(x.get("manda", []))
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not o["min"] <= v <= o["max"] or abs((v - o["min"]) / o["paso"] % 1) > 1e-6:
        raise ValueError(f"«{v}» no va en {o['t']}: de {o['min']} a {o['max']}")
    return {o["clave"]: str(int(v))}, []


def verificar(op=None, textos=None):
    """Lo que falta: una opcion, valor, barra o boton sin «Que hace» o sin «Tene en cuenta», o un texto oficial que ya no existe."""
    op = op or cargar()
    textos = textos if textos is not None else json.load(open(os.path.join(WEB, "juego_es.json"), encoding="utf-8"))
    mal = []

    def mirar(donde, x, de=None):
        oficial = x.get("que_oficial") or (de and x.get("oficial"))
        if oficial and not textos.get(oficial):
            mal.append(f"{donde}: Minecraft ya no trae el texto {oficial}")
        if x.get("oficial") and x["oficial"] not in textos:
            mal.append(f"{donde}: Minecraft no trae {x['oficial']}")
        if not (oficial or x.get("que") or (de and de.get("que"))):
            mal.append(f"{donde}: sin «Qué hace»")
        if not (x.get("ojo") or (de and de.get("ojo"))):
            mal.append(f"{donde}: sin «Tené en cuenta»")
        for k in ("que", "ojo"):
            if len(x.get(k) or "") > 150:
                mal.append(f"{donde}: «{k}» de {len(x[k])} letras: en un globito entran 150")
        if not de and x.get("que") and x["que"].strip(". ").lower() == x["t"].strip(". ").lower():
            mal.append(f"{donde}: «Qué hace» repite el nombre")

    for parte in ("mundo", "estilo"):
        for s in op[parte]:
            for o in s["ops"]:
                mirar(f"{parte} › {s['titulo']} › {o['t']}", o)
                for v in o.get("valores", []):
                    mirar(f"{parte} › {o['t']} › {v['t']}", v, o)
    for lista in ("perfiles", "shaders", "texturas"):
        for x in op[lista]:
            mirar(f"{lista} › {x['t']}", x)
    for k, x in op["cosas"].items():
        mirar(f"botón {k}", x)
    # lo que las paginas y el programa piden por su nombre tiene que estar
    aqui = os.path.dirname(WEB)
    for f in [os.path.join(WEB, n) for n in os.listdir(WEB) if n.endswith((".html", ".js"))] + [os.path.join(aqui, "lanzador", "Lanzador.cs")]:
        for k in re.findall(r"""\bcosa\('([a-z-]+)'[,)]|\bGlobo\([^"\n]*"([a-z-]+)"\)""", open(f, encoding="utf-8").read()):
            if (k[0] or k[1]) not in op["cosas"]:
                mal.append(f"{os.path.basename(f)} pide el texto «{k[0] or k[1]}» y no está")
    for n in json.load(open(os.path.join(aqui, "datos", "curado.json"), encoding="utf-8"))["dificultad"]:   # los escalones de la perilla
        if "peligro-" + n["id"] not in op["cosas"]:
            mal.append(f"la perilla de peligro: «{n['id']}» no tiene sus textos")
    barras = json.load(open(os.path.join(aqui, "datos", "aspectos.json"), encoding="utf-8"))
    for a in barras["aspectos"]:
        if not barras["que_es"].get(a) or not op["barras"].get(a):
            mal.append(f"barra {a}: le falta uno de los dos textos")
    return mal


def textos():
    raiz = os.path.join(os.environ["APPDATA"], "PrismLauncher", "assets")
    h = json.load(open(os.path.join(raiz, "indexes", "17.json"), encoding="utf-8"))["objects"]["minecraft/lang/es_ar.json"]["hash"]
    d = json.load(open(os.path.join(raiz, "objects", h[:2], h), encoding="utf-8"))
    claves = set(re.findall(r'"(?:que_)?oficial": "([^"]+)"', open(os.path.join(WEB, "opciones.json"), encoding="utf-8").read()))
    claves |= {k for k in d if re.fullmatch(r"advancements\.(story|nether|end|adventure|husbandry)\.[a-z_0-9]+\.title", k)}
    limpio = lambda t: re.sub(r"\s*\n\s*", " ", re.sub(r"%\d?\$?s", "", t)).strip()
    with open(os.path.join(WEB, "juego_es.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump({k: limpio(d[k]) for k in sorted(claves) if k in d}, f, ensure_ascii=False, indent=0)
    return sorted(k for k in claves if k not in d)


if __name__ == "__main__":
    if "--textos" in sys.argv:
        print("no estan en Minecraft:", textos() or "ninguno")
    mal = verificar()
    for x in mal:
        print("FALTA", x)
    op = cargar()
    print(f"{sum(len(s['ops']) for p in ('mundo', 'estilo') for s in op[p])} opciones y {len(op['cosas'])} botones: {'ROJO' if mal else 'VERDE'}")
    sys.exit(1 if mal else 0)
