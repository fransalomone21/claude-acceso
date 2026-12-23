"""Baja una skin por youtuber (API publica de Mojang) a <carpeta>, 64x64, con su nombre, para la biblioteca de Quick Skin
(<instancia>/.minecraft/quickskin/uploads/skins). uso: skins_youtubers.py <carpeta>. Las imagenes no van al repo. Lo que ya esta en la carpeta no se toca.
'w' = la cuenta la da la wiki de QSMP, TortillaLand o Hermitcraft; 'n' = cuenta con su nombre y skin propia."""
import base64, io, json, os, sys, time, urllib.error, urllib.request
from PIL import Image
SEL = """Vegetta777|VEGETTA777|n
Vegetta (QSMP)|VegettaGaymer|w
Willyrex|TheWillyrex|w
Willyrex 2|Willyrex|n
Rubius|elrubius|w
Rubius 2|Rubiu5|n
Luzu|LuzuVlogs|w
AuronPlay|AuronPlay|n
Alexby11|alexby11|n
Fargan|fargan|n
Fargan Iron Man|xFaRgAnx|n
sTaXx|bysTaXx|n
Spreen (Navidad)|SpreenDMC|w
Robleis|Robleis01|w
Carre|carrecraft11|w
Mikecrack|Mikecrack|n
Trollino|Trollino|n
Timba Vk|Timba_Vk|n
Acenix|Acenix|n
Rius Play|RiusPlay|n
RaptorGamer|Raptorgamer|n
Juan Guarnizo|ElJuaniquilador|w
ElMariana|ElMariana|w
Quackity|Quackity|w
Roier|iRoier|w
Missasinfonia|MissaSinf|w
Aldo Geo|aldo_geo|w
Rivers|Riversgg|w
Axozer|aXoZer|w
Ibai|IBAISITOMC|w
IlloJuan|IlloJuan|n
Maximus|Maximus3blog|w
AriGameplays|AriGameplays|w
JuegaGerman|JuegaGerman|n
Fernanfloo|Fernanfloo|n
Bobicraft|Bobicraft|n
Duxorethey|Duxorethey|n
Natalan|Natalan|n
Shadoune|Shadoune666|n
Conterstine|Conterstine|n
Farfadox|Farfadox|n
MasiDeluxe|MasiDeluxe|n
ElRichMC|ElRichMC|n
Dedreviil|dedreviil|n
AgenteMaxo|AgenteMaxo|n
Dylantero|Dylantero|n
ByCalitos|Bycalitos|n
Locochon|Locochon|n
Sparta356|Sparta356|n
Staryuuki|Staryuuki|n
Mayichi|Mayichi|n
Cristinini|Cristinini|w
Nexxuz|NexxuzHD|n
Crisgreen|Crisgreen|n
Coscu|Coscu|n
Goncho|Goncho|n
Brunenger|Brunenger|n
Luisito Comunica|LuisitoComunica|n
Biyin|Biyin_|w
Nia Lakshart|NiaLakshart|w
Elisa Waves|elisawaves|w
SugusSusana|SugusSusana|w
Paracetamor|paracetamor|w
Edurne|Edurnity|w
Violeta G|VioletaG|w
Aroyitt|Aroyitt|w
Lenay|lenay_xo|w
Tina|TeanaKitten|w
Jaiden|JaidenHere|w
Ironmouse|ironmouseparty|w
Niki Nihachu|Nihachu|w
Bagi|oiBagi|w
Baghera (pato)|BagheraJones|w
LDShadowLady|LDShadowLady|w
Shubble (Navidad)|ShubbleYT|w
Stressmonster|Stressmonster101|w
ZombieCleo|ZombieCleo|n
Nissaxter|Nissaxter|n
Ama Blitz|amablitz|n
Zeling|Zeling|n
NimuVT|NimuVT|n
Windygirk|WindyGirk|n
Mictia|Mictia00|n
Danyancat|danyancat|n
Patty Dragona|PattyDragona|n
Suzyroxx|Suzyroxx|n
Andypsx|andypsx|n
Desahogada|desahogada|n
Vicky Palami|vickypalami|n
Kimberly Loaiza|KimberlyLoaiza|n
Julia MineGirl|juliaminegirl|n
Luluca|Luluca|n
Aphmau|Aphmau|n
GeminiTay|GeminiTay|n
iHasCupquake|ihasCupquake|n
StacyPlays|StacyPlays|n
Captain Puffy|CaptainPuffy|n
Hannahxxrose (Navidad)|hannahxxrose|n
FalseSymmetry|falsesymmetry|n
PearlescentMoon|PearlescentMoon|n
Katherine Elizabeth|katherineeliz|n
Yammy|yammy_xox|n
Salems Lady|Salems_Lady|n
Sqaishey (pato)|Sqaishey|n
LaurenZside|laurenzside|n
Amy Lee33|Amy_lee33|n
LilyPichu|LilyPichu|n
Pokimane|pokimane|n
Zoey Proasheck|zoeyproasheck|n
GamingWithJen (vaquita)|gamingwithjen|n
MeganPlays|MeganPlaysMC|n
Aureylian|Aureylian|n
Annie Fuchsia|AnnieFuchsia|n
Teegs (Navidad)|Teegs|n
Soupforeloise|soupforeloise|n"""
UA = {"User-Agent": "skins-familia", "Content-Type": "application/json"}


