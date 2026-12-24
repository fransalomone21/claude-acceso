"""Las pruebas de fichas.py (docs/28-especificacion-app.md §8, pieza A). No prende nada ni toca los datos de verdad: trabaja
con copias en una carpeta temporal, y lo real (los mods del cache, los dos mundos vivos) solo se lee.

  python probar_fichas.py             los casos: los cuatro sabotajes sobre un MOD, y sus controles
  python probar_fichas.py --sabotaje  rompe el LECTOR de a una cosa y exige que el caso que la mira de MAL, por su motivo"""
import json, os, re, shutil, sys, tempfile, zipfile

import armar as A
import fichas as F

CAT, CUR = A.cargar()
MUNDOS = {w["id"]: w for w in F._mundos()}
CONEJITO = MUNDOS["conejito"]["cartas"]
TMP = tempfile.mkdtemp(prefix="fichas-")
TOML = 'modLoader="javafml"\nloaderVersion="[1,)"\n[[mods]]\nmodId="juguete"\nversion="1"\n'


def real(slug):
    return os.path.join(A.CACHE, CAT["versiones"][slug]["archivo"])


def juguete(nombre, archivos, toml=TOML):
    """Un mod chiquito con esos archivos adentro."""
    p = os.path.join(TMP, nombre)
    with zipfile.ZipFile(p, "w") as z:
        z.writestr("META-INF/neoforge.mods.toml", toml)
        z.writestr("assets/juguete/lang/en_us.json", json.dumps({"item.juguete.cosa": "Thing", "item.juguete.bicho_spawn_egg": "Egg"}))
        for k, v in archivos.items():
            z.writestr(k, v if isinstance(v, str) else json.dumps(v))
    return p


def copia(slug, nombre, cambia):
    """El mod de verdad con algunos archivos cambiados: cambia(nombre, bytes) -> bytes, o None para sacarlo."""
    p = os.path.join(TMP, nombre)
    if not os.path.exists(p):
        with zipfile.ZipFile(real(slug)) as z, zipfile.ZipFile(p, "w") as s:
            for i in z.infolist():
                b = cambia(i.filename, z.read(i.filename))
                if b is not None:
                    s.writestr(i.filename, b)
    return p


def libro():
    return F.Libro(os.path.join(TMP, "fichas.json"))


def mundo_de(ruta):
    e = {"slug": "x", "nombre": "x", "archivo": os.path.basename(ruta), "ruta": ruta, "sha1": A.sha1(ruta), "bytes": 1, "tipo": "mod"}
    return F._Mundo([e], libro())


def suelto(ruta):
    return F.de_archivo(ruta, CONEJITO, libro=libro())


ADD = "data/juguete/neoforge/biome_modifier/b.json"
SPAWN = {"type": "neoforge:add_spawns", "biomes": "#minecraft:is_overworld", "spawners": {"type": "juguete:bicho", "weight": 1}}


# ---------------------------------------------------------------- los casos: cada uno devuelve (bien, que se vio)

def s1_formato_desconocido():
    h = F.leer(juguete("raro.jar", {ADD: {"type": "juguete:a_mi_manera"}}))
    n = F.leer(real("naturalist"))
    f = suelto(os.path.join(TMP, "raro.jar"))
    ok = h["sueltos"] is None and n["sueltos"] is None and "juguete:a_mi_manera" in h["no_entiende"] \
        and f["veredicto"] == "ojo" and any("no se sabe cuáles" in t for t in f["motivos"]) and f["toca"] is None
    return ok, f"juguete {h['sueltos']!r} {h['no_entiende']}, Naturalist {n['sueltos']!r}, veredicto {f['veredicto']!r}"


def c1_formato_conocido():
    b = F.leer(real("borninchaos"))
    uno = F.leer(juguete("uno.jar", {ADD: SPAWN}))
    lista = F.leer(juguete("lista.jar", {ADD: {**SPAWN, "spawners": [SPAWN["spawners"], {"type": "juguete:otro"}]}}))
    cero = F.leer(real("handcrafted"))
    with zipfile.ZipFile(real("borninchaos")) as z:      # contado por otro camino, sin el lector
        quiero = {x for n in z.namelist() if "/neoforge/biome_modifier/" in n and n.endswith(".json")
                  for x in re.findall(r'"type":\s*"(born_in_chaos_v1:\w+)"', z.read(n).decode())}
    v = (len(b["sueltos"] or []), uno["sueltos"], lista["sueltos"], cero["sueltos"])
    return len(quiero) > 9 and set(b["sueltos"]) == quiero and v[1:] == (["juguete:bicho"], ["juguete:bicho", "juguete:otro"], []), f"Born in Chaos {v[0]}, objeto {v[1]}, lista {v[2]}, Handcrafted {v[3]}"


