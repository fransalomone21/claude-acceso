"""Lo que le da vida a la app (docs/30 §5; L0-23), del lado de la Casa. Se engancha en app.PARTES. Lo ven y lo usan todos.

  hoy       «¿Qué hacemos hoy?»: tres cosas que ninguno hizo todavia, de los mods de ESE mundo. Dice que, nunca donde
  notas     mensajes entre ellos. Cada nota y cada «la lei» es un hecho con id que no se edita: las Casas se pasan los que les faltan
  semana    lo que hizo cada uno en los ultimos siete dias: las estadisticas de hoy menos las de un respaldo de entonces
  recuerdo  una foto del album de otro dia
  mapa      el mundo en 3D: todo en mapa.py

Lo que guarda vive en MinecraftServer/tienda/vida, nunca en el repo. Se saca borrando este archivo: cada bloque desaparece solo.
"""
import datetime, json, os, random, re, threading, time, uuid, zipfile

import app
import mundos as M
import relevo as R

LIBRES = ("hoy", "notas")
VIDA = os.path.join(M.RAIZ, "vida")
_llave = threading.RLock()

# ============================== ¿Que hacemos hoy? ==============================

# el logro que lo da por hecho | que es | la propuesta, con los nombres que se ven en el juego | el logro que hay que tener antes.
# El logro tiene que existir en un mod de ese mundo (o en Minecraft): si no, no se propone. Nada de donde esta ni de como se consigue.
IDEAS = """
minecraft:story/enter_the_nether | lugar | Cruzar al Nether por primera vez. Lleven comida: allá no hay kiosco |
minecraft:story/cure_zombie_villager | cría | Curar a un aldeano zombi y que vuelva a ser persona |
minecraft:story/enchant_item | hacer | Encantar algo por primera vez |
minecraft:story/shiny_gear | hacer | Que alguno se ponga la primera pieza de armadura de diamante | minecraft:story/mine_diamond
minecraft:nether/find_bastion | lugar | Encontrar un bastión de los piglins y salir caminando | minecraft:story/enter_the_nether
minecraft:nether/ride_strider | cría | Pasear sobre la lava montados en un strider | minecraft:story/enter_the_nether
minecraft:nether/summon_wither | jefe | Invocar al Wither. Después no digan que no avisamos | minecraft:nether/find_fortress
minecraft:nether/create_beacon | hacer | Prender un faro que se vea desde casa | minecraft:nether/summon_wither
minecraft:end/kill_dragon | jefe | Vencer al dragón del End, todos juntos | minecraft:story/enter_the_nether
minecraft:adventure/voluntary_exile | jefe | Bajar al capitán de una patrulla de saqueadores |
minecraft:adventure/hero_of_the_village | jefe | Aguantar un saqueo entero y salvar la aldea | minecraft:adventure/voluntary_exile
minecraft:adventure/trade | hacer | Hacer el primer negocio con un aldeano |
minecraft:adventure/summon_iron_golem | hacer | Armar un gólem de hierro para que cuide la casa |
minecraft:adventure/spyglass_at_parrot | cría | Mirar a un loro con el catalejo. Él también te va a mirar |
minecraft:adventure/play_jukebox_in_meadows | hacer | Poner un disco en una pradera y escucharlo sentados |
minecraft:adventure/minecraft_trials_edition | lugar | Entrar a una cámara de desafíos |
minecraft:adventure/salvage_sherd | lugar | Hacer de arqueólogos: sacar algo con el pincel sin romperlo |
minecraft:husbandry/tame_an_animal | cría | Hacerse amigos de un animal, y ponerle nombre |
minecraft:husbandry/ride_a_boat_with_a_goat | cría | Dar una vuelta en bote con una cabra de copiloto |
minecraft:husbandry/axolotl_in_a_bucket | cría | Traerse un ajolote en un balde |
minecraft:husbandry/tadpole_in_a_bucket | cría | Criar ranas: empieza con un renacuajo en un balde |
minecraft:husbandry/allay_deliver_item_to_player | cría | Encontrar un allay y que les traiga algo |
minecraft:husbandry/feed_snifflet | cría | Criar un sniffer desde el huevo |
minecraft:husbandry/make_a_sign_glow | hacer | Hacer un cartel que brille de noche, con el nombre de la casa |
minecraft:husbandry/repair_wolf_armor | cría | Un lobo con armadura, y arreglársela cuando se le rompa | minecraft:husbandry/tame_an_animal
ad_astra:rocket_science | hacer | Armar la Nasa Workbench, el banco donde nacen los cohetes |
ad_astra:tier_1_rocket | hacer | Construir el primer cohete (Tier 1 Rocket) | ad_astra:rocket_science
ad_astra:astronaut | hacer | Hacerse el traje de astronauta: sin eso, arriba no se respira |
ad_astra:moon | lugar | Pisar la Luna | ad_astra:tier_1_rocket
ad_astra:moon_cheese | comida | Comprobar si la Luna es de queso | ad_astra:moon
ad_astra:rover | hacer | Construir un rover y darse una vuelta | ad_astra:moon
ad_astra:mars | lugar | Llegar a Marte | ad_astra:moon
ad_astra:venus | lugar | Llegar a Venus. No hace falta llevar abrigo | ad_astra:mars
ad_astra:solar_panel | hacer | Poner el primer panel solar en el techo |
ad_astra:dj | hacer | Hacer una Radio para la casa |
betterdungeons:spider_dungeon | lugar | Meterse en una cueva de arañas |
betterdungeons:skeleton_dungeon | lugar | Entrar a una fortaleza de los no muertos |
betterdungeons:zombie_dungeon | lugar | Poner un pie en una catacumba, y volver a sacarlo |
lootr:10loot | lugar | Abrir diez cofres de botín. Cada uno tiene el suyo: no hay que pelearse |
lootr:25loot | lugar | Llegar a los veinticinco cofres de botín | lootr:10loot
friendsandfoes:adventure/complete_hide_and_seek_game | cría | Jugar a las escondidas con un Rascal y encontrarlo tres veces |
friendsandfoes:adventure/summon_copper_golem | hacer | Darle vida a un Golem de cobre |
friendsandfoes:adventure/kill_iceologer | jefe | Vencer a un Iceólogo |
friendsandfoes:adventure/kill_illusioner | jefe | Vencer al Ilusionista, si es que es el de verdad |
friendsandfoes:husbandry/shear_a_moobloom | cría | Esquilar un Moobloom: es una vaca, pero con flores |
friendsandfoes:husbandry/tame_a_glare | cría | Domar un Glare, que se queja de la oscuridad |
friendsandfoes:nether/kill_wildfire | jefe | Vencer al Wildfire | minecraft:story/enter_the_nether
naturalist:husbandry/feed_bear_honeycomb | cría | Darle panal a un oso, con cariño y con distancia |
naturalist:husbandry/feed_hippo_melon | cría | Criar hipopótamos. Les gusta la sandía |
naturalist:husbandry/ride_giraffe_with_map | cría | Mirar el mapa desde arriba de una jirafa |
mobs_of_mythology:tame_basilisk | cría | Domar un Basilisk. Sí, a esa cosa |
biomeswevegone:biomeswevegone/adventure/little_house_on_the_prairie | lugar | Encontrar las casitas de la pradera |
biomeswevegone:biomeswevegone/adventure/true_traveler | lugar | Conocer todas las aldeas nuevas |
biomeswevegone:biomeswevegone/husbandry/johnny_appleseed | comida | Juntar los tres tipos de manzana |
biomeswevegone:biomeswevegone/husbandry/just_like_grandmas | comida | Hacer las dos tartas nuevas, como las de la abuela |
farmersdelight:main/place_cooking_pot | comida | Poner una Olla y cocinar algo que no sea pan |
farmersdelight:main/place_skillet | comida | Hacer algo a la Sartén |
farmersdelight:main/eat_nourishing_food | comida | Comerse un plato de los que llenan de verdad |
farmersdelight:main/plant_rice | comida | Plantar arroz |
farmersdelight:main/get_ham | comida | Conseguir un jamón. La picada va por cuenta de ustedes |
farmersdelight:main/place_feast | comida | Servir un banquete en la mesa y comer juntos | farmersdelight:main/place_cooking_pot
farmersdelight:main/hit_raider_with_rotten_tomato | hacer | Tirarle un tomate podrido a un saqueador |
farm_and_charm:main/place_chicken_coop | cría | Armarles un gallinero (Chicken Coop) a las gallinas |
farm_and_charm:main/place_feeding_trough | cría | Ponerles un comedero (Feeding Trough) a los animales |
farm_and_charm:main/place_water_sprinkler | hacer | Poner un regador (Water Sprinkler) en la huerta |
farm_and_charm:main/place_roaster | comida | Asar algo en el Roaster |
farm_and_charm:main/campfire_meats | comida | Hacer un asadito a la fogata |
vinery:main/the_first_press | hacer | Poner la primera Prensa de manzanas |
vinery:main/juice_it_up | comida | Pisar uvas en una olla, como corresponde |
vinery:main/the_noble_drop | comida | Hacer el primer vino de la casa. Espera incluida | vinery:main/juice_it_up
herbalbrews:main/drink_coffee | comida | Tomarse un café hecho por ustedes |
herbalbrews:main/place_tea_kettle | comida | Poner la pava (Tea Kettle) |
herbalbrews:main/find_lavender | lugar | Encontrar lavanda |
herbalbrews:main/witching_time | hacer | Conseguir un sombrero de bruja (Witch Hat) y usarlo todo el día |
meadow:main/find_meadow | lugar | Encontrar la pradera alpina |
meadow:main/get_cheese | comida | Hacer el primer queso |
meadow:main/place_straw_bed | hacer | Dormir una noche en una Cama de paja, y levantarse con la espalda rota |
meadow:main/spyglass_at_buffalo | cría | Espiar a un Búfalo de agua con el catalejo |
block_factorys_bosses:kill_yeti | jefe | Vencer a Skor, el yeti |
block_factorys_bosses:kill_sandworm | jefe | Vencer a Sirok, el gusano de arena |
block_factorys_bosses:kill_kraken | jefe | Vencer a Nerakyss, el kraken |
block_factorys_bosses:kill_underworld_knight | jefe | Vencer a Helvar, el caballero del inframundo | minecraft:story/enter_the_nether
block_factorys_bosses:kill_dragon | jefe | Vencer a Ashlord, el dragón infernal | block_factorys_bosses:kill_yeti
born_in_chaos_v1:wrong_santa | jefe | Vencer al Krampus, el Papá Noel equivocado |
born_in_chaos_v1:arachnophobes_nightmare | jefe | Vencer a la Spiders Mother |
born_in_chaos_v1:lifeturnedouttobeacomedy | jefe | Vencer al Zombie Clown, que no da risa |
born_in_chaos_v1:horrorofthe_depths | jefe | Pescar problemas: vencer al Glutton Fish |
born_in_chaos_v1:pumpkin_sir | jefe | Vencer a Sir Pumpkinhead |
born_in_chaos_v1:pumpkin_lord | jefe | Vencer a Lord Pumpkinhead, el jefe de las calabazas | born_in_chaos_v1:pumpkin_sir
born_in_chaos_v1:dismantledto_bones | jefe | Vencer al Supreme Bonescaller |
aether:enter_aether | lugar | Subir al Aether |
aether:incubate_moa | cría | Incubar un huevo de Moa y criar al pichón | aether:enter_aether
aether:mount_phyg | cría | Volar montados en un Cerdaso | aether:enter_aether
aether:bronze_dungeon | jefe | Vencer al Jefe de Bronce del Aether | aether:enter_aether
aether:silver_dungeon | jefe | Vencer al jefe plateado del Aether | aether:bronze_dungeon
undergarden:undergarden/enter_undergarden | lugar | Bajar al Undergarden |
undergarden:undergarden/kill_forgotten_guardian | jefe | Vencer a un Guardián Olvidado | undergarden:undergarden/enter_undergarden
undergarden:undergarden/underbeans | comida | Probar los porotos del Undergarden | undergarden:undergarden/enter_undergarden
the_bumblezone:beehemoth/tamed_beehemoth | cría | Domar un Abejorroth: una abeja, pero tamaño colectivo |
the_bumblezone:beds/sleep_in_bed | lugar | Dormir una noche en la dimensión de las abejas |
eternal_starlight:enter_starlight | lugar | Conocer la dimensión de las estrellas (Starlight) |
eternal_starlight:kill_golem | jefe | Vencer al Starlight Golem | eternal_starlight:enter_starlight
deeperdarker:main/find_ancient_city | lugar | Encontrar una ciudad antigua y hablar bajito |
graveyard:graveyard/haunted_house | lugar | Aceptar la invitación a tomar el té en la casa embrujada |
graveyard:graveyard/crypt | lugar | Encontrar una cripta |
dungeons_arise:find_lighthouse | lugar | Llegar a un faro abandonado |
dungeons_arise:find_undead_pirate_ship | lugar | Encontrar un barco pirata con la tripulación todavía a bordo |
dungeons_arise:find_wishing_well | lugar | Encontrar un pozo de los deseos y pedir uno cada uno |
dungeons_arise:find_mushroom_village | lugar | Encontrar una aldea de hongos |
cataclysm:find_acropolis | lugar | Encontrar la Acrópolis |
cataclysm:kill_monstrosity | jefe | Vencer a la monstruosidad de netherita | minecraft:story/enter_the_nether
cataclysm:kill_ignis | jefe | Vencer a Ignis | cataclysm:kill_monstrosity
mowziesmobs:kill_frostmaw | jefe | Despertar a Frostmaw. O mejor, dejarlo dormir y pensarlo |
mowziesmobs:kill_ferrous_wroughtnaut | jefe | Vencer al caballero de hierro forjado |
mowziesmobs:kill_umvuthi | jefe | Vencer a Umvuthi, el ave solar |
legendary_monsters:defeat_skeletosaurus | jefe | Vencer al Esqueletosaurio |
legendary_monsters:defeat_overgrown_colossus | jefe | Vencer al Coloso Cubierto |
aquamirae:adventure/find_ice_maze | lugar | Entrar al Laberinto de hielo |
bosses_of_mass_destruction:adventure/night_lich_defeat | jefe | Vencer al Night Lich |
exposure:adventure/family_portrait | hacer | Sacarse el retrato familiar: ustedes y un gato |
exposure:adventure/spotlight | hacer | Sacarse una selfie con la cámara |
beachparty:main/build_a_tower | hacer | Hacer un castillo de arena, y después agrandarlo |
beachparty:main/get_any_cocktail | comida | Prepararse un trago en la playa |
supplementaries:husbandry/soap | comida | Que alguno pruebe el jabón. En el juego, nada más |
guardvillagers:adventure/recruit_guard | hacer | Reclutar un guardia para la aldea |
crabbersdelight:main/they_pay_me_in_woims | hacer | Criar lombrices para la pesca |
brewinandchewin:main/brew_drink | comida | Fermentar una bebida en el barril |
"""


