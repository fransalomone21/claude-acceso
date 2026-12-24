"""Las fichas de los mods, la guia de las dimensiones y la linea de progreso (docs/28-especificacion-app.md §5; L0-03,
L0-13, L1-07). Salen del archivo de cada mod, asi que no quedan viejas.

  de_mundo(cartas)          -> {"cartas": {id: ficha}, "dimensiones": [...], "linea": [...]}
  de_mundo(cartas, candidatas=[...])   suma la ficha de cartas que todavia NO estan en ese mundo
  de_archivo(ruta, cartas)  -> la ficha de un mod suelto recien bajado, sin carta

  python fichas.py --mundo conejito        todo lo de ese mundo, para leer
  python fichas.py --archivo X.jar --mundo conejito
  python fichas.py --sellar                guarda en guia.json la receta de hoy de cada cosa nombrada (despues de REVISAR
                                           los textos: es lo que mas tarde los marca «a revisar»)

Tres capas:
  hechos    lo que trae un archivo. Cada uno vale un numero, una lista, o None = «no se sabe». Se guardan por SHA-1 en
            datos/fichas.json: el segundo pedido no abre el mod. Lo que el lector no entiende da None, NUNCA 0.
  ficha     los hechos de los mods de una carta, contra un mundo: veredicto, en que impacta, si toca lo explorado.
  guia      datos/guia.json, a mano y con fuente; nombra las cosas por id ({ad_astra:launch_pad}).

En 1.21.1 el juego lee SOLO las carpetas en singular (recipe, tags/block, loot_table) y data/*/neoforge: lo que quedo en
plural o en data/*/forge es de una version vieja, y contarlo es contar dos veces."""
import argparse, hashlib, io, json, os, re, sys, threading, time, zipfile

import armar as A

AQUI = os.path.dirname(os.path.abspath(__file__))
FICHAS = os.path.join(AQUI, "datos", "fichas.json")
GUIA = os.path.join(AQUI, "datos", "guia.json")
LECTOR = 6            # sube cuando cambia lo que se lee: obliga a releer todo
FORMATO_DATOS = 48    # el de los paquetes de datos de 1.21.1: decide que "overlays" valen
TOPE_TEXTO = 240
IDIOMAS = ("es_ar", "es_mx", "es_es", "en_us")
PESADO_MB = 40        # el mismo corte que usa la tienda para «pesado» (tienda.py, catalogo)
_lock = threading.RLock()

# ------------------------------------------------------------------ leer un archivo

ENTIENDE = {  # tipos de biome_modifier que se sabe que hacen -> a que hecho van
    "neoforge:add_spawns": "bichos", "neoforge:add_features": "terreno", "neoforge:remove_features": "terreno",
    "neoforge:add_carvers": "terreno", "neoforge:remove_carvers": "terreno", "neoforge:remove_spawns": "quita",
    "neoforge:add_spawn_costs": "nada", "neoforge:remove_spawn_costs": "nada", "neoforge:none": "nada",
    "farmersdelight:add_features_by_filter": "terreno", "meadow:biome_effects": "nada", "spawn:ambient_effects": "nada",
    "spawn:replace_feature": "terreno", "wetland_whimsy:environment_modifier": "nada", "aquamirae:ice_maze": "terreno",
    # Architectury y Balm registran esto siempre; lo que agregan va en codigo y lo decide CODIGO_BICHOS
    "architectury:none_biome_mod_codec": "codigo", "balm:balm": "codigo",
}
CODIGO_BICHOS = (b"BiomeModif", b"addSpawn", b"NaturalSpawner", b"CustomSpawner")
PIEZAS = ("helmet", "chestplate", "leggings", "boots", "sword", "pickaxe", "axe", "shovel", "hoe")
_PIEZA = re.compile(r"(?:^|[_/])(?:" + "|".join(PIEZAS) + r")(?:$|_)")
MANGOS = {"minecraft:stick", "minecraft:blaze_rod", "minecraft:string", "minecraft:leather", "minecraft:bamboo"}


DE_SIEMPRE = {"iron", "coal", "gold", "copper", "diamond", "lapis", "redstone", "emerald", "quartz", "debris"}


def _raiz(i):
    """'undergarden:raw_cloggrum' y 'cloggrum_ingot' -> 'cloggrum': para juntar el lingote con su mena."""
    r = i.lstrip("#").partition(":")[2].rsplit("/", 1)[-1]
    return re.sub(r"^(raw|deepslate|enchanted)_|_(ingots?|gems?|crystals?|shards?|scraps?|plates?|nuggets?|bars?|chunks?|ore|gemstones?|fragments?)$", "", r)


def _de_la_mena(mena, objetos):
    """El objeto que da una mena, por el nombre: 'ad_astra:moon_desh_ore' -> 'ad_astra:desh_ingot'."""
    esp, r = mena.partition(":")[0], _raiz(mena)
    xs = [o for o in objetos if o.startswith(esp + ":") and _raiz(o) and (r == _raiz(o) or r.endswith("_" + _raiz(o)))]
    orden = ("_ingot", "_gem", "_crystal", "_shard")
    return min(xs, key=lambda o: (-len(_raiz(o)), next((k for k, s in enumerate(orden) if o.endswith(s)), 5 if ":raw_" not in o else 9),
                                  len(o), o)) if xs else None


def _json(z, n):
    s = z.read(n).decode("utf-8-sig", "replace")
    try:
        return json.loads(s, strict=False)
    except ValueError:      # el juego perdona comentarios y comas de mas (YUNG's Cave Biomes): el lector tambien
        s = re.sub(r'("(?:[^"\\]|\\.)*")|//[^\n]*|/\*.*?\*/', lambda m: m.group(1) or "", s, flags=re.S)
        return json.loads(re.sub(r",(\s*[}\]])", r"\1", s), strict=False)


_terreno_mc = None


def _de_minecraft():
    """Los archivos de terreno que trae Minecraft 1.21.1, del server que usa la tienda; vacio si no esta en esta maquina."""
    global _terreno_mc
    if _terreno_mc is None:
        _terreno_mc = set()
        raiz = os.path.join(A.RAIZ, "neoforge", "libraries", "net", "minecraft", "server")
        for d, _, fs in os.walk(raiz):
            for f in fs:
                if f.endswith(".jar") and A.MC in f:
                    try:
                        with zipfile.ZipFile(os.path.join(d, f)) as z:
                            _terreno_mc |= {n[len("data/minecraft/"):] for n in z.namelist()
                                            if n.startswith(("data/minecraft/worldgen/", "data/minecraft/dimension/"))}
                    except (OSError, zipfile.BadZipFile):
                        pass
        if _terreno_mc:     # el mundo y sus tres dimensiones no van como archivo en el jar: los arma el codigo
            _terreno_mc |= {f"dimension/{x}.json" for x in ("overworld", "the_nether", "the_end")}
    return _terreno_mc


def _lista(x):
    return x if isinstance(x, list) else ([] if x is None else [x])


def _id(x):
    """El id de un ingrediente o de un resultado, con '#' si es una etiqueta. None si es una lista larga o raro."""
    if isinstance(x, list):
        return _id(x[0]) if len(x) == 1 else None
    if isinstance(x, dict):
        if x.get("tag"):
            return "#" + x["tag"]
        return _id(x.get("item") or x.get("id"))
    if isinstance(x, str):
        s = x[1:] if x.startswith("#") else x
        s = s if ":" in s else "minecraft:" + s
        return ("#" if x.startswith("#") else "") + s
    return None


def _resultado(r):
    for k in ("result", "output", "results", "outputs"):
        if k in r:
            v = r[k]
            return _id(v[0] if isinstance(v, list) and v else v)
    return None


def _firma(recetas):
    """Un resumen de las recetas que dan una cosa: cambia si cambia un ingrediente, no si se mueve el archivo."""
    limpias = sorted(json.dumps({k: v for k, v in r.items() if k not in ("category", "group", "show_notification")
                                 and "condition" not in k}, sort_keys=True) for r in recetas)
    return hashlib.sha1("\n".join(limpias).encode()).hexdigest()[:12] if limpias else ""


