"""La pestana Mods desde la ventana (docs/28 §4, docs/30 §9; L1-28, L1-39, L1-40, L1-42 a L1-44, L1-49, L1-51), contra una Casa de juguete. Lo que se manda a
/api/armar se ataja en la pagina y se mira: no se arma nada (eso lo cubre probar_tienda.py).

  python tienda/turno.py python tienda/probar_mods.py [carpeta para las fotos]
"""
import json, os, sys, tempfile, time

import capturar as V, probar_app as P, probar_maquinas as Q

FOTOS = sys.argv[1] if len(sys.argv) > 1 else tempfile.mkdtemp(prefix="mc-mods-")
ATAJAR = "window.mandado = null; window.fetchDe = window.fetch; window.fetch = (u, o) => { if (String(u) === '/api/armar') { window.mandado = JSON.parse(o.body); return Promise.resolve(new Response('{\"error\":\"atajado\"}', { status: 409 })); } return window.fetchDe(u, o); }; 1"
caso = Q.caso


def correr(d):
    import armar as A, aspectos as S
    cat, cur = A.cargar(); tabla = S.cargar()[0]
    with V.Ventana(quien="fran") as v:
        v.ir("mods"); caso("M0 abre", v.esperar("!!document.querySelector('.mod')", 30))
        v.foto(os.path.join(FOTOS, "mods-mundo.png"))
        malas = []
        for ids in [c["cartas"] for c in cur["combos"]] + [json.loads(v.js("JSON.stringify([...tiene])"))]:
            ids = [i for i in ids if i in json.loads(v.js("JSON.stringify(Object.keys(C))"))]
            aca = {k: x["puntaje"] for k, x in S.puntajes(ids, tabla, cur, cat["proyectos"]).items()}
            alla = json.loads(v.js(f"JSON.stringify(Object.fromEntries(contarBarras(D.info, C, {json.dumps(ids)}).map(b => [b.id, b.puntaje])))"))
            malas += [(k, aca[k], alla[k]) for k in aca if abs(aca[k] - alla[k]) > 0.051]
        caso("M1 las barras de la página dan lo mismo que aspectos.py, en cada combinación y en conejito", not malas, str(malas[:3]))
        # la perilla (L1-43), y cada combinación con lo que es y su perfil (L1-28, L1-44)
        otros = "JSON.stringify([...van].filter(i => !D.peligro.at(-1).cartas.includes(i)).sort())"
        antes, sube, malas = v.js(otros), [], []
        for p in cur["dificultad"]:
            v.js(f"document.querySelector('#peligro [data-n={p['id']}]').click()")
            hay = json.loads(v.js("JSON.stringify(D.peligro.at(-1).cartas.filter(i => van.has(i)))"))
            sube.append(v.js("contarBarras(D.info, C, [...van]).find(b => b.id === 'dificultad').puntaje"))
            malas += [(p["id"], hay)] if set(hay) != set(p["cartas"]) or v.js(otros) != antes or v.js("document.querySelector('#peligro .si').dataset.n") != p["id"] else []
        time.sleep(.5); v.foto(os.path.join(FOTOS, "mods-perilla.png"))
        caso("M11 la perilla: cada escalón pone lo suyo, no toca lo demás y la barra sube", not malas and sube == sorted(set(sube)) and len(sube) == 4, f"{sube} {malas}")
        v.js("document.querySelector('#vaciar').click()")
        ven = json.loads(v.js("JSON.stringify([...document.querySelectorAll('[data-p]')].map(r => [r.dataset.p, r.textContent]))"))
        caso("M12 cada combinación dice qué es, qué no tiene, su balance y su perfil", 4 <= len(ven) <= 8 and all(x in s for _, s in ven for x in ("No tiene: ", "Balance: ", "Peligroso: ")), f"{len(ven)}: {', '.join(i for i, _ in ven)}")
        v.js("document.querySelector('details.panel').open = true; document.querySelector('[data-p=mega]').dispatchEvent(new MouseEvent('mouseover', { bubbles: true }))"); time.sleep(.6)
        v.foto(os.path.join(FOTOS, "mods-combinaciones.png"))
        ancho = "parseFloat(document.querySelector('#barras [data-id=aventura] i').style.width) / 10"
        mega = S.puntajes(next(c["cartas"] for c in cur["combos"] if c["id"] == "mega"), tabla, cur, cat["proyectos"])["aventura"]["puntaje"]
        va, de = v.js(ancho), v.js("document.querySelector('#de-quien').textContent")
        v.js("document.querySelector('#aca').dispatchEvent(new MouseEvent('mouseleave'))"); time.sleep(.3)
        caso("M13 al pasar por una combinación las barras muestran la suya, y al salir vuelven", abs(va - mega) < .051 and "Mega" in de and abs(v.js(ancho) - mega) > .3 and "Mega" not in v.js("document.querySelector('#de-quien').textContent"), f"{de}: {va} y {mega}")
        v.js("document.querySelector('details.panel').open = false")
        v.js(ATAJAR)
        v.js("document.querySelector('[data-v=todos]').click()"); v.js("document.querySelector('[data-c=cataclysm]').click()")
        v.js("document.querySelector('[data-c=skins]').click()"); time.sleep(.5)
        v.foto(os.path.join(FOTOS, "mods-carrito.png"))
        caso("M2 sumar y sacar se ve en el carrito antes de tocar nada", all(x in v.js("document.querySelector('#cambios').innerText") for x in ("Cataclysm", "skin")) and v.js("mandado") is None)
        v.js("poner(); 1"); v.esperar("!!document.querySelector('dialog[open]')", 5); aviso = v.js("document.querySelector('dialog').innerText")
        v.js("document.querySelector('dialog button[value=si]').click()"); v.esperar("!!mandado", 8); m = json.loads(v.js("JSON.stringify(mandado)") or "{}")
        caso("M3 al confirmar avisa qué se pierde, y pide exactamente esos mods, de parte de Fran", "desaparece" in aviso and m.get("quien") == "fran" and m.get("mundo") == "conejito" and "cataclysm" in m["cartas"] and "skins" not in m["cartas"], str({k: x for k, x in m.items() if k != "cartas"}))
        v.js("ficha('cataclysm'); 1"); v.esperar("!!document.querySelector('dialog.ancho')", 10); t = v.js("document.querySelector('dialog.ancho').innerText"); time.sleep(1.5)
        v.foto(os.path.join(FOTOS, "mods-ficha.png"))
        caso("M4 la ficha: veredicto, qué trae y qué pasa si lo sacás", all(x in t for x in ("Ojo", "Qué trae:", "Si después lo sacás:")), t[:160].replace("\n", " | "))
        v.js("location.search = '?quien=fran&mundo=nuevo'"); time.sleep(1); v.esperar("typeof nuevo !== 'undefined' && nuevo && !!document.querySelector('.mod')", 30); v.js(ATAJAR)
        v.js("document.querySelector('[data-k]').click(); poner(); 1"); time.sleep(.4); sin = v.js("mandado")
        v.js("document.querySelector('#nombre').value = 'Prueba'; poner(); 1"); v.esperar("!!mandado", 8); m = json.loads(v.js("JSON.stringify(mandado)") or "{}")
        v.foto(os.path.join(FOTOS, "mods-nuevo.png"))
        caso("M5 un mundo nuevo: pide nombre, y manda la combinación elegida", sin is None and m.get("nuevo") is True and m.get("nombre") == "Prueba" and m.get("combo") == cur["combos"][0]["id"], str(m))
        # Modrinth de verdad: trae uno chico y sus dependencias a la carpeta de juguete
        caso("M7 el que no es dueño no busca ni trae", P.pedir("/api/app/conejito/buscar?quien=male&texto=frog")[0] == 403 and P.pedir("/api/app/conejito/traer", {"quien": "male", "slug": "x"})[0] == 403)
        c1, r = P.pedir("/api/app/conejito/buscar?quien=fran&texto=thirst"); caso("M8 busca, y marca los que castigan", c1 == 200 and any(h["no_va"] for h in r["hallados"]), str([(h["slug"], bool(h["no_va"])) for h in r.get("hallados", [])])[:200])
        h = next(h for t in ("frog", "duck", "fish") for h in P.pedir("/api/app/conejito/buscar?quien=fran&texto=" + t)[1]["hallados"] if not h["carta"] and not h["no_va"])
        c1, r = P.pedir("/api/app/conejito/traer", {"quien": "fran", "slug": h["slug"]}); x = P.pedir("/api/app/conejito/mods?quien=fran")[1]; f = P.pedir(f"/api/app/conejito/ficha?quien=fran&carta={r.get('carta')}")
        caso("M9 traer uno: queda como una carta más, con su ficha, y el mundo no cambia", c1 == 200 and r["carta"] in x["cartas"] and f[0] == 200 and r["carta"] not in x["tiene"] and os.path.exists(os.path.join(d, "traidas.json")), h["slug"] + ": " + str(r.get("motivo")) + " " + str(f[1].get("ficha", f[1]).get("veredicto_texto")))
        caso("M10 traerlo dos veces: no", P.pedir("/api/app/conejito/traer", {"quien": "fran", "slug": h["slug"]})[0] == 409)
    with V.Ventana(quien="male") as v:
        v.ir("mods"); v.esperar("!!document.querySelector('.mod')", 30)
        caso("M6 el que no es dueño mira: ni sumar, ni sacar, ni carrito", v.js("document.querySelectorAll('[data-c], #poner').length") == 0 and v.js("document.querySelectorAll('[data-f]').length") > 10)


if __name__ == "__main__":
    os.makedirs(FOTOS, exist_ok=True)
    if not P.libre(P.PUERTO):
        sys.exit("hay otra prueba corriendo")
    Q.con_casa(Q.AQUI, correr)
    print("TODO BIEN" if not Q.malos else f"{len(Q.malos)} MAL: {', '.join(Q.malos)}")
    sys.exit(1 if Q.malos else 0)
