"""La pestana Mundo y lo demas de app.py (docs/28; L1-63, L1-69 a L1-74, L1-78 a L1-86) contra una Casa de juguete en 127.0.0.1:8791: el
registro, las listas y los datos sueltos de conejito (sin su mapa) copiados a una carpeta temporal, y un server de mentira que
contesta las reglas en su log como el de verdad. Nada toca la Casa viva ni a conejito.

  python tienda/probar_app.py              los casos; cada uno mira el archivo o la consola del server, no lo que dice la pagina
  python tienda/probar_app.py --sabotaje   cuatro roturas, cada una con su caso en rojo
  python tienda/probar_app.py --servir [--puerto 8792]   deja la Casa de juguete andando (para mirar las paginas y sacar fotos). Cada
                                           sesion en su puerto: no se esperan entre ellas
"""
import json, os, shutil, socket, subprocess, sys, tempfile, time, urllib.error, urllib.request

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from perfil import P

DE, malos = P["raiz"], []
PUERTO = int(sys.argv[sys.argv.index("--puerto") + 1]) if "--puerto" in sys.argv else 8791
SERVER = 25594 + 2 * (PUERTO - 8791)
MENTIRA = r'''
import socket, sys, re
s = socket.socket(); s.bind(("127.0.0.1", %d)); s.listen(50)
log = open(r"%s", "a", encoding="utf-8", buffering=1); con = open(r"%s", "a", encoding="utf-8", buffering=1)
r = {}
log.write("[x] [Server thread/INFO]: Done (1.0s)! For help\n[x] [Server thread/INFO]: malita:3 joined the game\n")
for l in sys.stdin:
    l = l.strip(); con.write(l + "\n")
    m = re.fullmatch(r"gamerule (\S+)(?: (\S+))?", l)
    if m and m[2]: r[m[1]] = m[2]; log.write(f"[x] [Server thread/INFO]: Gamerule {m[1]} is now set to: {m[2]}\n")
    elif m: log.write(f"[x] [Server thread/INFO]: Gamerule {m[1]} is currently set to: {r.get(m[1], 'true')}\n")
    if l == "stop": break
'''


def juguete(d):
    """La carpeta de la Casa: lo que hace falta para contestar todo, sin el mapa (2 GB) ni los mods."""
    mundos = json.load(open(os.path.join(DE, "mundos.json"), encoding="utf-8"))
    m = next(x for x in mundos if x["id"] == "conejito")
    v = os.path.join(DE, m["carpeta"])
    s = os.path.join(d, m["carpeta"])
    os.makedirs(os.path.join(s, "logs")); os.makedirs(os.path.join(d, "publicado"))
    for f in ("server.properties", "ops.json", "usercache.json"):
        shutil.copy2(os.path.join(v, f), s)
    for x in ("level.dat", "stats", "advancements"):
        a, b = os.path.join(v, m["nivel"], x), os.path.join(s, m["nivel"], x)
        os.makedirs(os.path.dirname(b), exist_ok=True)
        shutil.copytree(a, b) if os.path.isdir(a) else shutil.copy2(a, b)
    for f in ("mundo-conejito.json", "estilo-conejito.json", "mundo-apretundo.json"):
        shutil.copy2(os.path.join(DE, "publicado", f), os.path.join(d, "publicado"))
    for r in os.listdir(os.path.join(DE, "respaldos", "conejito")):
        for f in ("lista.json", "respaldo.json"):
            a = os.path.join(DE, "respaldos", "conejito", r, f)
            if os.path.exists(a):
                os.makedirs(os.path.join(d, "respaldos", "conejito", r), exist_ok=True)
                shutil.copy2(a, os.path.join(d, "respaldos", "conejito", r))
    os.makedirs(os.path.join(d, "estilos", "shaders")); os.makedirs(os.path.join(d, "estilos", "texturas"))
    os.makedirs(os.path.join(d, "cache"))
    for f in os.scandir(os.path.join(DE, "cache")):   # los mods, enlazados (borrar el enlace no borra el mod); los indices, copiados: se escriben
        if f.is_file():
            (os.link if f.name.endswith((".jar", ".zip")) else shutil.copy2)(f.path, os.path.join(d, "cache", f.name))
    m = dict(m, puerto=SERVER); m.pop("relevo", None); m.pop("pendientes", None)
    json.dump([m, dict(next(x for x in mundos if x["id"] == "apretundo"), puerto=SERVER + 1)], open(os.path.join(d, "mundos.json"), "w", encoding="utf-8"))
    json.dump({"casa": "note", "nombre": "la notebook", "orden": 0, "publica": True, "hosts": [], "vecinas": [], "duenios": ["fran"]}, open(os.path.join(d, "casa.json"), "w"))
    return s, m