class _Mod:
    """Un archivo de mod con lo que vale para 1.21.1: su data/, los overlays de este formato y los mods de adentro."""

    def __init__(self, z, prof=0):
        self.partes = []        # [(zip, prefijo)]
        self.adentro = []       # paquetes que trae y que el mod prende o no por su cuenta
        self.modids = set()
        nombres = z.namelist()
        self.partes.append((z, ""))
        pre = {n[:-len("pack.mcmeta")] for n in nombres if n.endswith("/pack.mcmeta")}
        over = []
        if "pack.mcmeta" in nombres:
            try:
                over = (_json(z, "pack.mcmeta").get("overlays") or {}).get("entries", [])
            except Exception:
                over = []
        declarados = set()
        for o in over:
            d = o.get("directory", "") + "/"
            declarados.add(d)
            if self._vale(o.get("formats")) and not any("condition" in k for k in o):
                self.partes.append((z, d))
        for n in nombres:
            m = re.match(r"((?:resourcepacks|datapacks|packs)/[^/]+/)data/", n)
            if m:
                pre.add(m.group(1))
        self.adentro = [(z, p) for p in sorted(pre - declarados)]
        if prof < 2:
            for n in nombres:
                if n.endswith(".jar") and n.startswith(("META-INF/jarjar/", "META-INF/jars/")):
                    try:
                        sub = _Mod(zipfile.ZipFile(io.BytesIO(z.read(n))), prof + 1)
                    except Exception:
                        continue
                    self.partes += sub.partes
                    self.adentro += sub.adentro

    @staticmethod
    def _vale(f):
        if isinstance(f, int):
            return f == FORMATO_DATOS
        if isinstance(f, list) and len(f) == 2:
            return f[0] <= FORMATO_DATOS <= f[1]
        if isinstance(f, dict):
            return f.get("min_inclusive", 0) <= FORMATO_DATOS <= f.get("max_inclusive", 0)
        return False

    def archivos(self, raiz="data"):
        """(zip, nombre entero, espacio, resto) de cada archivo de data/ o assets/."""
        for z, p in self.partes:
            ini = p + raiz + "/"
            for n in z.namelist():
                if n.startswith(ini) and not n.endswith("/"):
                    esp, _, resto = n[len(ini):].partition("/")
                    if resto:
                        yield z, n, esp, resto


def _nombres(mod):
    """(id de traduccion -> texto, cayendo por CLAVE: lo que falta en es_ar sale de es_mx, y asi; las claves que valen).
    Que cosas HAY se cuenta con el ingles, que es el que mantiene el autor: Naturalist daba 53 bichos y son 47, porque una
    traduccion vieja nombra seis que ya no estan."""
    capas = {i: {} for i in IDIOMAS}
    for z, n, esp, resto in mod.archivos("assets"):
        m = re.fullmatch(r"lang/(\w+)\.json", resto)
        if m and m.group(1) in capas:
            try:
                d = _json(z, n)
            except Exception:
                continue
            capas[m.group(1)].update({k: v for k, v in d.items() if isinstance(v, str)})
    out = {}
    for i in reversed(IDIOMAS):
        out.update({k: v for k, v in capas[i].items() if v.strip()})
    return out, set(capas["en_us"] or out)


def _limpio(s):
    return re.sub(r"§.", "", s).strip()


def _nombre(L, i, clases=("item", "block", "entity")):
    esp, _, r = i.lstrip("#").partition(":")
    for c in clases:
        v = L.get(f"{c}.{esp}.{r.replace('/', '.')}")
        if v:
            return _limpio(v)
    return None


def _etiqueta(tags, t, visto=()):
    """Los ids de una etiqueta resueltos con lo que trae el propio mod; las de afuera quedan con su '#'."""
    out = []
    for x in tags.get(t, []):
        if x.startswith("#") and x[1:] in tags and x[1:] not in visto:
            out += _etiqueta(tags, x[1:], (*visto, t))
        else:
            out.append(x)
    return out


_QUE_PISA = {"biome": "los biomas", "structure": "las construcciones", "structure_set": "las construcciones", "configured_carver": "las cuevas"}


def _que_pisa(c):
    """'worldgen/configured_feature/ore_coal.json' -> 'los minerales'."""
    if c[0] == "dimension":
        return "las montañas y los valles"
    if c[1] in ("configured_feature", "placed_feature"):
        return "los minerales" if c[-1].startswith("ore_") else "la vegetación"
    return _QUE_PISA.get(c[1], "las montañas y los valles")


def leer(ruta):
    """Los hechos de un archivo. No mira ningun mundo ni ninguna carta."""
    with zipfile.ZipFile(ruta) as z:
        return _leer(_Mod(z), z)