def ideas():
    out = []
    for l in IDEAS.strip().splitlines():
        i, tipo, texto, antes = (x.strip() for x in (l + " ").split("|"))
        out.append({"id": i, "tipo": tipo, "texto": texto, "antes": antes or None})
    return out


_logros = {}   # sello del mundo -> {id del logro: el mod que lo trae}


def logros_de(m):
    """Los logros que existen en los mods de ese mundo, leidos de cada archivo (el del server o el guardado)."""
    k = (m["id"], M.sello(m["id"]))
    if k not in _logros:
        out = {}
        for e in (app._leer_json(M.lista_de(m["id"]), {}) or {}).get("mods", []):
            f = next((f for f in (os.path.join(M.carpeta(m), "mods", e["archivo"]), os.path.join(M.RAIZ, "cache", e["archivo"])) if os.path.isfile(f)), None)
            if e.get("tipo", "mod") != "mod" or not f:
                continue
            try:
                with zipfile.ZipFile(f) as z:
                    for n in z.namelist():
                        x = re.fullmatch(r"data/([^/]+)/advancement/(.+)\.json", n)
                        if x and x[1] != "minecraft":
                            out[f"{x[1]}:{x[2]}"] = e["nombre"]
            except (OSError, zipfile.BadZipFile):
                continue
        for v in [x for x in _logros if x[0] == m["id"]]:
            _logros.pop(v)
        _logros[k] = out
    return _logros[k]