def libre(p):
    with socket.socket() as s:
        return s.connect_ex(("127.0.0.1", p)) != 0


def pedir(ruta, cuerpo=None, crudo=None):
    b = crudo if crudo is not None else json.dumps(cuerpo).encode() if cuerpo is not None else None
    try:
        with urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:{PUERTO}{ruta}", data=b), timeout=90) as r:
            x = r.read()
            return r.status, json.loads(x) if "json" in r.headers["Content-Type"] else x
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read())
    except ConnectionError:   # la Casa corto sin contestar: tampoco es un 200
        return 0, {}


def prender_casa(d, codigo=AQUI):
    p = subprocess.Popen([sys.executable, os.path.join(codigo, "tienda.py"), str(PUERTO)], env=dict(os.environ, TIENDA_RAIZ=d, CASA_HOST="127.0.0.1", PYTHONDONTWRITEBYTECODE="1", PYTHONIOENCODING="utf-8"),
                         stdout=open(os.path.join(d, "casa.log"), "w"), stderr=subprocess.STDOUT)
    for _ in range(80):
        if not libre(PUERTO):
            return p
        time.sleep(0.25)
    sys.exit("la Casa de juguete no prendio: " + open(os.path.join(d, "casa.log")).read()[-800:])


def caso(n, bien, que=""):
    print(f"[{'BIEN' if bien else 'MAL'}] {n}" + (f": {que}" if que else ""), flush=True)
    if not bien:
        malos.append(n.split()[0])


