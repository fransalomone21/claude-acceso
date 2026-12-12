"""Relevamiento de juegos candidatos: Wikipedia (MC/GR del template Video game reviews),
Steam (precio AR, metacritic propio), SteamSpy (reseñas), GOG (precio AR).
Salida: relevamiento.json"""
import json, re, sys, time, urllib.parse, urllib.request

UA = "juegos-casa-relevamiento/0.1 (investigacion personal)"

def get(url, tries=3):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=25) as r:
                return r.read().decode("utf-8", "replace")
        except Exception as e:
            err = e
            time.sleep(2)
    return None

def wiki(page):
    if not page:
        return {}
    u = "https://en.wikipedia.org/w/api.php?action=parse&prop=wikitext&format=json&formatversion=2&redirects=1&page=" + urllib.parse.quote(page)
    t = get(u)
    if not t:
        return {"wiki_error": "sin respuesta"}
    try:
        j = json.loads(t)
    except Exception:
        return {"wiki_error": "json"}
    if "error" in j:
        return {"wiki_error": j["error"].get("code")}
    w = j["parse"]["wikitext"]
    out = {"wiki_page": j["parse"]["title"]}
    for k in ("MC", "GR", "OC", "Fam", "IGN"):
        m = re.search(r"\|\s*" + k + r"\s*=\s*([^\n|]+(?:\n\s*(?:<br\s*/?>|\*)[^\n|]+)*)", w)
        if m:
            v = re.sub(r"<ref[^>]*?/>|<ref.*?</ref>|<ref[^>]*>.*", "", m.group(1), flags=re.S)
            v = re.sub(r"\{\{[^}]*\}\}|\[\[|\]\]|'''|<br\s*/?>|\s+", " ", v).strip()
            out[k] = v[:90]
    return out

def steam_search(term):
    t = get("https://store.steampowered.com/api/storesearch/?cc=ar&l=english&term=" + urllib.parse.quote(term))
    try:
        items = json.loads(t)["items"]
    except Exception:
        return None
    return items[0]["id"] if items else None

def steam(appid):
    if not appid:
        return {}
    out = {"steam_appid": appid}
    t = get(f"https://store.steampowered.com/api/appdetails?appids={appid}&cc=ar&l=english")
    try:
        d = json.loads(t)[str(appid)]
        if d.get("success"):
            d = d["data"]
            out["steam_name"] = d.get("name")
            out["steam_free"] = d.get("is_free")
            po = d.get("price_overview")
            if po:
                out["steam_precio"] = f'{po["currency"]} {po["final"]/100:.2f}' + (f' (-{po["discount_percent"]}%)' if po.get("discount_percent") else "")
            if d.get("metacritic"):
                out["steam_mc"] = d["metacritic"]["score"]
            cats = [c["description"] for c in d.get("categories", [])]
            out["steam_cats"] = [c for c in cats if re.search(r"Co-op|PvP|Shared|Split|Remote Play Together|LAN", c)]
            out["steam_release"] = (d.get("release_date") or {}).get("date")
        else:
            out["steam_error"] = "success false (no vendible en AR o retirado)"
    except Exception as e:
        out["steam_error"] = str(e)[:60]
    t = get(f"https://steamspy.com/api.php?request=appdetails&appid={appid}")
    try:
        s = json.loads(t)
        p, n = s.get("positive", 0), s.get("negative", 0)
        if p + n:
            out["steamspy_pos"] = round(100 * p / (p + n), 1)
            out["steamspy_n"] = p + n
    except Exception:
        pass
    return out

def gog(term):
    if not term:
        return {}
    t = get("https://catalog.gog.com/v1/catalog?limit=3&countryCode=AR&currencyCode=USD&query=like%3A" + urllib.parse.quote(term))
    try:
        ps = json.loads(t)["products"]
    except Exception:
        return {"gog_error": "sin respuesta"}
    if not ps:
        return {"gog": "no esta en GOG"}
    p = ps[0]
    pr = p.get("price") or {}
    return {"gog_title": p.get("title"), "gog_precio": pr.get("final"), "gog_reviews": p.get("reviewsRating")}

def main():
    cands = json.load(open(sys.argv[1], encoding="utf-8"))
    res = []
    for c in cands:
        r = dict(c)
        r.update(wiki(c.get("wiki")))
        sid = c.get("steam")
        if sid == "buscar":
            sid = steam_search(c["nombre"])
        if sid:
            r.update(steam(sid))
        if c.get("gog"):
            r.update(gog(c["gog"]))
        res.append(r)
        print(json.dumps({k: r.get(k) for k in ("nombre", "MC", "GR", "steam_name", "steam_precio", "steam_mc", "steamspy_pos", "steamspy_n", "gog_precio")}, ensure_ascii=False), flush=True)
        time.sleep(0.6)
    json.dump(res, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False, indent=1)

main()