def _leer(mod, z0):
    L, claves = _nombres(mod)
    bloques, modelos, huevos = set(), set(), set()
    for z, n, esp, resto in mod.archivos("assets"):
        if resto.startswith("blockstates/") and resto.endswith(".json") and esp != "minecraft":
            bloques.add(f"{esp}:{resto[12:-5]}")
        elif resto.startswith("models/item/") and resto.endswith(".json") and esp != "minecraft":
            modelos.add(f"{esp}:{resto[12:-5]}")
    objetos = set()
    for k in claves:
        p = k.split(".")
        if len(p) == 3 and p[1] != "minecraft":
            i = f"{p[1]}:{p[2]}"
            if p[0] == "item":
                objetos.add(i)
            elif p[0] == "block":
                bloques.add(i) if i in modelos or not modelos else None
            if p[0] == "item" and p[2].endswith("_spawn_egg"):
                huevos.add(i)
    if not claves:
        objetos = set(modelos)
    objetos -= bloques

    h = {"bloques": len(bloques), "objetos": len(objetos), "bichos": len(huevos), "dimensiones": [], "biomas": 0,
         "lugares": 0, "piezas": 0, "piezas_pisadas": 0, "agrega_terreno": 0, "pisa_terreno": 0, "pisa_que": [], "recetas_pisadas": 0,
         "sueltos": [], "en_lo_suyo": [], "quita_bichos": 0, "reglas": [], "mejoras": [], "equipo": [], "menas": {},
         "etiquetas": {}, "nombres": {}, "no_entiende": [], "espacios": []}
    tags, mods_b, recetas, lugares, biomas, terreno, pisa, espacios = {}, [], [], set(), set(), set(), {}, set()
    propios = {}
    for z, n, esp, resto in mod.archivos("data"):
        espacios.add(esp)
        if not resto.endswith(".json"):
            continue
        c = resto.split("/")
        # pisar es traer un archivo que Minecraft YA tiene; uno nuevo en su carpeta no pisa nada (Variants & Ventures).
        # sin la lista de Minecraft a mano se cuenta todo, y la lectura no se guarda
        if esp == "minecraft" and c[0] in ("worldgen", "dimension") and (not _de_minecraft() or resto in _de_minecraft()):
            if len(c) > 1 and c[1] in ("template_pool", "processor_list"):
                h["piezas_pisadas"] += 1     # cambia una pieza de una construccion, no el terreno (Lithostitched arregla una tapa)
            else:
                pisa.setdefault(_que_pisa(c), set()).add(resto)
        if c[0] == "dimension":
            if esp != "minecraft":
                h["dimensiones"].append(f"{esp}:{resto[10:-5]}")
        elif resto.startswith("worldgen/biome/") and esp != "minecraft":
            biomas.add(f"{esp}:{resto[15:-5]}")
            try:
                for lista in (_json(z, n).get("spawners") or {}).values():
                    for s in lista:
                        propios[_id(s.get("type"))] = 1
            except Exception:
                h["no_entiende"].append(f"bioma {esp}:{resto[15:-5]}")
        elif resto.startswith("worldgen/structure/") and esp != "minecraft":
            lugares.add(resto)
        elif re.match(r"(neoforge)/biome_modifier/", resto):
            mods_b.append((z, n))
        elif resto.startswith("lithostitched/worldgen_modifier/"):
            mods_b.append((z, n))
        elif resto.startswith("lithostitched/biome_injector/"):
            terreno.add(resto)
        elif c[0] == "recipe":
            recetas.append((z, n, esp, resto))
        elif re.match(r"tags/(item|block|worldgen/biome)/", resto):
            clase, r = ("worldgen/biome", resto[20:-5]) if resto.startswith("tags/worldgen/") else (c[1], "/".join(c[2:])[:-5])
            try:
                vs = [v if isinstance(v, str) else v.get("id") for v in _json(z, n).get("values", [])]
            except Exception:
                continue
            tags.setdefault(clase, {}).setdefault(f"{esp}:{r}", []).extend(v for v in vs if v)
    h["dimensiones"] = sorted(set(h["dimensiones"]))
    h["biomas"], h["lugares"] = len(biomas), len(lugares)
    if pisa:
        h["pisa_terreno"] = sum(len(v) for v in pisa.values())
        h["pisa_que"] = sorted(pisa)
    else:   # Tectonic: el terreno va en un paquete de adentro, y prenderlo lo decide el codigo del mod
        for z, p in mod.adentro:
            if any(re.match(re.escape(p) + r"data/minecraft/(worldgen|dimension)/.*\.json$", n) for n in z.namelist()):
                h["pisa_terreno"] = None
                h["no_entiende"].append(f"trae aparte un paquete que cambia el terreno de Minecraft ({p.rstrip('/').split('/')[-1]})")
                break

    # --- bichos sueltos
    sueltos, codigo = {}, False
    tb = tags.get("worldgen/biome", {})

    def en_lo_suyo(b):
        """True si esos biomas son todos del propio mod (o sea: no aparece en el mundo de siempre)."""
        if isinstance(b, dict):
            return False
        ids = []
        for x in _lista(b):
            if x.startswith("#"):
                r = _etiqueta(tb, x[1:])
                if not r:
                    return False
                ids += r
            else:
                ids.append(x)
        return bool(ids) and all(i.lstrip("#").partition(":")[0] in espacios - {"minecraft", "c", "neoforge", "forge"}
                                 and (i in biomas or i.startswith("#")) for i in ids)

    for z, n in mods_b:
        try:
            j = _json(z, n)
        except Exception:
            h["no_entiende"].append("no se pudo leer " + n.rsplit("/", 1)[-1])
            sueltos = None if "biome_modifier" in n else sueltos
            continue
        t = j.get("type") or "?"
        if t.startswith("lithostitched:"):
            if t in ("lithostitched:add_template_pool_elements", "lithostitched:add_structure_set_entries"):
                h["piezas"] += 1
            elif "spawn" in t:
                h["no_entiende"].append(t); sueltos = None
            else:
                terreno.add(n)
            continue
        que = ENTIENDE.get(t)
        sp = [s for s in _lista(j.get("spawners") or j.get("spawner")) if isinstance(s, dict) and s.get("type")]
        if not sp and isinstance(j.get("entity_type"), str):
            sp = [{"type": j["entity_type"]}]
        if que == "bichos" or (que is None and sp):   # un tipo propio que igual dice que bicho y donde: se entiende
            if que == "bichos" and not sp:
                h["no_entiende"].append(f"{t} sin bichos"); sueltos = None
                continue
            mio = en_lo_suyo(j.get("biomes"))
            for s in sp:
                i = _id(s["type"])
                if mio:
                    propios[i] = 1
                elif sueltos is not None:
                    sueltos[i] = 1
        elif que == "terreno":
            terreno.add(n)
        elif que == "quita":
            h["quita_bichos"] += 1
        elif que == "codigo":
            codigo = True
        elif que is None:
            h["no_entiende"].append(t); sueltos = None
    if sueltos is not None and not sueltos and huevos and not propios or (sueltos == {} and codigo):
        # trae bichos (o una puerta para sumarlos por codigo) y ningun dato dice donde aparecen: se mira si el codigo
        # toca la aparicion. Si la toca, no se sabe; si no, no tienen regla propia: salen en sus lugares o los llaman
        for z, p in mod.partes:
            if p == "" and any(n.endswith(".class") and any(w in b for w in CODIGO_BICHOS)
                               for n in z.namelist() if n.endswith(".class") for b in (z.read(n),)):
                if huevos:
                    h["no_entiende"].append("los bichos aparecen por codigo")
                    sueltos = None
                break
    h["sueltos"] = None if sueltos is None else sorted(sueltos)
    h["en_lo_suyo"] = sorted(x for x in propios if x and (sueltos is None or x not in sueltos))
    h["agrega_terreno"] = len(terreno)

    # --- recetas: las que pisa, la mesa de herreria y el equipo
    ti = tags.get("item", {})
    usados = set()
    for z, n, esp, resto in recetas:
        if esp == "minecraft":
            h["recetas_pisadas"] += 1
        b = z.read(n)
        if b"smithing_transform" not in b and not _PIEZA.search(resto[:-5].rsplit("/", 1)[-1]) and b"crafting_shaped" not in b:
            continue
        try:
            r = json.loads(b.decode("utf-8-sig", "replace"), strict=False)
        except Exception:
            continue
        pide = _pide_mods(r)
        res = _resultado(r)
        if str(r.get("type", "")).endswith("smithing_transform") and res:
            base, mas, pl = _id(r.get("base")), _id(r.get("addition")), _id(r.get("template"))
            fila = {"base": base, "mas": mas, "plantilla": pl, "da": res, "pide": pide}
            h["mejoras"].append(fila)
            usados.update(x for x in (base, mas, pl, res) if x)
        elif str(r.get("type", "")).endswith("crafting_shaped") and res and _PIEZA.search(res.split(":")[1]) \
                and not res.startswith("minecraft:"):
            ing = {_id(v) for v in (r.get("key") or {}).values()} - MANGOS
            ing = {i for i in ing if i and not re.search(r"(^|[_/:])(sticks?|rods?|handle|strings?|leathers?)($|[_/])", i)}
            if len(ing) == 1:
                m = ing.pop()
                h["equipo"].append({"de": m, "da": res, "pide": pide})
                usados.update((m, res))
    # las menas: bloques "ore" y que pico piden
    for t, vs in tags.get("block", {}).items():
        m = re.fullmatch(r"(\w+):needs_(\w+?)_tool", t)
        if m:
            for v in _etiqueta(tags["block"], t):
                if not v.startswith("#") and re.search(r"(^|[_/:])ore($|_)|ore$", v):
                    if v.startswith("minecraft:") or set(re.split(r"[_/:]", v)) & DE_SIEMPRE:
                        continue     # hierro de la Luna: es hierro
                    da = _de_la_mena(v, objetos)
                    h["menas"][v] = {"pico": m.group(2), "da": da}
                    usados.update(x for x in (v, da) if x)
    for v in bloques:     # menas sin etiqueta de pico (Ad Astra): se anotan igual, el pico no se sabe
        if v.endswith("_ore") and v not in h["menas"] and not set(re.split(r"[_/:]", v)) & DE_SIEMPRE:
            da = _de_la_mena(v, objetos)
            if da:
                h["menas"][v] = {"pico": None, "da": da}
                usados.update((v, da))
    for u in sorted(usados):
        if u.startswith("#"):
            r = _etiqueta(ti, u[1:])
            if r:
                h["etiquetas"][u] = sorted(set(r))[:12]
    usados |= {x for v in h["etiquetas"].values() for x in v}
    for u in sorted(usados | set(h["sueltos"] or []) | set(h["en_lo_suyo"])):
        v = _nombre(L, u)
        if v and not u.startswith("#"):
            h["nombres"][u] = v
    for d in h["dimensiones"]:
        esp, _, r = d.partition(":")
        v = next((L[k] for k in (f"dimension.{esp}.{r}", f"planet.{esp}.{r}", f"dimension.{r}", f"{esp}.dimension.{r}") if k in L), None)
        if v:
            h["nombres"][d] = _limpio(v)
    reglas = {}
    for k, v in L.items():
        m = re.fullmatch(r"gamerule\.([A-Za-z0-9_:-]+?)(\.description)?", k)
        if m and (not m.group(2) or m.group(1) not in reglas):
            reglas[m.group(1)] = _limpio(v)
    h["reglas"] = [{"id": k, "nombre": v} for k, v in sorted(reglas.items())]
    h["espacios"] = sorted((espacios | {b.partition(":")[0] for b in bloques | objetos | modelos}) - {"minecraft", "c", "neoforge", "forge"})
    h["no_entiende"] = sorted(set(h["no_entiende"]))
    if pisa and not _de_minecraft():
        h["provisorio"] = True
    return h


def _pide_mods(r):
    """Los mods que una receta pide con neoforge:conditions (Simply Swords trae las de Mythic Metals, que no esta)."""
    out = []
    for c in r.get("neoforge:conditions") or []:
        if isinstance(c, dict) and str(c.get("type", "")).endswith("mod_loaded") and c.get("modid"):
            out.append(c["modid"])
    return out