def _nombres(m):
    return {u["uuid"]: u["name"] for u in app._json(m, "usercache.json")}


def hechos_de(m):
    """{logro: [quienes lo tienen]} de todos los jugadores de ese mundo."""
    d, nombres, out = os.path.join(M.carpeta(m), m["nivel"], "advancements"), _nombres(m), {}
    for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        for k, v in app._leer_json(os.path.join(d, f), {}).items():
            if isinstance(v, dict) and v.get("done"):
                out.setdefault(k, []).append(nombres.get(f[:-5], "alguien"))
    return out


def hoy(m, otra=None, fecha=None):
    """Las tres de hoy. Se eligen una vez por dia (fecha + mundo: a los dos les tocan las mismas) y quedan anotadas: la que cumplen
    se queda, tildada. otra: el id de la que no les gusto."""
    fecha = fecha or time.strftime("%Y-%m-%d")
    f, hay, hechos = os.path.join(VIDA, m["id"], "hoy.json"), logros_de(m), hechos_de(m)
    todas = {i["id"]: i for i in ideas() if i["id"] in hay or i["id"].startswith("minecraft:")}
    orden = sorted(todas)
    random.Random(f"{fecha} {m['id']}").shuffle(orden)

    def elegir(quedan, vistas):
        """La primera que sirve, de otro tipo y de otro mod que las que quedan; si no hay, de otro tipo; si no, cualquiera."""
        libres = [i for i in orden if i not in hechos and i not in vistas and i not in quedan and (not todas[i]["antes"] or todas[i]["antes"] in hechos)]
        tipos, mods = {todas[i]["tipo"] for i in quedan}, {i.split(":")[0] for i in quedan}
        de_otro_tipo = [i for i in libres if todas[i]["tipo"] not in tipos]
        return next(iter([i for i in de_otro_tipo if i.split(":")[0] not in mods] or de_otro_tipo or libres), None)

    with _llave:
        e = app._leer_json(f, {})
        antes = json.dumps(e)
        if e.get("fecha") != fecha:
            e = {"fecha": fecha, "son": [], "vistas": []}
        e["son"] = [i for i in e["son"] if i in todas]   # cambiaron los mods en el dia
        if otra is not None:
            if otra not in e["son"] or otra in hechos:
                raise M.Error("Ésa ya no está en la lista.")
            n, quedan = e["son"].index(otra), [i for i in e["son"] if i != otra]
            nueva = elegir(quedan, e["vistas"] + [otra])
            if not nueva:   # ya las vieron todas: vuelven a empezar, menos la que acaban de sacar
                e["vistas"] = []
                nueva = elegir(quedan, [otra])
            if not nueva:
                raise M.Error("No quedan otras para proponer: ¡hicieron todo!")
            e["vistas"].append(otra)
            e["son"][n] = nueva
        while len(e["son"]) < 3 and (i := elegir(e["son"], e["vistas"])):
            e["son"].append(i)
        if json.dumps(e) != antes:
            app._escribir_json(f, e)
    return {"hoy": [{"id": i, "tipo": todas[i]["tipo"], "texto": todas[i]["texto"], "mod": hay.get(i, "Minecraft"), "hizo": hechos.get(i, [])} for i in e["son"]]}


