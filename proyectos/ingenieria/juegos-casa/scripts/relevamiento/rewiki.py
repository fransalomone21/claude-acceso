import json, sys, time, re, urllib.parse, urllib.request
UA = "juegos-casa-relevamiento/0.1 (investigacion personal)"
ALT = {"Spyro the Dragon": "Spyro the Dragon (video game)", "Hedgewars": "Hedgewars", "Stumble Guys": "Stumble Guys",
       "Demon's Souls": "Demon's Souls (2009 video game)", "DDraceNetwork": "Teeworlds"}

def wiki(page):
    u = "https://en.wikipedia.org/w/api.php?action=parse&prop=wikitext&format=json&formatversion=2&redirects=1&page=" + urllib.parse.quote(page)
    for i in range(4):
        try:
            req = urllib.request.Request(u, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=30) as r:
                j = json.loads(r.read().decode("utf-8", "replace"))
            break
        except Exception as e:
            time.sleep(5 * (i + 1))
    else:
        return {"wiki_error": "sin respuesta"}
    if "error" in j:
        return {"wiki_error": j["error"].get("code")}
    w = j["parse"]["wikitext"]
    out = {"wiki_page": j["parse"]["title"], "wiki_error": None}
    for k in ("MC", "GR", "Fam", "EGM", "GSpot", "IGN"):
        m = re.search(r"\|\s*" + k + r"\s*=\s*([^\n|]+)", w)
        if m:
            v = re.sub(r"<ref.*", "", m.group(1), flags=re.S)
            v = re.sub(r"\{\{[^}]*\}\}|\[\[|\]\]|'''|<br\s*/?>|\s+", " ", v).strip()
            out[k] = v[:80]
    return out

r = json.load(open(sys.argv[1], encoding="utf-8"))
for x in r:
    if x.get("wiki_error") or x["nombre"] in ALT or x["grupo"] in ("sega", "ps1", "ps2", "ps3"):
        page = ALT.get(x["nombre"], x.get("wiki"))
        if not page:
            continue
        x.update(wiki(page))
        print(x["nombre"], {k: x.get(k) for k in ("MC", "GR", "Fam", "EGM", "GSpot", "IGN", "wiki_error")}, flush=True)
        time.sleep(1.5)
json.dump(r, open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