def leer_cosas(ruta, ids):
    """De cada id nombrado en la guia: si existe en el archivo, su nombre y el resumen de las recetas que lo hacen."""
    with zipfile.ZipFile(ruta) as z0:
        mod = _Mod(z0)
        L, _ = _nombres(mod)
        hay = set()
        for z, n, esp, resto in mod.archivos("assets"):
            m = re.fullmatch(r"(?:models/item|blockstates)/(.+)\.json", resto)
            if m:
                hay.add(f"{esp}:{m.group(1)}")
        dims, rec = set(), {i: [] for i in ids}
        for z, n, esp, resto in mod.archivos("data"):
            if resto.startswith("dimension/"):
                dims.add(f"{esp}:{resto[10:-5]}")
            elif resto.startswith("recipe/") and resto.endswith(".json"):
                b = z.read(n)
                if any(i.partition(":")[2].encode() in b for i in ids):
                    try:
                        r = json.loads(b.decode("utf-8-sig", "replace"), strict=False)
                    except Exception:
                        continue
                    if _resultado(r) in rec:
                        rec[_resultado(r)].append(r)
    return {i: {"existe": i in hay or i in dims or (not hay and bool(_nombre(L, i))), "nombre": _nombre(L, i),
                "receta": _firma(rec[i])} for i in ids}


# ------------------------------------------------------------------ guardar por SHA-1

class Libro:
    """datos/fichas.json: {lector, mods: {sha1: {archivo, hechos, cosas}}, minecraft: {id: nombre}}."""
    abiertos = 0        # cuantos archivos se abrieron de verdad (lo mira probar_fichas.py)

    def __init__(self, ruta=None):
        self.ruta, self.cambio = ruta or FICHAS, False
        try:
            self.d = json.load(open(self.ruta, encoding="utf-8"))
        except (OSError, ValueError):
            self.d = {}
        if self.d.get("lector") != LECTOR:
            self.d = {"_que_es": "GENERADO por tienda/fichas.py: lo que trae cada mod, por SHA-1. No se edita a mano; null = no se sabe.",
                      "lector": LECTOR, "minecraft": self.d.get("minecraft", {}), "mods": {}}

    def hechos(self, sha, ruta):
        m = self.d["mods"].get(sha)
        if m is None:
            Libro.abiertos += 1
            try:
                h = leer(ruta)
            except (OSError, zipfile.BadZipFile) as ex:
                h = None if not os.path.exists(ruta) else {"roto": str(ex)}
            if h is None:
                return None      # no esta en el disco: no se guarda, puede llegar despues
            m = self.d["mods"][sha] = {"archivo": os.path.basename(ruta), "hechos": h, "cosas": {}}
            self.cambio = True
        return m["hechos"]

    def cosas(self, sha, ruta, ids):
        m = self.d["mods"].get(sha)
        faltan = [i for i in ids if i not in m["cosas"]]
        if faltan:
            Libro.abiertos += 1
            m["cosas"].update(leer_cosas(ruta, faltan))
            self.cambio = True
        return {i: m["cosas"][i] for i in ids}

    def de_minecraft(self, i):
        """El nombre que le pone el juego a lo suyo, en castellano: sale de los archivos de Prism, una vez."""
        t = self.d["minecraft"]
        if i not in t:
            L = _lang_minecraft()
            if not L:
                return None
            t[i] = _nombre(L, i, ("block", "item", "entity", "biome"))
            self.cambio = True
        return t[i]

    def guardar(self):
        if not self.cambio:
            return
        d = self.d
        d = {**d, "mods": {k: v for k, v in d["mods"].items() if not v["hechos"].get("provisorio")}}
        filas = ",\n".join(f" {json.dumps(k)}: {json.dumps(v, ensure_ascii=False, separators=(',', ':'), sort_keys=True)}"
                           for k, v in sorted(d["mods"].items(), key=lambda x: (x[1]["archivo"].lower(), x[0])))
        texto = ("{\n" + "".join(f"{json.dumps(k)}: {json.dumps(d[k], ensure_ascii=False, sort_keys=True)},\n"
                                 for k in ("_que_es", "lector", "minecraft")) + '"mods": {\n' + filas + "\n}}\n")
        tmp = f"{self.ruta}.{os.getpid()}.tmp"
        with open(tmp, "w", encoding="utf-8", newline="\n") as f:
            f.write(texto)
        os.replace(tmp, self.ruta)
        self.cambio = False


_mc = None


def _lang_minecraft():
    global _mc
    if _mc is None:
        _mc = {}
        raiz = os.path.join(os.environ.get("APPDATA", ""), "PrismLauncher", "assets")
        try:
            o = json.load(open(os.path.join(raiz, "indexes", "17.json"), encoding="utf-8"))["objects"]
            for i in reversed(IDIOMAS[:3]):
                x = o.get(f"minecraft/lang/{i}.json")
                p = x and os.path.join(raiz, "objects", x["hash"][:2], x["hash"])
                if p and os.path.exists(p):
                    _mc.update(json.load(open(p, encoding="utf-8")))
        except (OSError, ValueError, KeyError):
            pass
    return _mc


# ------------------------------------------------------------------ de los hechos a la ficha

def _suma(vs):
    """None manda: si de un mod no se sabe, de la carta tampoco."""
    vs = list(vs)
    return None if any(v is None for v in vs) else sum(vs)


def _juntar(hs):
    j = {k: _suma(h[k] for h in hs) for k in ("bloques", "objetos", "bichos", "biomas", "lugares", "piezas", "piezas_pisadas", "agrega_terreno",
                                              "pisa_terreno", "recetas_pisadas", "quita_bichos")}
    for k in ("dimensiones", "en_lo_suyo", "no_entiende"):
        j[k] = sorted({x for h in hs for x in h[k]})
    j["pisa_que"] = sorted({x for h in hs for x in h["pisa_que"]})
    j["sueltos_vistos"] = sorted({x for h in hs for x in h["sueltos"] or []})
    j["sueltos"] = None if any(h["sueltos"] is None for h in hs) else j["sueltos_vistos"]
    j["reglas"] = [r for h in hs for r in h["reglas"]]
    return j


def _n(n, uno, varios):
    return f"{n} {uno if n == 1 else varios}"


def _lista_txt(xs, tope=4):
    xs = list(xs)
    if len(xs) > tope:
        return ", ".join(xs[:tope]) + f" y {len(xs) - tope} más"
    return " y ".join([", ".join(xs[:-1]), xs[-1]] if len(xs) > 1 else xs)


MONSTRUOS, ANIMALES = ("jefes", "terror"), ("animales",)
# si ataca o no lo dice la familia de la carta, salvo que el id lleve el nombre de un monstruo de Minecraft: las cartas
# «creepers» y «endermen» estan en Animales, y sus 34 bichos sueltos no son animales
_MONSTRUO_MC = re.compile(r"(^|_)(creeper|enderman|endermen|zombie|skeleton|spider|witch|phantom|drowned|husk|stray|pillager|vindicator|blaze|ghast)($|_)")


def _atacan(j, familia):
    """Los sueltos que se sabe que son monstruos."""
    return j["sueltos_vistos"] if familia in MONSTRUOS else [x for x in j["sueltos_vistos"] if _MONSTRUO_MC.search(x.partition(":")[2])]
VEREDICTO = {"joder": "Puede joder el mundo", "ojo": "Ojo", "tranqui": "Tranqui"}


def _impacto(j, familia, etiqueta):
    sueltan = bool(j["sueltos_vistos"]) or j["sueltos"] is None
    if j["dimensiones"]:
        return "dimension", "Dimensión nueva"
    if j["pisa_terreno"]:
        return "terreno", "Cambia el terreno"
    if j["biomas"]:
        return "biomas", "Biomas nuevos"
    if (sueltan and familia in MONSTRUOS) or len(_atacan(j, familia)) > len(j["sueltos_vistos"]) / 2:
        return "monstruos", "Monstruos sueltos"
    if familia in ANIMALES and (sueltan or j["bichos"]):
        return "animales", "Animales"
    if sueltan and familia is None:
        return "bichos", "Bichos sueltos: no se sabe si atacan"
    if j["lugares"]:
        return "lugares", "Lugares para encontrar"
    if j["pisa_terreno"] is None:
        return "terreno", "Puede cambiar el terreno: no se sabe"
    return "familia", etiqueta or "No se sabe"