def pedir(u, d=None):
    for k in range(6):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(u, d, UA), timeout=25))
        except urllib.error.HTTPError as e:
            if e.code != 429 or k == 5:
                raise
            time.sleep(10 * (k + 1))


def bajar(cuenta):
    r = pedir("https://api.minecraftservices.com/minecraft/profile/lookup/bulk/byname", json.dumps([cuenta]).encode())
    if not r:
        return None
    s = pedir("https://sessionserver.mojang.com/session/minecraft/profile/" + r[0]["id"])
    t = json.loads(base64.b64decode(s["properties"][0]["value"]))["textures"].get("SKIN")
    if not t:
        return None
    u = urllib.request.Request(t["url"].replace("http://", "https://"), headers={"User-Agent": "skins-familia"})
    return urllib.request.urlopen(u, timeout=25).read(), (t.get("metadata") or {}).get("model", "classic")


def a64(im):
    """64x32 -> 64x64 como lo hace el juego: brazo y pierna izquierdos espejados; el sombrero opaco entero se borra."""
    im = im.convert("RGBA")
    if im.size != (64, 32):
        return im
    o = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    o.paste(im, (0, 0))
    h = im.crop((32, 0, 64, 16))
    if h.getchannel("A").getextrema()[0] >= 128:
        o.paste((0, 0, 0, 0), (32, 0, 64, 16))
    for sx, dx in ((0, 16), (40, 32)):
        for (a, b, c, d), nx in (((4, 0, 8, 4), 4), ((8, 0, 12, 4), 8), ((0, 4, 4, 16), 8), ((4, 4, 8, 16), 4), ((8, 4, 12, 16), 0), ((12, 4, 16, 16), 12)):
            o.paste(im.crop((sx + a, 16 + b, sx + c, 16 + d)).transpose(Image.FLIP_LEFT_RIGHT), (dx + nx, 48 + b))
    return o


D = sys.argv[1]
os.makedirs(D, exist_ok=True)
res = []
for l in SEL.splitlines():
    nombre, cuenta, q = l.split("|")
    if os.path.exists(os.path.join(D, nombre + ".png")):
        continue
    b = bajar(cuenta)
    time.sleep(0.4)
    if not b:
        print("SIN SKIN:", nombre, cuenta)
        continue
    png, modelo = b
    im = a64(Image.open(io.BytesIO(png)))
    assert im.size == (64, 64), (nombre, im.size)
    im.save(os.path.join(D, nombre + ".png"))
    res.append({"nombre": nombre, "archivo": nombre + ".png", "modelo": modelo, "cuenta": cuenta, "fuente": q})
print(len(res), "nuevas;", sum(e["fuente"] == "w" for e in res), "con la cuenta de la wiki;", sum(e["modelo"] == "slim" for e in res), "slim")