# ============================== Notitas ==============================

NOTAS = os.path.join(VIDA, "notas.json")
LARGO = 280
_ultima = [0.0]


def _notas():
    return app._leer_json(NOTAS, [])


def _vale(h):
    """Un hecho que llega de la otra Casa: con la forma que tiene que tener, o no entra."""
    if not isinstance(h, dict):
        return False
    texto = lambda k, n: isinstance(h.get(k), str) and 0 < len(h[k]) <= n
    if not texto("id", 80) or not texto("quien", 16) or not texto("cuando", 20):
        return False
    if h.get("que") == "nota":
        return texto("texto", LARGO) and isinstance(h.get("para"), str) and len(h["para"]) <= 16 and (h.get("abrir") is None or bool(re.fullmatch(r"\d{4}-\d\d-\d\d", str(h["abrir"]))))
    return h.get("que") in ("leida", "sacada") and texto("nota", 80)


def sumar(nuevos):
    """Junta por id: lo que ya esta no se toca. Devuelve cuantos entraron."""
    with _llave:
        l = _notas()
        ids, n = {h["id"] for h in l}, len(l)
        for h in nuevos:
            if _vale(h) and h["id"] not in ids:
                ids.add(h["id"])
                l.append({k: h[k] for k in ("id", "que", "quien", "cuando", "para", "texto", "abrir", "nota") if h.get(k) is not None})
        if len(l) > n:
            app._escribir_json(NOTAS, l)
        return len(l) - n