def _toca(j):
    if j["sueltos_vistos"]:
        return "si", "Sí: los bichos nuevos también aparecen donde ya estuviste."
    if j["sueltos"] is None:
        return None, "No se sabe: trae bichos y el archivo no dice dónde aparecen."
    if any(j[k] is None or j[k] for k in ("biomas", "lugares", "piezas", "piezas_pisadas", "agrega_terreno", "pisa_terreno")) or j["dimensiones"]:
        return "nuevo", "Sólo el terreno sin explorar: lo que ya recorriste queda igual."
    return "no", "No toca el terreno."


def _si_lo_sacas(j, nombres_dim):
    ps = []
    if j["bloques"] or j["objetos"]:
        ps.append(" y ".join(x for x in (_n(j["bloques"], "bloque", "bloques") if j["bloques"] else "",
                                         _n(j["objetos"], "objeto", "objetos") if j["objetos"] else "") if x))
    if j["bichos"] and not ps:
        ps.append(_n(j["bichos"], "bicho", "bichos"))
    if not ps and not j["dimensiones"] and not j["biomas"]:
        return "No deja rastro." if not (j["lugares"] or j["piezas"] or j["piezas_pisadas"]) else "No deja rastro: lo que ya se construyó solo, queda."
    t = f"Desaparecen sus {ps[0]}." if ps else ""
    if j["dimensiones"]:
        t += f" Se pierde lo que hayan hecho en {_lista_txt(nombres_dim, 5)}."
    return t.strip() if t else "Los biomas suyos pasan a ser llanura."


def _que_trae(j, nombre, familia):
    out = []
    if j["dimensiones"]:
        out.append(f"{_n(len(j['dimensiones']), 'dimensión nueva', 'dimensiones nuevas')}: {_lista_txt([nombre(d) for d in j['dimensiones']], 6)}.")
    if j["pisa_terreno"]:
        out.append("Cambia cómo se arma el terreno de Minecraft (" + _lista_txt(j["pisa_que"], 9) + ").")
    if j["biomas"]:
        out.append(f"{_n(j['biomas'], 'bioma', 'biomas')}.")
    v = j["sueltos_vistos"]
    if v:
        quien = "" if familia in MONSTRUOS + ANIMALES else ", no se sabe si atacan"
        out.append(f"{'Al menos ' if j['sueltos'] is None else ''}{_n(len(v), 'bicho que aparece solo', 'bichos que aparecen solos')}{quien}: "
                   f"{_lista_txt([nombre(x) for x in v], 5)}.")
    if j["sueltos"] is None:
        out.append((f"Trae {_n(j['bichos'], 'bicho', 'bichos')}; " if j["bichos"] else "") + "no se sabe cuántos aparecen solos ni dónde.")
    elif not v and j["bichos"]:
        out.append(f"{_n(j['bichos'], 'bicho', 'bichos')}, y ninguno aparece suelto por el mundo de siempre"
                   + (": viven en lo suyo." if j["en_lo_suyo"] else ": están en sus lugares o los trae algo."))
    if j["lugares"]:
        out.append(f"{_n(j['lugares'], 'lugar', 'lugares')} para encontrar.")
    if j["piezas"] or j["piezas_pisadas"]:
        out.append("Suma o cambia piezas de construcciones que ya existen, como las aldeas.")
    if j["agrega_terreno"]:
        out.append("Agrega cosas al terreno nuevo: plantas, árboles o minerales.")
    if j["bloques"] or j["objetos"]:
        out.append(" y ".join(x for x in (_n(j["bloques"], "bloque", "bloques") if j["bloques"] else "",
                                          _n(j["objetos"], "objeto", "objetos") if j["objetos"] else "") if x) + ".")
    if j["recetas_pisadas"]:
        out.append(f"Cambia {_n(j['recetas_pisadas'], 'receta', 'recetas')} de Minecraft.")
    return [x[0].upper() + x[1:] for x in out]


def _ficha(id_, nombre_carta, familia, etiqueta, desc, mods, hs, ctx):
    """ctx: nombre (id -> texto), choca [texto], avisos [texto], faltan [texto], puesta (ya esta en el mundo), probado, empieza, mb"""
    rotos = [m for m, h in zip(mods, hs) if h is None or "roto" in h]
    buenos = [h for h in hs if h is not None and "roto" not in h]
    j = _juntar(buenos)
    if rotos:
        for k in ("bloques", "objetos", "bichos", "biomas", "lugares", "piezas", "piezas_pisadas", "agrega_terreno", "pisa_terreno", "recetas_pisadas", "sueltos"):
            j[k] = None
    impacto, impacto_txt = _impacto(j, familia, etiqueta) if not rotos else (None, "No se sabe")
    toca, toca_txt = _toca(j) if not rotos else (None, "No se sabe.")
    joder, ojo = [], []
    joder += [f"Choca con algo de este mundo: {c}" for c in ctx["choca"]]
    joder += ctx["faltan"]
    if j["pisa_terreno"]:
        que = _lista_txt(j["pisa_que"], 9)
        if ctx["puesta"]:
            ojo.append(f"Cambia {que} de Minecraft. Este mundo ya lo tiene puesto: sacarlo cambia lo que falte explorar.")
        else:
            joder.append(f"Cambia {que} de Minecraft: en un mundo empezado, lo que falta explorar sale distinto de lo ya explorado.")
    if rotos:
        ojo.append("No se pudo leer: " + _lista_txt(rotos))
    else:
        if j["pisa_terreno"] is None:
            ojo.append("Trae un paquete que cambia el terreno de Minecraft, y no se sabe si viene prendido.")
        n, atacan = len(j["sueltos_vistos"]), _atacan(j, familia)
        if j["sueltos"] is None:
            ojo.append("Trae bichos y no se sabe cuáles aparecen solos.")
        elif atacan:
            ojo.append(f"Mete {_n(len(atacan), 'monstruo que aparece solo', 'monstruos que aparecen solos')}.")
        elif n and familia not in ANIMALES:
            ojo.append(f"Mete {_n(n, 'bicho que aparece solo', 'bichos que aparecen solos')}, y no se sabe si atacan.")
        if j["biomas"]:
            ojo.append(f"Agrega {_n(j['biomas'], 'bioma', 'biomas')}.")
        if j["lugares"]:
            ojo.append(f"Agrega {_n(j['lugares'], 'lugar', 'lugares')} al mapa.")
        elif j["piezas_pisadas"]:
            ojo.append("Cambia piezas de construcciones de Minecraft.")
    if ctx["mb"] is not None and ctx["mb"] >= PESADO_MB:
        ojo.append(f"Es pesado: {ctx['mb']:.0f} MB.")
    ojo += ctx["avisos"]
    ver = "joder" if joder else ("ojo" if ojo else "tranqui")
    j["dimensiones"].sort(key=lambda d: (ctx["orden"](d), d))
    nd = [ctx["nombre"](d) for d in j["dimensiones"]]
    trae = _que_trae(j, ctx["nombre"], familia) if not rotos else []
    saca = _si_lo_sacas(j, nd) if not rotos else "No se sabe."
    prob = ctx["probado"]
    return {"id": id_, "nombre": nombre_carta, "familia": familia, "desc": desc,
            "veredicto": ver, "veredicto_texto": VEREDICTO[ver], "motivos": joder + ojo,
            "impacto": impacto, "impacto_texto": impacto_txt, "toca": toca, "toca_texto": toca_txt, "si_lo_sacas": saca,
            "probado": prob, "compatibilidad": f"Probado con todo lo de este mundo, {prob}." if prob else "Sin probar en este mundo.",
            "choca": ctx["choca"], "trae": trae, "empieza": ctx["empieza"], "reglas": j["reglas"], "mb": ctx["mb"],
            "ya_esta": ctx["puesta"], "mods": mods, "hechos": j}


# ------------------------------------------------------------------ la guia (datos/guia.json)

_COSA = re.compile(r"\{([a-z0-9_.-]+:[a-z0-9_./-]+)\}")


def cargar_guia(ruta=None):
    try:
        return json.load(open(ruta or GUIA, encoding="utf-8"))
    except OSError:
        return {"dimensiones": {}, "cartas": {}, "materiales": {}}


def _bonito(i):
    return i.lstrip("#").partition(":")[2].rsplit("/", 1)[-1].replace("_", " ")