def correr(d, s):
    props = lambda: dict(l.split("=", 1) for l in open(os.path.join(s, "server.properties"), encoding="utf-8").read().splitlines() if "=" in l)
    entrada = lambda: next((x for x in json.load(open(os.path.join(d, "mundos.json"), encoding="utf-8")) if x["id"] == "conejito"), None)
    A = "/api/app/conejito/"
    code, r = pedir(A + "reglas", {"quien": "malita:3", "opciones": {"dificultad": "hard"}})
    caso("A1 el que no es dueño: 403, con el motivo, y nada cambia", code == 403 and "Fran" in r["motivo"] and props()["difficulty"] == "easy", r.get("motivo"))
    malas = [pedir(A + q, dict(c, quien=w))[0] for w in ("male", "", None) for q, c in (("respaldos", {"guardar": "x"}), ("respaldos", {"volver": "x"}), ("entrada", {"nombre": "Otro"}), ("entrada", {"apartar": True}), ("estilo", {"tipo": "shader", "sacar": "x.zip"}), ("album", {"borrar": "x"}))]
    caso("A2 ni respaldos, ni nombre, ni apartar, ni estilos, ni borrar fotos", set(malas) == {403} and entrada()["nombre"] == "Mundo conejito", str(malas))
    otras = [pedir(q, dict(c, quien=w))[0] for w in ("male", "", None) for q, c in (("/api/armar", {"mundo": "conejito", "sacar": ["skins"]}), ("/api/mundos/conejito/volver", {}), ("/api/mundos/conejito/reglas", {"reglas": {"difficulty": "hard"}}), ("/api/mundos/conejito/estilo", {}))]
    caso("A2b ni por las rutas de la página de antes", set(otras) == {403} and pedir("/api/estado")[1]["ocupado"] is False, str(otras))
    code, r = pedir(A + "reglas", {"quien": "fran", "opciones": {"dificultad": "hard", "pvp": "no", "cuantos": 5, "mapa": 12, "bichos": 7, "ram": 6, "creepers": "si", "dia": "si", "saqueos": "si"}, "monstruos": {"boneImpSpawn": False}})
    p, e = props(), entrada()
    caso("A3 apagado: lo del server queda en su archivo", (p["difficulty"], p["pvp"], p["max-players"], p["view-distance"], p["simulation-distance"], e["ram_gb"]) == ("hard", "false", "5", "12", "7", 6), r.get("motivo"))
    quiero = {"mobGriefing": "false", "doDaylightCycle": "false", "disableRaids": "true", "doPatrolSpawning": "false", "boneImpSpawn": "false"}
    caso("A4 y las reglas de juego esperan en la entrada del mundo", (e.get("pendientes") or {}).get("reglas") == quiero and e["pendientes"]["manda"] == ["time set 1000"], json.dumps(e.get("pendientes")))
    r = pedir(A + "reglas")[1]
    caso("A5 la página ya las muestra como quedaron", r["crudo"]["mobGriefing"] == "false" and r["crudo"]["max-players"] == "5" and next(x for x in r["monstruos"] if x["id"] == "boneImpSpawn")["si"] is False and len(r["monstruos"]) > 30, f"{len(r['monstruos'])} monstruos")
    malas = [pedir(A + "reglas", {"quien": "fran", **c})[0] for c in ({"opciones": {"cuantos": 99}}, {"opciones": {"dificultad": "imposible"}}, {"opciones": {"inventada": 1}}, {"monstruos": {"mobGriefing2": True}}, {"monstruos": {"randomTickSpeed": True}}, {"opciones": {"ram": 4.5}})]
    caso("A6 un valor que no va: rechazado, y nada cambia", set(malas) == {409} and props() == p, str(malas))

    # el server de mentira, prendido por esta Casa: se le hace creer que es el suyo por la consola de verdad (M._procesos no se ve de afuera)
    log, con = os.path.join(s, "logs", "latest.log"), os.path.join(d, "consola.txt")
    sm = subprocess.Popen([sys.executable, "-c", MENTIRA % (SERVER, log, con)], stdin=subprocess.PIPE, text=True)
    try:
        while libre(SERVER):
            time.sleep(0.1)
        os.environ["TIENDA_RAIZ"] = d
        import mundos as M, reglas as G
        M._procesos["conejito"] = sm
        G.al_prender("conejito", lambda t: None)
        dicho = open(con).read().splitlines()
        caso("A7 al prender se mandan solas y dejan de esperar", all(f"gamerule {k} {v}" in dicho for k, v in quiero.items()) and "time set 1000" in dicho and "pendientes" not in entrada(), " | ".join(dicho))
        t = G.pedido("conejito", {"opciones": {"creepers": "no", "lluvia": "no"}, "monstruos": {"boneImpSpawn": True}})
        dicho = open(con).read().splitlines()[len(dicho):]
        caso("A8 prendido: valen ya, por la consola", dicho[:4] == ["gamerule mobGriefing true", "gamerule doWeatherCycle false", "gamerule boneImpSpawn true", "weather clear"] and "ya vale" in t, t + " " + " | ".join(dicho))
        r = pedir(A + "reglas")[1]
        caso("A9 la página ve quién está adentro", any(j["nombre"] == "malita:3" and j["adentro"] for j in r["jugadores"]) and r["prendido"])
        caso("A10 volver a una copia con el server prendido: no", pedir(A + "respaldos", {"quien": "fran", "volver": "x"})[0] == 409 and pedir(A + "entrada", {"quien": "fran", "apartar": True})[0] == 409)
    finally:
        sm.kill(); sm.wait()
        os.environ.pop("TIENDA_RAIZ", None)

    code, r = pedir(A + "respaldos", {"quien": "fran", "guardar": "antes de la Luna"})
    l = pedir(A + "respaldos")[1]["lista"]
    mio = next((c for c in l if c["motivo"] == "Guardado por vos: antes de la Luna"), None)
    caso("A11 guardar ahora: la copia existe, con su nombre y sus archivos", bool(mio) and os.path.exists(os.path.join(d, "respaldos", "conejito", mio["id"], "mundo", "level.dat")) and mio["sirve"], r.get("motivo"))
    marca = os.path.join(s, entrada()["nivel"], "despues.txt")
    open(marca, "w").write("x")
    n = len(l)
    code, r = pedir(A + "respaldos", {"quien": "fran", "volver": mio["id"]})
    aparte = [os.path.join(a, f) for a, _, fs in os.walk(os.path.join(d, "apartados")) for f in fs if f == "despues.txt"]
    caso("A12 volver a ésa: lo de después sale del mundo, queda apartado, y la copia sigue en la lista", code == 200 and not os.path.exists(marca) and len(aparte) == 1 and len(pedir(A + "respaldos")[1]["lista"]) == n, r.get("motivo"))

    r = pedir(A + "comoes")[1]
    caso("A13 diez barras con su puntaje, «Peligroso» no baja por lo que ayuda, y las ayudas separadas", len(r["barras"]) == 10 and next(b for b in r["barras"] if b["id"] == "dificultad")["puntaje"] >= 3.5 and all(0 <= b["puntaje"] <= 10 and b["que_es"] for b in r["barras"]) and {a["desde"] for a in r["ayudas"]} == {"gratis", "ganada"}, f"{len(r['ayudas'])} ayudas")
    r = pedir(A + "guia")[1]
    caso("A14 la guía: dimensiones y materiales", len(r["dimensiones"]) >= 11 and len(r["linea"]) >= 4 and all(x["texto"] for x in r["dimensiones"]))
    r = pedir(A + "novedades")[1]["novedades"]
    caso("A15 novedades: los skins que entraron el 23 y los tres que salieron hoy", any(c["id"] == "skins" for n in r for c in n["sumo"]) and {"fallingtree", "carry on"} <= {x["nombre"].lower() for n in r for x in n["saco"]}, json.dumps([[n["fecha"], [c["nombre"] for c in n["sumo"]], [c["nombre"] for c in n["saco"]]] for n in r], ensure_ascii=False))
    r = pedir(A + "diario")[1]["jugadores"]
    caso("A16 el diario: cada jugador con sus horas y sus muertes", len(r) == 2 and all(j["horas"] > 0 and j["nombre"] != "Alguien" for j in r), json.dumps(r[0], ensure_ascii=False))

    foto = b"\x89PNG\r\n\x1a\n" + b"x" * 5000
    code, r = pedir(A + "foto?quien=malita:3&nombre=2026-12-24_13.05.44.png", crudo=foto)
    f = pedir(A + "album")[1]["fotos"]
    caso("A17 una foto, de cualquiera: queda con quién y cuándo, y se ve", code == 200 and f and (f[0]["quien"], f[0]["cuando"]) == ("malita:3", "2026-12-24 13:05") and pedir(A + "foto?id=" + f[0]["id"])[1] == foto)
    caso("A18 lo que no es una foto: no", pedir(A + "foto?quien=male&nombre=a.png", crudo=b"MZ")[0] == 409)
    pedir(A + "album", {"quien": "fran", "borrar": f[0]["id"]})
    caso("A19 el dueño la saca", pedir(A + "album")[1]["fotos"] == [] and pedir(A + "foto?id=" + f[0]["id"])[0] == 409)

    pedir("/api/mundos?compu=NOTE-MALE&quien=malita:3&version=5&aldia=si&avisos=0")
    r = pedir(A + "invitar", {"quien": "fran"})[1]
    a = pedir("/api/mundos?compu=NOTE-MALE&quien=malita:3&avisos=0")[1]
    b = pedir("/api/mundos?compu=NOTE-FRAN&quien=fran&avisos=0")[1]
    caso("A20 invitar: le llega a la otra, no a uno mismo, y dice a quién", "Le llegó a malita:3" in r["motivo"] and [x["mundo"] for x in a["avisos"]] == ["conejito"] and b["avisos"] == [] and a["duenios"] == ["fran"], r["motivo"])
    caso("A21 y no le llega dos veces", pedir(f"/api/mundos?compu=NOTE-MALE&quien=malita:3&avisos={a['avisos'][0]['n']}")[1]["avisos"] == [])

    import io, zipfile
    z = io.BytesIO(); zipfile.ZipFile(z, "w").writestr("shaders/final.fsh", "x") or None
    zz = io.BytesIO()
    with zipfile.ZipFile(zz, "w") as h:
        h.writestr("shaders/final.fsh", "x")
    code, r = pedir(A + "estilo?tipo=shader&quien=fran&nombre=Prueba%20uno.zip", crudo=zz.getvalue())
    esta = os.path.exists(os.path.join(d, "estilos", "shaders", "Prueba uno.zip"))
    otro = [pedir(A + "estilo?tipo=shader&quien=male&nombre=a.zip", crudo=zz.getvalue())[0], pedir(A + "estilo?tipo=textura&quien=fran&nombre=a.zip", crudo=zz.getvalue())[0], pedir(A + "estilo?tipo=shader&quien=fran&nombre=a.zip", crudo=b"nada")[0]]
    caso("A22 sumar un shader: queda en la carpeta de todas; ni otro, ni uno trucho, ni uno roto", code == 200 and esta and otro == [403, 409, 409], str(otro))
    pedir(A + "estilo", {"quien": "fran", "tipo": "shader", "sacar": "Prueba uno.zip"})
    caso("A23 sacarlo lo aparta, no lo borra", not os.path.exists(os.path.join(d, "estilos", "shaders", "Prueba uno.zip")) and any("Prueba uno.zip" in fs for _, _, fs in os.walk(os.path.join(d, "apartados"))))

    code, r = pedir(A + "entrada", {"quien": "fran", "nombre": "La madriguera", "cara": "espacio"})
    e = entrada()
    caso("A24 nombre y cara: cambian, y el juego de cada compu sigue siendo el mismo", (e["nombre"], e["icono"], e["instancia"]) == ("La madriguera", "espacio", "Conejito 1.21.1"), r.get("motivo"))
    caso("A25 un nombre repetido o con signos raros: no", [pedir(A + "entrada", {"quien": "fran", "nombre": n})[0] for n in ("apretundo", "a/b", "", "x" * 31)] == [409] * 4)
    pedir(A + "entrada", {"quien": "fran", "apartar": True})
    caso("A26 apartarlo lo saca de la lista y conserva los archivos", entrada() is None and any("level.dat" in fs for _, _, fs in os.walk(os.path.join(d, "apartados"))))