def pasar_notas(ya=False):
    """Con cada vecina que conteste: le doy todo lo mio, me quedo con lo que me faltaba. En segundo plano: nadie espera por esto."""
    if not ya and time.time() - _ultima[0] < 30:
        return
    _ultima[0] = time.time()

    def ir():
        for v in (R.casa() or {}).get("vecinas", []):
            try:
                if R.vista(v["casa"]) or R.mirar(v["casa"]):
                    code, r = R._pedir(R._hosts[v["casa"]], "/api/app/nuevo/notas", {"hechos": _notas()}, tope=10)
                    if code == 200:
                        sumar(r.get("hechos", []))
            except (OSError, KeyError, ValueError):
                pass   # la otra apagada, o con la app de antes: queda para la proxima
    threading.Thread(target=ir, daemon=True).start()


def gente(menos=""):
    """A quien se le puede escribir: los que entraron a un mundo vivo y los que abrieron la app alguna vez."""
    out = {}
    for n in [u["name"] for m in M.leer() if m["estado"] == "vivo" for u in app._json(m, "usercache.json")] + [c["quien"] for c in app.compus() if c["quien"]]:
        out.setdefault(n.lower(), n)
    out.pop(menos.lower(), None)
    return sorted(out.values(), key=str.lower)


def notas(quien, fecha=None):
    """Lo que ve uno: las que le dejaron y no leyo, las que todavia no se abren (de quien y cuando, sin el texto) y las suyas."""
    fecha, yo, l = fecha or time.strftime("%Y-%m-%d"), (quien or "").lower(), _notas()
    sacadas, leyeron = {h["nota"] for h in l if h["que"] == "sacada"}, {}
    for h in l:
        if h["que"] == "leida":
            leyeron.setdefault(h["nota"], []).append(h["quien"])
    r = {"nuevas": [], "cerradas": [], "mias": [], "gente": gente(quien or "")}
    for n in sorted((h for h in l if h["que"] == "nota" and h["id"] not in sacadas), key=lambda h: h["cuando"], reverse=True):
        cerrada, suyos = bool(n.get("abrir")) and n["abrir"] > fecha, leyeron.get(n["id"], [])
        if n["quien"].lower() == yo:
            r["mias"].append(dict({k: n.get(k) for k in ("id", "para", "texto", "cuando", "abrir")}, leyeron=suyos, cerrada=cerrada))
        elif yo and n["para"].lower() in ("", yo) and yo not in [x.lower() for x in suyos]:
            if cerrada:
                r["cerradas"].append({"id": n["id"], "de": n["quien"], "abrir": n["abrir"]})
            else:
                r["nuevas"].append({"id": n["id"], "de": n["quien"], "texto": n["texto"], "cuando": n["cuando"], "para": n["para"]})
    r["mias"] = r["mias"][:12]
    return r