GUIA_LUNA = F.cargar_guia()["dimensiones"]["ad_astra:moon"]


def s2_id_que_ya_no_existe():
    m = mundo_de(copia("ad-astra", "sin-plataforma.jar", lambda n, b: None if re.search(r"(models/item|blockstates)/launch_pad\.json$", n) else b))
    t = m.texto(GUIA_LUNA)
    return t["revisar"] and any("ad_astra:launch_pad ya no existe" in x for x in t["por_que"]), f"revisar={t['revisar']} {t['por_que']}"


def s3_receta_cambiada():
    def otra(n, b):
        return b.replace(b"steel_plates", b"desh_plates") if n == "data/ad_astra/recipe/launch_pad.json" else b
    t = mundo_de(copia("ad-astra", "otra-receta.jar", otra)).texto(GUIA_LUNA)
    return t["revisar"] and len(t["por_que"]) == 1 and "cambió la receta" in t["por_que"][0], f"revisar={t['revisar']} {t['por_que']}"


def c2_version_nueva_sin_cambios():
    """Otra version del mod (otro SHA-1) con lo nombrado igual: NO se marca."""
    p = copia("ad-astra", "version-nueva.jar", lambda n, b: b + b"\n" if n.endswith("recipe/etrionic_blast_furnace.json") else b)
    t = mundo_de(p).texto(GUIA_LUNA)
    return A.sha1(p) != CAT["versiones"]["ad-astra"]["sha1"] and not t["revisar"] and "{" not in t["texto"], f"revisar={t['revisar']} {t['por_que']}"


def s4_pisa_el_terreno():
    f = suelto(juguete("pisa.jar", {"data/minecraft/worldgen/noise_settings/overworld.json": {}}))
    c = F.de_mundo(CONEJITO, ["terralith"], "conejito", libro())["cartas"]["terralith"]
    ok = all(x["veredicto"] == "joder" and any("montañas" in t for t in x["motivos"]) and x["impacto"] == "terreno" for x in (f, c))
    return ok, f"juguete {f['veredicto']!r} {f['motivos']}, Terralith en conejito {c['veredicto']!r}"


def c3_no_pisa():
    """Terreno propio, y un archivo NUEVO en la carpeta de Minecraft: ninguno pisa nada."""
    propio = suelto(juguete("propio.jar", {"data/juguete/worldgen/noise_settings/overworld.json": {}}))
    nuevo = suelto(juguete("nuevo.jar", {"data/minecraft/worldgen/noise_settings/uno_mio.json": {}}))
    v = [propio["veredicto"], nuevo["veredicto"]]
    return v == ["tranqui", "tranqui"], f"{v} {propio['motivos'] + nuevo['motivos']}"


def s5_paquete_de_adentro():
    """El caso Tectonic: el terreno va en un paquete de adentro y no se sabe si se prende."""
    h = F.leer(real("tectonic"))
    return h["pisa_terreno"] is None, f"Tectonic: {h['pisa_terreno']!r} {h['no_entiende']}"


def c4_carpetas_viejas():
    """tags/blocks y recipes (plural) son de antes de 1.21: el juego no las lee y no se cuentan."""
    ore = {"values": ["juguete:rubi_ore"]}
    j = {"type": "minecraft:crafting_shaped", "key": {"#": {"item": "juguete:rubi"}}, "result": {"id": "juguete:rubi_sword"}}
    h = F.leer(juguete("viejo.jar", {
        "data/minecraft/tags/block/needs_iron_tool.json": ore, "data/minecraft/tags/blocks/needs_diamond_tool.json": ore,
        "data/juguete/recipe/rubi_sword.json": j, "data/juguete/recipes/rubi_sword.json": j,
        "data/juguete/forge/biome_modifier/b.json": SPAWN}))
    v = ({k: x["pico"] for k, x in h["menas"].items()}, len(h["equipo"]), h["sueltos"])
    return v == ({"juguete:rubi_ore": "iron"}, 1, []), str(v)


