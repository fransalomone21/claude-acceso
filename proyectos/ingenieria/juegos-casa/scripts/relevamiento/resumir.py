import json, sys, re
r = json.load(open(sys.argv[1], encoding="utf-8"))
l = json.load(open(sys.argv[2], encoding="utf-8"))
for x in r:
    gog = ""
    if x.get("gog_title"):
        a = re.sub(r"[^a-z0-9]", "", x["gog_title"].lower())
        b = re.sub(r"[^a-z0-9]", "", x["nombre"].lower())[:10]
        gog = f'{x["gog_title"]}={x.get("gog_precio")}' + ("" if b[:6] in a else " (NO COINCIDE)")
    print("|".join(str(v) for v in [x["grupo"], x["nombre"], x.get("MC"), x.get("GR"), x.get("steam_name"), x.get("steam_precio") or ("gratis" if x.get("steam_free") else x.get("steam_error")), x.get("steam_mc"), x.get("steamspy_pos"), x.get("steamspy_n"), ",".join(x.get("steam_cats") or []), gog, ",".join(l.get(x["nombre"], [])), x.get("wiki_error")]))