def dejar(quien, p):
    texto = re.sub(r"[^\S\n]+", " ", re.sub(r"[\x00-\x08\x0b-\x1f\x7f]", "", str(p.get("texto") or ""))).strip()
    para, abrir = str(p.get("para") or ""), p.get("abrir") or None
    if not texto:
        raise M.Error("La notita está vacía.")
    if len(texto) > LARGO:
        raise M.Error(f"Entran {LARGO} letras y tiene {len(texto)}.")
    if para and para.lower() not in [g.lower() for g in gente(quien)]:
        raise M.Error(f"No conozco a {para}: tiene que haber entrado al mundo o abierto la app alguna vez.")
    cuando = "cuando abra la app" if para else "cuando abran la app"
    if abrir:
        try:
            d = datetime.date.fromisoformat(str(abrir))
        except ValueError:
            raise M.Error("Esa fecha no existe.")
        if not 0 < (d - datetime.date.today()).days <= 731:
            raise M.Error("La fecha para abrirla va de mañana a dos años.")
        abrir, cuando = d.isoformat(), f"el {d.day}/{d.month}/{d.year}"
    sumar([{"id": uuid.uuid4().hex, "que": "nota", "quien": quien, "cuando": time.strftime("%Y-%m-%d %H:%M"), "para": para, "texto": texto, "abrir": abrir}])
    return f"Listo: {para + ' la ve' if para else 'todos la ven'} {cuando}."


def notas_post(quien, p):
    if "hechos" in p:   # la otra Casa
        suyos = {h.get("id") for h in p["hechos"] if isinstance(h, dict)}
        sumar(p["hechos"])
        return {"hechos": [h for h in _notas() if h["id"] not in suyos]}
    quien = (quien or "").strip()[:16]
    if not quien:
        raise M.Error("Elegí primero quién juega.")
    que = "leida" if p.get("leida") else "sacada" if p.get("sacar") else None
    if que:
        i = str(p.get("leida") or p.get("sacar"))
        n = next((h for h in _notas() if h["id"] == i and h["que"] == "nota"), None)
        if not n:
            raise M.Error("Esa notita ya no está.")
        if que == "sacada" and n["quien"].lower() != quien.lower():
            raise M.Error("La saca el que la escribió.")
        sumar([{"id": f"{que}-{i}-{quien.lower()}", "que": que, "quien": quien, "cuando": time.strftime("%Y-%m-%d %H:%M"), "nota": i}])
        dijo = "Leída." if que == "leida" else "Sacada: ya no la ve nadie."
    else:
        dijo = dejar(quien, p)
    pasar_notas(ya=True)
    return dijo


# ============================== Esta semana ==============================

PISO = {"minecraft:story/enter_the_nether": "conoció el Nether", "minecraft:story/enter_the_end": "llegó al End", "minecraft:end/kill_dragon": "venció al dragón del End", "ad_astra:moon": "pisó la Luna",
        "ad_astra:mars": "pisó Marte", "ad_astra:venus": "pisó Venus", "ad_astra:tier_1_rocket": "construyó un cohete", "aether:enter_aether": "subió al Aether", "undergarden:undergarden/enter_undergarden": "bajó al Undergarden",
        "minecraft:nether/summon_wither": "invocó al Wither", "minecraft:husbandry/tame_an_animal": "se hizo amigo de un animal"}