def c5_segunda_vez_no_abre():
    l = libro()
    F.de_mundo(CONEJITO, (), "conejito", l)
    F.Libro.abiertos = 0
    r = F.de_mundo(CONEJITO, (), "conejito", libro())
    return F.Libro.abiertos == 0 and len(r["cartas"]) == len(CONEJITO), f"{'abrio de nuevo ' if F.Libro.abiertos else ''}{F.Libro.abiertos} archivos, {len(r['cartas'])} fichas"


def c6_los_dos_mundos():
    """Una ficha por carta; toda dimension con texto, sin revisar, con fuente y de hasta 240 letras; la linea armada."""
    mal = []
    for w in ("conejito", "apretundo"):
        r = F.de_mundo(MUNDOS[w]["cartas"], (), w, libro())
        mal += [f"{w}: falta la ficha de {c}" for c in MUNDOS[w]["cartas"] if c not in r["cartas"]]
        mal += [f"{d['id']}: {d['por_que'] or 'sin fuente o largo'}" for d in r["dimensiones"]
                if d["revisar"] or not d["fuente"] or len(d["texto"]) > F.TOPE_TEXTO]
        mal += [f"{k}: empieza" for k, f in r["cartas"].items() if f["empieza"] and (f["empieza"]["revisar"] or len(f["empieza"]["texto"]) > F.TOPE_TEXTO)]
        mal += [f"{x['id']}: material a revisar" for n in r["linea"] for x in n["materiales"] if x["revisar"]]
        if [n["nombre"] for n in r["linea"][:4]] != ["Piedra", "Hierro", "Diamante", "Netherite"]:
            mal.append(f"{w}: la linea no arranca en Piedra")
        if w == "apretundo":
            niv = {x["id"]: n["nivel"] for n in r["linea"] for x in n["materiales"]}
            quiero = {"undergarden:cloggrum_ingot": 2, "deeperdarker:resonarium_plate": 4, "born_in_chaos_v1:armor_plate_from_dark_metal": 5,
                      "advancednetherite:netherite_diamond_ingot": 8}
            mal += [f"{k}: escalon {niv.get(k)} y va {v}" for k, v in quiero.items() if niv.get(k) != v]
    return not mal, "; ".join(mal) or "las fichas, las dimensiones y la linea de los dos"


def c7_mod_suelto():
    """Sin carta: bichos que no se sabe si atacan; otra version de Minecraft, una dependencia que no hay, y uno de Fabric."""
    a = suelto(juguete("suelto.jar", {ADD: SPAWN}))
    b = suelto(juguete("otra.jar", {}, TOML + '[[dependencies.juguete]]\nmodId="minecraft"\ntype="required"\nversionRange="[1.20.1]"\n'))
    c = suelto(juguete("falta.jar", {}, TOML + '[[dependencies.juguete]]\nmodId="no_existe_xyz"\ntype="required"\nversionRange="[1,)"\n'))
    p = os.path.join(TMP, "fabric.jar")
    with zipfile.ZipFile(p, "w") as z:
        z.writestr("fabric.mod.json", '{"id":"x","version":"1"}')
    d = suelto(p)
    ok = a["veredicto"] == "ojo" and any("no se sabe si atacan" in t for t in a["motivos"]) \
        and b["veredicto"] == "joder" and any("otra versión de Minecraft" in t for t in b["motivos"]) \
        and c["veredicto"] == "joder" and any("no_existe_xyz" in t for t in c["motivos"]) \
        and d["veredicto"] == "joder" and any("NeoForge" in t for t in d["motivos"])
    return ok, " | ".join(f"{x['veredicto']}: {x['motivos']}" for x in (a, b, c, d))


def c8_choque_conocido():
    """Un choque de la lista: el que avisa (Dungeons and Taverns entero con YUNG) va a los motivos; uno que bloquea, «puede
    joder». Y la carta que no tiene nada que ver no lo hereda."""
    r = F.de_mundo(CONEJITO, ["tabernas", "camara"], "conejito", libro())["cartas"]
    avisa = any("rehace fortalezas" in t for t in r["tabernas"]["motivos"]) and not any("fortalezas" in t for t in r["camara"]["motivos"])
    de_verdad, uno = A.reglas_de_choque, CUR["cartas"][[c["id"] for c in CUR["cartas"]].index("camara")]["mods"][0]
    A.reglas_de_choque = lambda: [{"mods": [uno, "naturalist"], "bloquea": True, "motivo": "de juguete", "fecha": "hoy", "evidencia": "la prueba"}]
    try:
        b = F.de_mundo(CONEJITO, ["camara", "tabernas"], "conejito", libro())["cartas"]
    finally:
        A.reglas_de_choque = de_verdad
    ok = avisa and b["camara"]["veredicto"] == "joder" and b["camara"]["choca"] == ["de juguete"] and not b["tabernas"]["choca"]
    return ok, f"avisa={avisa}, bloquea: {b['camara']['veredicto']} {b['camara']['motivos'][:1]}"


