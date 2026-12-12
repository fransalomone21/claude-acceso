"""Presencia de cada candidato de consola en listas de 'mejores de la plataforma' (texto plano de la pagina)."""
import json, re, sys, urllib.request, html as H

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"
LISTAS = {
 "sega": {"GamesRadar 50": ["https://www.gamesradar.com/best-sega-genesis-games-all-time/"] + [f"https://www.gamesradar.com/best-sega-genesis-games-all-time/{i}/" for i in range(2, 7)],
          "GameSpot 15": ["https://www.gamespot.com/articles/the-15-best-sega-genesis-games-of-all-time/1100-6499840/"]},
 "ps1": {"GamesRadar 25": ["https://www.gamesradar.com/best-psx-games/", "https://www.gamesradar.com/best-psx-games/2/", "https://www.gamesradar.com/best-psx-games/3/"],
         "GameSpot 20": ["https://www.gamespot.com/articles/best-ps1-games-20-must-play-classics/1100-6497079/"]},
 "ps2": {"GamesRadar 25": ["https://www.gamesradar.com/best-ps2-games-all-time/", "https://www.gamesradar.com/best-ps2-games-all-time/2/", "https://www.gamesradar.com/best-ps2-games-all-time/3/"],
         "GameSpot 25": ["https://www.gamespot.com/articles/the-25-best-ps2-games-of-all-time/1100-6499732/"]},
}

def texto(u):
    try:
        req = urllib.request.Request(u, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=25) as r:
            t = r.read().decode("utf-8", "replace")
    except Exception as e:
        return ""
    t = re.sub(r"<script.*?</script>|<style.*?</style>", " ", t, flags=re.S)
    return H.unescape(re.sub(r"<[^>]+>", " ", t)).lower()

def clave(nombre):
    n = re.sub(r"\(.*?\)", "", nombre).split("/")[0].strip().lower()
    n = n.replace("&", "and")
    return n

cands = json.load(open(sys.argv[1], encoding="utf-8"))
corp = {}
for g, ls in LISTAS.items():
    for nom, urls in ls.items():
        txt = " ".join(texto(u) for u in urls).replace("&", "and")
        corp[(g, nom)] = txt
        print(g, nom, len(txt), file=sys.stderr)
out = {}
for c in cands:
    g = c["grupo"]
    if g not in LISTAS:
        continue
    k = clave(c["nombre"])
    hits = [nom for (gg, nom), txt in corp.items() if gg == g and k in txt]
    out[c["nombre"]] = hits
    print(c["nombre"], "->", hits)
json.dump(out, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