ROTURAS = {   # que se rompe -> (archivo, lo que dice, lo que pasa a decir, el caso que tiene que dar rojo)
    "las rutas de antes no miran quién pide": ("tienda.py", 'accion not in ("prender", "apagar")', "False", {"A2b"}),
    "la Casa no mira quién pide": ("app.py", "    if que not in LIBRES:\n", "    if False:\n", {"A1", "A2"}),
    "las reglas no esperan al server": ("reglas.py", 'pendientes={"reglas": dict(p.get("reglas", {}), **reglas)', 'pendientes={"reglas": {}', {"A4"}),
    "volver usa siempre la última copia": ("mundos.py", "return _volver(mid, log, cual)", "return _volver(mid, log)", {"A12"}),
    "cambiar el nombre no fija la carpeta del juego": ("app.py", 'instancia=m.get("instancia") or m["nombre"]', "instancia=None", {"A24"}),
}


def una_vez(codigo=AQUI):
    d = tempfile.mkdtemp(prefix="mc-app-")
    s, m = juguete(d)
    c = prender_casa(d, codigo)
    try:
        correr(d, s)
    finally:
        c.kill(); c.wait()
        shutil.rmtree(d, ignore_errors=True)


def main():
    if not libre(PUERTO) or not libre(SERVER):
        sys.exit(f"hay otra prueba corriendo (:{PUERTO} o :{SERVER} ocupado): esperá que termine")
    if "--servir" in sys.argv:
        d = tempfile.mkdtemp(prefix="mc-app-")
        juguete(d); c = prender_casa(d)
        print(f"http://127.0.0.1:{PUERTO}/mundo.html?quien=fran&mundo=conejito   ({d})", flush=True)
        try:
            c.wait()
        finally:
            c.kill(); c.wait(); shutil.rmtree(d, ignore_errors=True)
        return
    if "--sabotaje" in sys.argv:
        bien = True
        for que, (f, a, b, quiero) in ROTURAS.items():
            t = tempfile.mkdtemp(prefix="mc-roto-")
            roto = os.path.join(t, "tienda")
            shutil.copytree(AQUI, roto, ignore=shutil.ignore_patterns("lanzador", "__pycache__", "paquete-kevin"))
            src = open(os.path.join(roto, f), encoding="utf-8").read()
            assert src.count(a) == 1, (que, src.count(a))
            open(os.path.join(roto, f), "w", encoding="utf-8").write(src.replace(a, b))
            r = subprocess.run([sys.executable, os.path.join(roto, "probar_app.py")], capture_output=True, text=True, encoding="utf-8", errors="replace", env=dict(os.environ, PYTHONIOENCODING="utf-8"))
            rojos = {l.split()[1] for l in r.stdout.splitlines() if l.startswith("[MAL]")}
            ok = quiero <= rojos
            bien = bien and ok
            print(f"[{'ROJO, como tiene que ser' if ok else 'NO SE VIO'}] {que}: {', '.join(sorted(rojos)) or r.stderr[-300:]}", flush=True)
            shutil.rmtree(t, ignore_errors=True)
        sys.exit(0 if bien else 1)
    una_vez()
    print("TODO BIEN" if not malos else f"{len(malos)} MAL: {', '.join(malos)}")
    sys.exit(1 if malos else 0)


if __name__ == "__main__":
    main()