CASOS = [s1_formato_desconocido, c1_formato_conocido, s2_id_que_ya_no_existe, s3_receta_cambiada, c2_version_nueva_sin_cambios,
         s4_pisa_el_terreno, c3_no_pisa, s5_paquete_de_adentro, c4_carpetas_viejas, c5_segunda_vez_no_abre, c6_los_dos_mundos,
         c7_mod_suelto, c8_choque_conocido]

# ---------------------------------------------------------------- romper el lector: (que se rompe, texto, reemplazo, caso que lo ve, marca)

ROTURAS = [
    ("lo que no entiende vale 0", 'h["no_entiende"].append(t); sueltos = None\n    if sueltos', 'h["no_entiende"].append(t)\n    if sueltos',
     s1_formato_desconocido, "juguete []"),
    ("no mira si el id existe", "            if not existe:", "            if False:", s2_id_que_ya_no_existe, "['cambió la receta"),
    ("no compara la receta", "sellos[i] != receta", "False", s3_receta_cambiada, "revisar=False"),
    ("no mira el terreno de Minecraft", 'if esp == "minecraft" and c[0] in ("worldgen", "dimension")', "if False", s4_pisa_el_terreno, "Terralith en conejito 'ojo'"),
    ("lee tambien las carpetas viejas", 'elif c[0] == "recipe":', 'elif c[0] in ("recipe", "recipes"):', c4_carpetas_viejas, "}, 2, "),
    ("no guarda lo leido", "        if m is None:\n            Libro", "        if True:\n            Libro", c5_segunda_vez_no_abre, "abrio de nuevo"),
]


def romper():
    fuente = open(F.__file__, encoding="utf-8").read()
    mal = 0
    for que, a, b, caso, marca in ROTURAS:
        sano, _ = caso()
        if fuente.count(a) != 1:
            print(f"[MAL] {que}: el texto a romper esta {fuente.count(a)} veces en fichas.py"); mal += 1
            continue
        viejo = dict(F.__dict__)
        for f in ("fichas.json",):      # cada rotura lee de cero, con su lector
            p = os.path.join(TMP, f)
            os.path.exists(p) and os.remove(p)
        exec(compile(fuente.replace(a, b), F.__file__, "exec"), F.__dict__)
        try:
            ok, vio = caso()
        except Exception as ex:
            ok, vio = None, f"REVENTO {type(ex).__name__}: {ex}"
        F.__dict__.update(viejo)
        os.path.exists(os.path.join(TMP, "fichas.json")) and os.remove(os.path.join(TMP, "fichas.json"))
        bien = sano and ok is False and marca in vio
        mal += not bien
        print(f"[{'bien, en rojo' if bien else 'MAL'}] {que} -> {caso.__name__}: {vio[:230]}")
    return mal


def main():
    antes = {p: A.sha1(p) for p in (F.FICHAS, F.GUIA) if os.path.exists(p)}
    try:
        if "--sabotaje" in sys.argv:
            mal = romper()
        else:
            mal = 0
            for c in CASOS:
                try:
                    ok, vio = c()
                except Exception as ex:
                    ok, vio = False, f"REVENTO {type(ex).__name__}: {ex}"
                mal += not ok
                print(f"[{'bien' if ok else 'MAL'}] {c.__name__}: {vio[:260]}")
    finally:
        shutil.rmtree(TMP, ignore_errors=True)
    tocado = [p for p, s in antes.items() if A.sha1(p) != s]
    if tocado:
        print("[MAL] la prueba toco los datos de verdad:", tocado); mal += 1
    print("TODO BIEN" if not mal else f"{mal} MAL")
    return 1 if mal else 0


if __name__ == "__main__":
    sys.exit(main())