class _Mundo:
    """Los mods de una seleccion, con a quien pertenece cada espacio de nombres."""

    def __init__(self, es, libro, dir_=None):
        self.libro, self.es = libro, es
        self.por_slug, self.de_espacio, self.nombres, self.etiquetas = {}, {}, {}, {}
        for e in es:
            ruta = e.get("ruta") or os.path.join(dir_ or A.CACHE, e["archivo"])
            h = libro.hechos(e["sha1"], ruta)
            self.por_slug[e["slug"]] = (e, ruta, h)
            if not h or "roto" in h:
                continue
            for x in h["espacios"]:
                self.de_espacio.setdefault(x, []).append(e["slug"])
            for k, v in h["nombres"].items():
                self.nombres.setdefault(k, v)
            for k, v in h["etiquetas"].items():
                self.etiquetas.setdefault(k, []).extend(x for x in v if x not in self.etiquetas.get(k, []))
        self.guia = cargar_guia()

    def orden(self, d):
        return self.guia["dimensiones"].get(d, {}).get("orden", 999)

    def nombre(self, i):
        d = self.guia["dimensiones"].get(i, {}).get("nombre")
        if d:
            return d
        if i.startswith("#"):
            xs = [x for x in self.etiquetas.get(i, []) if not x.startswith("#")]
            return self.nombre(xs[0]) if xs else _bonito(i)
        if i.startswith("minecraft:"):
            return (self.libro.de_minecraft(i) or _bonito(i)).lower()
        return self.nombres.get(i) or _bonito(i)

    def cosa(self, i):
        """(existe, nombre, receta) de una cosa nombrada en la guia, buscada en el mod de su espacio."""
        if i.startswith("minecraft:"):
            v = self.libro.de_minecraft(i)
            return bool(v), (v or _bonito(i)).lower(), ""
        mejor = None
        for s in self.de_espacio.get(i.partition(":")[0], []):
            e, ruta, _ = self.por_slug[s]
            c = self.libro.cosas(e["sha1"], ruta, [i])[i]
            if c["existe"]:
                return True, c["nombre"] or _bonito(i), c["receta"]
            mejor = mejor or c
        return False, (mejor or {}).get("nombre") or _bonito(i), ""

    def texto(self, entrada, campo="texto"):
        """{texto, fuente, revisar, por_que}: los ids cambiados por su nombre; a revisar si uno no esta o cambio su receta."""
        t = (entrada or {}).get(campo)
        if not t:
            return None
        porque, sellos = [], entrada.get("sellos") or {}

        def pone(m):
            i = m.group(1)
            existe, nombre, receta = self.cosa(i)
            if not existe:
                porque.append(f"{i} ya no existe en el mod")
            elif i in sellos and sellos[i] != receta:
                porque.append(f"cambió la receta de {nombre}")
            return nombre
        texto = _COSA.sub(pone, t)
        return {"texto": texto, "fuente": entrada.get("fuente", ""), "revisar": bool(porque), "por_que": sorted(set(porque))}


def dimensiones(m):
    """Todas las que traen los mods del mundo: la lista la da el lector. Sin texto en la guia, «no se sabe» y a revisar."""
    out = []
    for s, (e, _, h) in m.por_slug.items():
        if not h or "roto" in h:
            continue
        for d in h["dimensiones"]:
            g = m.guia["dimensiones"].get(d)
            t = m.texto(g) or {"texto": "No se sabe cómo se entra.", "fuente": "", "revisar": True, "por_que": ["falta escribirlo en guia.json"]}
            out.append({"id": d, "nombre": m.nombre(d)[0].upper() + m.nombre(d)[1:], "mod": e["nombre"], "slug": s,
                        "orden": m.orden(d), **t})
    return sorted(out, key=lambda x: (x["orden"], x["id"]))


# ------------------------------------------------------------------ la linea de progreso

BASE = [("piedra", "Piedra"), ("hierro", "Hierro"), ("diamante", "Diamante"), ("netherite", "Netherite")]
NIVEL_MC = {"wooden": 0, "golden": 0, "stone": 1, "leather": 0, "chainmail": 1, "iron": 2, "diamond": 3, "netherite": 4}
NIVEL_PICO = {"wood": 0, "wooden": 0, "gold": 0, "golden": 0, "stone": 1, "iron": 2, "diamond": 3, "netherite": 4}
PICO = {1: "piedra", 2: "hierro", 3: "diamante", 4: "netherite"}


def linea(m):
    """[{nivel, nombre, de, materiales: [...]}...] y al final, si hay, los «sin lugar claro» con nivel None."""
    ok = [(s, e, h) for s, (e, _, h) in m.por_slug.items() if h and "roto" not in h]
    hay = set(m.de_espacio) | {"minecraft", "c", "neoforge", "forge"}
    puestos = hay | set(m.de_espacio)

    def viva(r, ids):
        return all(p in puestos for p in r["pide"]) and all(i and i.lstrip("#").partition(":")[0] in hay for i in ids)

    def uno(i):
        """Una etiqueta que en este mundo es un solo objeto ES ese objeto (#aether:gems/zanite = la zanita)."""
        xs = [x for x in m.etiquetas.get(i, []) if not x.startswith("#")] if i.startswith("#") else []
        return xs[0] if len(xs) == 1 else i

    # material -> como se consigue
    mats, de_pieza = {}, {}
    for s, e, h in ok:
        for r in h["mejoras"]:
            r = {**r, "mas": uno(r["mas"]) if r["mas"] else r["mas"]}
            if viva(r, (r["base"], r["mas"], r["da"])) and _PIEZA.search(r["da"].partition(":")[2]) \
                    and not r["mas"].startswith("minecraft:") and not r["mas"].startswith("#c:ingots/netherite"):
                if _PIEZA.search(r["mas"].partition(":")[2]):
                    continue     # juntar dos piezas (jetpack + pechera) no es un material nuevo
                x = mats.setdefault(r["mas"], {"mod": e["nombre"], "slug": s, "mejora": [], "arma": []})
                x["mejora"].append(r)
                de_pieza[r["da"]] = r["mas"]
        for r in h["equipo"]:
            r = {**r, "de": uno(r["de"])}
            if re.search(r"(sword|blade)$", r["de"]):
                continue     # una espada hecha con otra espada no es un material
            if viva(r, (r["de"], r["da"])) and not r["de"].startswith(("minecraft:", "#minecraft:", "#c:", "#forge:")):
                x = mats.setdefault(r["de"], {"mod": e["nombre"], "slug": s, "mejora": [], "arma": []})
                x["arma"].append(r)
                de_pieza.setdefault(r["da"], r["de"])
            elif viva(r, (r["de"], r["da"])) and r["de"].startswith("#c:"):
                propio = [i for i in m.etiquetas.get(r["de"], []) if not i.startswith(("minecraft:", "#"))]
                de_mc = any(i.startswith("minecraft:") for i in m.etiquetas.get(r["de"], [])) \
                    or _raiz(r["de"]) in ("iron", "gold", "diamond", "netherite", "copper", "wooden", "stone", "cobblestone")
                if propio and not de_mc:
                    x = mats.setdefault(propio[0], {"mod": e["nombre"], "slug": s, "mejora": [], "arma": []})
                    x["arma"].append(r)
                    de_pieza.setdefault(r["da"], propio[0])
    menas = {}
    for s, e, h in ok:
        for b, x in h["menas"].items():
            esp, r = b.partition(":")[0], _raiz(b)
            mat = next((k for k in mats if k.partition(":")[0] == esp and _raiz(k) == (_raiz(x["da"]) if x["da"] else r)), None) or x["da"] or b
            menas.setdefault(mat, []).append((b, x["pico"]))
            mats.setdefault(mat, {"mod": e["nombre"], "slug": s, "mejora": [], "arma": []})
    niveles = {}

    def de_objeto(i, visto):
        if i.startswith("#"):
            ns = [n for n in (de_objeto(x, visto) for x in m.etiquetas.get(i, []) if not x.startswith("#")) if n is not None]
            return max(ns) if ns else None
        esp, _, r = i.partition(":")
        if esp == "minecraft":
            return NIVEL_MC.get(r.split("_")[0]) if _PIEZA.search(r) else None
        if i in de_pieza:
            return nivel(de_pieza[i], visto)
        return next((n for k, n in (("netherite", 4), ("diamond", 3), ("iron", 2)) if r.startswith(k + "_")), None)

    def nivel(mat, visto=()):
        if mat in niveles:
            return niveles[mat]
        if mat in visto:
            return None
        x = mats[mat]
        ns = [n for n in (de_objeto(r["base"], (*visto, mat)) for r in x["mejora"]) if n is not None]
        out = None
        if ns:
            out = max(set(ns), key=lambda n: (ns.count(n), n)) + 1
            x["por"] = "mejora"
        elif not x["mejora"]:
            bs = menas.get(mat, [])
            ps = []
            for b, pico in bs:
                if pico is None:
                    x["mena"] = b
                    continue
                n = NIVEL_PICO.get(pico)
                if n is None:   # needs_forgotten_tool: el pico de otro material de un mod
                    otro = next((k for k in mats if _raiz(k) == pico and k != mat), None)
                    n = nivel(otro, (*visto, mat)) if otro else None
                if n is not None:
                    ps.append((n, b, pico))
            if ps:
                n, x["mena"], x["pico"] = min(ps)
                out, x["por"] = n + 1, "mena"
        niveles[mat] = out
        return out

    filas = {}
    for mat, x in mats.items():
        n = nivel(mat)
        if n is None and not x["mejora"] and not x["arma"] and not mat.endswith("_ingot"):
            continue     # queso de la Luna, sal: ni equipo ni lingote ni pico, no es un escalon
        piezas = sorted({r["da"] for r in x["mejora"] + x["arma"]})
        que = _que_piezas(piezas)
        if n is None:
            como = (f"Sale de {m.nombre(x['mena'])}. " if x.get("mena") else "") \
                + "No se sabe en qué escalón va: el archivo no dice con qué pico se saca ni qué mejora."
        elif x["por"] == "mejora":
            b = [r["base"] for r in x["mejora"] if de_objeto(r["base"], ()) is not None]
            pl = next((r["plantilla"] for r in x["mejora"] if r["plantilla"]), None)
            bases = sorted({_base_txt(m, i, de_pieza) for i in b})
            como = f"En la mesa de herrería: tu equipo de {_lista_txt(bases, 3)} + {m.nombre(mat)}" + (f" + {m.nombre(pl)}." if pl else ".")
        else:
            como = f"Sale de {m.nombre(x['mena'])}: hace falta un pico de {PICO.get(n - 1) or x['pico'].replace('_', ' ')} o mejor."
        a_mano = m.texto(m.guia.get("materiales", {}).get(mat))
        if a_mano and n is None:
            como = a_mano["texto"]
        filas.setdefault(n, []).append({"id": mat, "nombre": m.nombre(mat), "revisar": bool(a_mano and a_mano["revisar"]), "mod": x["mod"], "slug": x["slug"], "piezas": piezas,
                                        "que_da": que, "como": como, "cuanto": "Cuánto pega o protege: no se sabe."})
    out = []
    for n in range(1, max([k for k in filas if k] + [4]) + 1):
        xs = sorted(filas.get(n, []), key=lambda x: (x["mod"], x["nombre"]))
        vanilla = BASE[n - 1][1] if n <= 4 else None
        out.append({"nivel": n, "nombre": vanilla or f"Más que {'netherite' if n == 5 else 'lo anterior'}", "de": "Minecraft" if vanilla else None,
                    "materiales": xs})
    if filas.get(None):
        out.append({"nivel": None, "nombre": "Sin lugar claro", "de": None, "materiales": sorted(filas[None], key=lambda x: (x["mod"], x["nombre"]))})
    return out


