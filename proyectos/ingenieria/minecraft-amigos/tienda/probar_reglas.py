"""Las reglas de un mundo (reglas.py; L1-63, L1-64, L1-69 a L1-71) sobre una carpeta de juguete, con un server de mentira que
anota lo que le escriben en la consola. python tienda/probar_reglas.py [--sabotaje]
"""
import json, os, subprocess, sys, tempfile, time

d = tempfile.mkdtemp(prefix="mc-reglas-")
os.environ["TIENDA_RAIZ"] = d
import armar as A, mundos as M, reglas as G

PUERTO, SABOTAJE, malos = 25593, "--sabotaje" in sys.argv, []
SERVER = "import socket, sys; s = socket.socket(); s.bind((\'127.0.0.1\', %d)); s.listen(50); f = open(r\'%s\', \'a\')\nfor l in sys.stdin: f.write(l); f.flush()"


def caso(n, bien, que=""):
    print(f"[{'BIEN' if bien else 'MAL'}] {n}" + (f": {que}" if que else ""), flush=True)
    if not bien:
        malos.append(n)


def props():
    return dict(l.split("=", 1) for l in open(os.path.join(d, "server-x", "server.properties"), encoding="utf-8").read().splitlines() if "=" in l)


def falla(f, *a):
    try:
        f(*a)
        return None
    except M.Error as e:
        return str(e)


os.makedirs(os.path.join(d, "server-x", "logs"))
m = {"id": "x", "nombre": "Equis", "version": "1.21.1-neoforge", "puerto": PUERTO, "carpeta": "server-x", "nivel": "mundo", "ram_gb": 1,
     "estado": "vivo", "instancia": None, "legado": []}
M.escribir([m, dict(m, id="viejo", estado="congelado")])
open(os.path.join(d, "server-x", "server.properties"), "w").write("#Minecraft\ndifficulty=easy\nmax-players=8\nview-distance=10\nlevel-seed=abc\n")
json.dump([{"name": "malita:3", "uuid": "00000000-0000-3000-8000-000000000001"}], open(os.path.join(d, "server-x", "usercache.json"), "w"))
A._union = lambda *a: None   # sin librerias de verdad
A.NEOFORGE_LIBS = d
if SABOTAJE:   # preparar el server como antes: sin mirar las reglas del mundo
    preparar = A.preparar_server
    A.preparar_server = lambda *a, reglas=None, **k: preparar(*a, **k)

r = G.poner("x", {"difficulty": "hard", "max-players": 4, "gamemode": "creative"})
p = props()
caso("R1 apagado: cambia las pedidas y deja las demas", (p["difficulty"], p["max-players"], p["gamemode"], p["force-gamemode"], p["level-seed"], p["view-distance"]) == ("hard", "4", "creative", "true", "abc", "10"), r)
A.preparar_server(os.path.join(d, "server-x"), [], PUERTO, "mundo", lambda t: None, 1, reglas=G.para_server(M.uno("x")))
caso("R2 preparar el server no las pisa (L1-64)", props()["max-players"] == "4" and props()["difficulty"] == "hard", f"entran {props()['max-players']}")
caso("R3 un valor que no va: rechazado y nada cambia", "no va" in (falla(G.poner, "x", {"view-distance": 64}) or "") and props()["view-distance"] == "10")
caso("R4 una linea que no es regla: rechazada", "no conozco" in (falla(G.poner, "x", {"online-mode": "true"}) or ""))
caso("R5 un mundo congelado no se toca", "congelado" in (falla(G.poner, "viejo", {"pvp": "false"}) or ""))
G.comandos("x", "malita:3", True); G.comandos("x", "fran", True)
ops = json.load(open(os.path.join(d, "server-x", "ops.json")))
caso("R6 comandos con el server apagado, con el identificador del server", [(o["name"], o["uuid"]) for o in ops] == [("malita:3", "00000000-0000-3000-8000-000000000001"), ("fran", "f6d109b6-da4c-344d-86c8-7979fe048a4a")])
G.comandos("x", "fran", False)
caso("R7 y se sacan", [o["name"] for o in json.load(open(os.path.join(d, "server-x", "ops.json")))] == ["malita:3"])
caso("R8 un nombre con un comando adentro: rechazado", falla(G.comandos, "x", "fran\nstop", True) and falla(G.sacar, "x", 'a" b'))
caso("R9 avisar con el server apagado lo dice", "no está prendido" in (falla(G.avisar, "x", "hola") or ""))
escrito = os.path.join(d, "consola.txt")
s = subprocess.Popen([sys.executable, "-c", SERVER % (PUERTO, escrito)], stdin=subprocess.PIPE, text=True)
try:
    M._procesos["x"] = s
    while not M.escucha(PUERTO):
        time.sleep(0.1)
    open(os.path.join(d, "server-x", "logs", "latest.log"), "w").write("[x]: malita:3 joined the game\n")
    r = G.poner("x", {"difficulty": "peaceful", "gamemode": "survival", "pvp": "false"})
    G.comandos("x", "fran", True); G.avisar("x", "vamos a\ncomer"); G.sacar("x", "malita:3")
    time.sleep(0.5)
    quiero = ["difficulty peaceful", "defaultgamemode survival", 'gamemode survival "malita:3"', "op fran", "say vamos a comer", 'kick "malita:3"']
    caso("R10 prendido: lo que se puede va por la consola", open(escrito).read().splitlines() == quiero, " | ".join(open(escrito).read().splitlines()))
    caso("R11 y dice que el resto espera al proximo prendido", "próximo prendido" in r and props()["pvp"] == "false", r)
    v = G.leer("x")
    caso("R12 la pagina ve lo que rige y quien esta", v["reglas"]["difficulty"] == "peaceful" and v["jugadores"][0] == {"nombre": "malita:3", "comandos": True, "adentro": True}, json.dumps(v["jugadores"]))
finally:
    s.kill()
if SABOTAJE:
    print("EL SABOTAJE SE VE" if malos == ["R2 preparar el server no las pisa (L1-64)"] else f"MAL: el sabotaje dio {malos}")
    sys.exit(0 if malos == ["R2 preparar el server no las pisa (L1-64)"] else 1)
print("TODO BIEN" if not malos else f"{len(malos)} MAL")
sys.exit(1 if malos else 0)