def numeros(carpeta):
    """{uuid: {km, muertes, bichos, picados, siestas, saltos, cofres, horas}} de una carpeta stats."""
    out = {}
    for f in os.listdir(carpeta) if os.path.isdir(carpeta) else []:
        s = app._leer_json(os.path.join(carpeta, f), {}).get("stats", {})
        c = {k.split(":")[1]: v for k, v in s.get("minecraft:custom", {}).items()}
        out[f[:-5]] = {"km": sum(v for k, v in c.items() if k.endswith("_one_cm") and "fall" not in k) / 100000, "muertes": c.get("deaths", 0), "bichos": c.get("mob_kills", 0), "picados": sum(s.get("minecraft:mined", {}).values()),
                       "siestas": c.get("sleep_in_bed", 0), "saltos": c.get("jump", 0), "cofres": c.get("open_chest", 0), "horas": c.get("play_time", 0) / 72000}
    return out


def ahora_de(m):
    """Los numeros de este momento y los logros con su fecha, y de paso la foto del dia: dentro de una semana es el «antes»."""
    nivel = os.path.join(M.carpeta(m), m["nivel"])
    n, nombres, d = numeros(os.path.join(nivel, "stats")), _nombres(m), os.path.join(nivel, "advancements")
    f = os.path.join(VIDA, m["id"], "dias", time.strftime("%Y-%m-%d") + ".json")
    if n and not os.path.exists(f):
        app._escribir_json(f, n)
    for u, x in n.items():
        x["nombre"] = nombres.get(u)
        x["logros"] = {k: max((v.get("criteria") or {"": ""}).values())[:10] for k, v in app._leer_json(os.path.join(d, u + ".json"), {}).items() if k in PISO and isinstance(v, dict) and v.get("done")}
    return n


def antes_de(m, hoy_):
    """(fecha, numeros) de hace siete dias: lo mas nuevo que tenga al menos siete; si no hay, lo mas viejo de dos dias o mas."""
    hay = {}
    d = os.path.join(M.RESPALDOS, m["id"])
    for x in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        f, s = re.search(r"(\d{4})(\d\d)(\d\d)", x), os.path.join(d, x, "mundo", "stats")
        if f and os.path.isdir(s):
            hay["-".join(f.groups())] = s
    d = os.path.join(VIDA, m["id"], "dias")
    for x in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        hay.setdefault(x[:-5], os.path.join(d, x))
    dias = lambda f: (hoy_ - datetime.date.fromisoformat(f)).days
    de_siete, de_dos = [f for f in hay if dias(f) >= 7], [f for f in hay if 2 <= dias(f) < 7]
    f = max(de_siete) if de_siete else min(de_dos) if de_dos else None
    return (f, numeros(hay[f]) if os.path.isdir(hay[f]) else app._leer_json(hay[f], {})) if f else (None, {})


def _veces(n):
    return "una vez" if n == 1 else f"{n} veces"


_miles = lambda n: f"{n:,}".replace(",", ".")
PREMIOS = [("siestas", "Premio a la marmota", lambda n: f"durmió {_veces(n)}", 3), ("saltos", "Premio pata de conejo", lambda n: f"{_miles(n)} saltos", 200), ("cofres", "Premio al que revisa todo", lambda n: f"abrió {n} cofres", 15),
           ("picados", "Premio al topo", lambda n: f"{_miles(n)} bloques picados", 200)]


def resumir(ahora, antes, desde, semilla=""):
    """Las frases. Uno que no jugo no aparece; si no jugo nadie, no hay nada que contar."""
    r = []
    for u, x in ahora.items():
        v = antes.get(u, {})
        d = {k: x[k] - v.get(k, 0) for k in ("km", "muertes", "bichos", "picados", "siestas", "saltos", "cofres", "horas")}
        if not x.get("nombre") or d["horas"] < 0.2 or min(d.values()) < 0:   # menos que antes: el mundo volvio a una copia
            continue
        km = round(d["km"])
        partes = [f"anduvo {km} km" + (", más que una maratón" if km >= 43 else "")] if km else []
        partes += [f"venció a {d['bichos']} bichos"] if d["bichos"] > 1 else [f"picó {_miles(d['picados'])} bloques"] if d["picados"] > 20 else []
        partes += [f"se murió {_veces(d['muertes'])}"] if d["muertes"] else ["no se murió ni una vez"] if d["horas"] >= 1 else []
        partes += [PISO[k] for k in PISO if x.get("logros", {}).get(k, "") >= desde][:2]
        if partes:
            r.append({"nombre": x["nombre"], "horas": round(d["horas"], 1), "texto": partes[0] if len(partes) == 1 else ", ".join(partes[:-1]) + " y " + partes[-1], "d": d})
    r.sort(key=lambda x: -x["horas"])
    premio, ps = None, list(PREMIOS)
    random.Random(semilla).shuffle(ps)
    for k, nombre, frase, minimo in ps if len(r) > 1 else []:
        a, b = sorted(r, key=lambda x: -x["d"][k])[:2]
        if a["d"][k] >= minimo and a["d"][k] > b["d"][k]:
            premio = f"{nombre}: {a['nombre']}, {frase(a['d'][k])}."
            break
    return {"desde": desde, "gente": [{k: x[k] for k in ("nombre", "horas", "texto")} for x in r], "premio": premio} if r else {}