def _base_txt(m, i, de_pieza):
    if i in de_pieza:
        return m.nombre(de_pieza[i])
    if i.startswith("#"):
        xs = [x for x in m.etiquetas.get(i, []) if not x.startswith("#")]
        return _base_txt(m, xs[0], de_pieza) if xs else _bonito(i)
    r = i.partition(":")[2].split("_")[0]
    return {"iron": "hierro", "diamond": "diamante", "netherite": "netherite", "stone": "piedra", "golden": "oro",
            "leather": "cuero", "chainmail": "malla", "wooden": "madera"}.get(r, m.nombre(i))


def _que_piezas(ids):
    arm = sum(bool(re.search(r"(helmet|chestplate|leggings|boots)", i)) for i in ids)
    her = sum(bool(re.search(r"(pickaxe|shovel|hoe|(?<!pick)axe)", i)) for i in ids)
    arma = sum(bool(re.search(r"(sword)", i)) for i in ids)
    xs = [t for n, t in ((arm, "armadura"), (her, "herramientas"), (arma, "espadas" if arma > 1 else "espada")) if n]
    return _lista_txt(xs) if xs else ("equipo" if ids else "sirve para fabricar")


# ------------------------------------------------------------------ lo que pide la app

def _mundos():
    try:
        return json.load(open(os.path.join(A.RAIZ, "mundos.json"), encoding="utf-8-sig"))
    except (OSError, ValueError):
        return []


def _publicado(mundo):
    """{sha1} y fecha de lo que paso la prueba de server y la de juego: publicar corre recien despues de las dos (L1-06, L1-24)."""
    try:
        d = json.load(open(os.path.join(A.PUBLICADO, f"mundo-{mundo}.json"), encoding="utf-8-sig"))
        a, me, di = d["publicado"][:10].split("-")
        return {e["sha1"] for e in d["mods"]}, f"{int(di)}/{int(me)}/{a}"
    except (OSError, ValueError, KeyError, TypeError):
        return set(), None


def _choques(cat, cur, cartas, slugs, propios, carta):
    """(bloquean, avisan) los que aparecen por culpa de esta carta: con ella menos sin ella."""
    con = A.choques_de(cat, slugs, cartas, None)
    sin = A.choques_de(cat, [s for s in slugs if s not in propios], [c for c in cartas if c != carta], None)
    corto = lambda t: re.sub(r"^choque conocido [^:]*: ", "", t).rsplit(" (", 1)[0]
    return [corto(t) for t in con[0] if t not in sin[0]], [corto(t) for t in con[1] if t not in sin[1]]


def _jars(cat, es):
    """Lo que falta y lo que se declara incompatible, por archivo (las dos barreras de jars.py)."""
    import jars as J
    idx = J.Indice(A.CACHE, A.CARGADOR)
    r = J.revisar([e for e in es if not e.get("ruta")], idx, {"minecraft": A.MC, "neoforge": A.P["cargador_version"]})
    faltan, choca = {}, {}
    for a, _, mid, _ in r["faltan"]:
        if not J.quien_da(mid, cat, idx, A.CACHE):    # si lo tiene el catalogo, armar.py lo suma solo
            faltan.setdefault(a, []).append(f"Le falta otro mod para esta versión: {mid}.")
    for a, de, otro, _, mot in r["incompatibles"]:
        choca.setdefault(a, []).append(f"{de} dice que no anda con {otro}" + (f" ({mot})" if mot else ""))
    return faltan, choca


def _etiqueta_familia(cur, c):
    sub = (cur.get("subfamilias", {}).get(c["familia"]) or {}).get(c.get("sub"))
    return sub or cur["familias"].get(c["familia"])