def semana(m, crudo=False):
    if crudo:
        return {"ahora": ahora_de(m)}
    hoy_, ahora = datetime.date.today(), None
    try:   # el server anda en la otra: los numeros de ahora los tiene ella; los de antes, los respaldos de aca
        ahora = (_alla(m, "semana?crudo=1") or {}).get("ahora")
    except M.Error:
        pass
    ahora = ahora or ahora_de(m)
    desde, antes = antes_de(m, hoy_)
    return resumir(ahora, antes, desde, f"{hoy_.isocalendar()[:2]} {m['id']}") if desde else {}


# ============================== Hace un mes ==============================

def recuerdo(m, hoy_=None):
    """Una foto de otro dia: si hay una de hace justo un mes (o dos, o un ano), esa; si no, una de hace mas de una semana. Una por dia."""
    hoy_, fotos = hoy_ or datetime.date.today(), []
    for x in app.album(m)["fotos"]:
        try:
            fotos.append((datetime.date.fromisoformat(x["cuando"][:10]), x))
        except ValueError:
            pass
    meses = lambda d: (hoy_.year - d.year) * 12 + hoy_.month - d.month
    justas = [(d, x) for d, x in fotos if d.day == hoy_.day and meses(d) >= 1]
    sirven = justas or [(d, x) for d, x in fotos if (hoy_ - d).days > 7]
    if not sirven:
        return {}
    d, x = random.Random(f"{hoy_} {m['id']}").choice(sorted(sirven, key=lambda p: p[1]["id"]))
    n = meses(d)
    hace = f"Hace {(hoy_ - d).days} días" if not justas else "Hace un mes" if n == 1 else "Hace un año" if n == 12 else f"Hace {n // 12} años" if n % 12 == 0 else f"Hace {n} meses"
    return {"foto": x, "hace": hace}


# ============================== la puerta ==============================

def _alla(m, que, cuerpo=None):
    """La otra Casa, si el server de ese mundo anda ahi: ella tiene los logros y las estadisticas de ahora. None: es cosa de aca."""
    v, _ = R._vecina_prendida(m["id"], fresco=cuerpo is not None)
    if not v or M.escucha(m["puerto"]):
        return None
    try:
        code, r = R._pedir(R._hosts[v], f"/api/app/{m['id']}/{que}", cuerpo, tope=15)
    except OSError:
        raise M.Error(f"{R.nombre_de(v)} no contesta")
    if code != 200:
        raise M.Error(r.get("motivo") or f"{R.nombre_de(v)} contestó {code}")
    return r


def get(m, que, q):
    if que == "notas":
        pasar_notas()
        return notas(q.get("quien"))
    if m is None:
        raise M.Error("Primero tiene que existir el mundo.")
    if que == "hoy":
        try:
            return _alla(m, "hoy") or hoy(m)
        except M.Error:   # la otra tiene la app de antes: con la copia de aca alcanza para proponer
            return hoy(m)
    if que == "semana":
        return semana(m, bool(q.get("crudo")))
    if que == "recuerdo":
        return recuerdo(m)
    if que == "mapa":
        try:
            import mapa
        except ModuleNotFoundError:   # sacaron el mapa: el bloque no aparece
            return {}
        return mapa.get(m)
    raise M.Error("Esto todavía no está.")


def post(mid, que, p, log):
    if que == "notas":
        return notas_post(p.get("quien"), p)
    if que == "hoy":
        m, r = M.uno(mid), None
        try:
            r = _alla(m, "hoy", {"quien": p.get("quien"), "otra": p.get("otra")})
        except M.Error as e:
            if "todavía no está" not in str(e):
                raise
        return r or hoy(m, otra=str(p.get("otra")))
    raise M.Error("Esto todavía no está.")