def de_mundo(cartas, candidatas=(), mundo=None, libro=None):
    """cartas: las que el mundo YA tiene. candidatas: otras, que se juzgan como si se sumaran hoy a ese mundo empezado
    (ahi «pisa el terreno» es «puede joder»; en las puestas es «ojo», porque el terreno ya nacio con ellas)."""
    with _lock:
        cat, cur = A.cargar()
        libro = libro or Libro()
        cartas, candidatas = list(cartas), [c for c in candidatas if c not in cartas]
        if mundo is None:
            mundo = next((w["id"] for w in _mundos() if set(w.get("cartas") or []) == set(cartas)), None)
        por = {c["id"]: c for c in cur["cartas"]}
        _, slugs, _ = A.resolver(cat, cur, [c for c in cartas if c in por])
        es = A.entradas(cat, slugs, False)
        m = _Mundo(es, libro)
        pub, fecha = _publicado(mundo) if mundo else (set(), None)
        faltan, choca = _jars(cat, es)
        fichas = {}
        for cid in cartas + candidatas:
            c = por.get(cid)
            if not c:
                continue
            puesta, mm, fa, ch, sl, cs = cid in cartas, m, faltan, choca, slugs, cartas
            suyos = list(c["mods"])
            if not puesta:
                _, sl, _ = A.resolver(cat, cur, cartas + [cid])
                es2 = A.entradas(cat, sl, False)
                mm, cs = _Mundo(es2, libro), cartas + [cid]
                fa, ch = _jars(cat, es2)
                suyos += [s for s in sl if s not in slugs and s not in suyos]     # lo que arrastra tambien entra al mundo
            tuyo = [mm.por_slug[s] for s in suyos]
            bloquea, avisa = _choques(cat, cur, cs, sl, suyos, cid)
            fichas[cid] = _ficha(
                cid, c["nombre"], c["familia"], _etiqueta_familia(cur, c), c["desc"], [e["nombre"] for e, _, _ in tuyo], [h for _, _, h in tuyo],
                {"nombre": mm.nombre, "orden": mm.orden, "puesta": puesta, "avisos": avisa,
                 "choca": bloquea + [t for e, _, _ in tuyo for t in ch.get(e["archivo"], [])],
                 "faltan": [t for e, _, _ in tuyo for t in fa.get(e["archivo"], [])],
                 "probado": fecha if puesta and all(e["sha1"] in pub for e, _, _ in tuyo) else None,
                 "empieza": mm.texto(mm.guia["cartas"].get(cid)),
                 "mb": round(sum(e["bytes"] for e, _, _ in tuyo) / 1e6, 1)})
        out = {"cartas": fichas, "dimensiones": dimensiones(m), "linea": linea(m)}
        libro.guardar()
        return out


def de_archivo(ruta, cartas=(), nombre=None, familia=None, desc="", libro=None):
    """La ficha de un mod suelto (recien bajado, sin carta) contra las cartas de un mundo."""
    import jars as J
    with _lock:
        cat, cur = A.cargar()
        libro = libro or Libro()
        _, slugs, _ = A.resolver(cat, cur, list(cartas))
        e = {"slug": "suelto:" + os.path.basename(ruta), "nombre": nombre or os.path.basename(ruta), "archivo": os.path.basename(ruta),
             "sha1": A.sha1(ruta), "ruta": ruta, "bytes": os.path.getsize(ruta), "tipo": "mod"}
        es = A.entradas(cat, slugs, False)
        m = _Mundo(es + [e], libro)
        idx, l = J.Indice(A.CACHE, A.CARGADOR), J.leer(ruta, A.CARGADOR)
        da = {"minecraft": A.MC, "neoforge": A.P["cargador_version"]}
        for x in es:
            if x["tipo"] == "mod":
                da.update({k: v for k, v in idx.de(x)["da"].items() if k not in da})
        faltan, avisos, choca = [], [], []
        if ruta.lower().endswith(".jar") and not l["da"]:
            faltan.append("No es un mod de NeoForge: en este mundo no anda.")
        for d in l["deps"]:
            if d["id"] in da or d["id"] in l["da"]:
                if d["id"] == "minecraft" and J.en_rango(A.MC, d["rango"]) is False:
                    faltan.append(f"Es para otra versión de Minecraft ({d['rango']}); la del mundo es {A.MC}.")
            elif d["id"] not in J.DEL_CARGADOR:
                s = J.quien_da(d["id"], cat, idx, A.CACHE)
                if s:
                    avisos.append(f"Necesita además {cat['proyectos'][s]['titulo']}, que se suma solo.")
                else:
                    faltan.append(f"Le falta otro mod para esta versión: {d['id']}.")
        for c in l["choca"]:
            if c["id"] in da and c.get("fuerte") and J.en_rango(da[c["id"]], c["rango"]) is not False:
                choca.append(f"dice que no anda con {c['id']}")
        for x in es:
            if x["tipo"] == "mod":
                choca += [f"{x['nombre']} dice que no anda con él" for c in idx.de(x)["choca"] if c["id"] in l["da"] and c.get("fuerte")]
        idx.guardar()
        f = _ficha(e["slug"], e["nombre"], familia, cur["familias"].get(familia), desc, [e["nombre"]], [m.por_slug[e["slug"]][2]],
                   {"nombre": m.nombre, "orden": m.orden, "puesta": False, "avisos": sorted(set(avisos)), "choca": sorted(set(choca)), "faltan": sorted(set(faltan)),
                    "probado": None, "empieza": None, "mb": round(e["bytes"] / 1e6, 1)})
        libro.guardar()
        return f


def sellar():
    """Escribe en guia.json la receta de hoy de cada cosa nombrada, con todos los mods de los mundos vivos."""
    cat, cur = A.cargar()
    libro, g = Libro(), cargar_guia()
    todas = {c for w in _mundos() if w.get("estado") == "vivo" for c in w.get("cartas") or []}
    ms = []
    for w in _mundos():
        if w.get("estado") == "vivo" and w.get("cartas"):
            ms.append(_Mundo(A.entradas(cat, A.resolver(cat, cur, w["cartas"])[1], False), libro))
    mal = []
    for clase in ("dimensiones", "cartas", "materiales"):
        for k, e in g.get(clase, {}).items():
            sellos = {}
            for i in sorted(set(_COSA.findall(e.get("texto") or ""))):
                r = next((c for c in (m.cosa(i) for m in ms) if c[0]), None)
                if not r:
                    mal.append(f"{k}: {i} no existe")
                elif not i.startswith("minecraft:"):
                    sellos[i] = r[2]
            e["sellos"] = sellos
    if not mal:
        json.dump(g, open(GUIA + ".tmp", "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)
        os.replace(GUIA + ".tmp", GUIA)
    libro.guardar()
    return mal, len(todas)


def _mostrar(r):
    for f in r["cartas"].values():
        print(f"\n== {f['nombre']}  [{f['id']}]  ->  {f['veredicto_texto']}")
        print(f"   {f['desc']}")
        for t in f["motivos"]:
            print(f"   ! {t}")
        print(f"   Impacta en: {f['impacto_texto']}")
        for t in f["trae"]:
            print(f"   - {t}")
        print(f"   Lo ya explorado: {f['toca_texto']}")
        print(f"   Si lo sacás: {f['si_lo_sacas']}")
        print(f"   {f['compatibilidad']}" + (f"  Reglas suyas: {len(f['reglas'])}." if f["reglas"] else ""))
        if f["empieza"]:
            print(f"   Cómo se empieza: {f['empieza']['texto']}" + ("  [A REVISAR]" if f["empieza"]["revisar"] else ""))
    print("\n#### CÓMO SE ENTRA A CADA LUGAR")
    for d in r["dimensiones"]:
        print(f"* {d['nombre']} ({d['mod']}; {d['id']}): {d['texto']}" + (f"  [A REVISAR: {'; '.join(d['por_que'])}]" if d["revisar"] else ""))
    print("\n#### QUÉ MATERIAL SIGUE")
    for n in r["linea"]:
        print(f"{n['nivel'] or '-'}. {n['nombre']}")
        for x in n["materiales"]:
            print(f"     {x['nombre']} ({x['mod']}), {x['que_da']}. {x['como']}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--mundo")
    p.add_argument("--sumar", nargs="*", default=[], help="cartas que no estan en el mundo, juzgadas como si se sumaran")
    p.add_argument("--archivo")
    p.add_argument("--sellar", action="store_true")
    p.add_argument("--json", action="store_true")
    a = p.parse_args()
    if a.sellar:
        mal, n = sellar()
        print("\n".join(mal) or f"sellado ({n} cartas de los mundos vivos)")
        return 1 if mal else 0
    w = next((x for x in _mundos() if x["id"] == a.mundo), None)
    if a.mundo and not (w and w.get("cartas")):
        print(f"el mundo {a.mundo} no existe o no tiene cartas"); return 1
    if a.archivo:
        f = de_archivo(a.archivo, w["cartas"] if w else ())
        r = {"cartas": {f["id"]: f}, "dimensiones": [], "linea": []}
    elif w:
        t = time.time()
        r = de_mundo(w["cartas"], a.sumar, w["id"])
        print(f"({time.time() - t:.1f} s, {Libro.abiertos} archivos abiertos)", file=sys.stderr)
    else:
        p.print_help(); return 1
    print(json.dumps(r, ensure_ascii=False, indent=1)) if a.json else _mostrar(r)
    return 0


if __name__ == "__main__":
    sys.exit(main())
