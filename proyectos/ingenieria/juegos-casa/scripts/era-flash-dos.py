"""El megapack de a dos de Friv 2010: saca de la base de Flashpoint todos los juegos Flash/HTML5 de dos jugadores
en la misma compu (playMode Multiplayer o Cooperative), filtra los que no son juegos de accion/deporte/carreras
(ta-te-ti, ajedrez, quiz, solo-mouse, Unity WebGL, online muerto) y los agrega a era-flash.json, cada uno en la
subcarpeta de su tipo dentro de «De a dos en el mismo teclado». Pedido de Fran, 2026-12-03: «mas juegos de a dos,
megapacks, ordena todo bien».

  python -I era-flash-dos.py <era-flash.json>            agrega lo nuevo (los que ya estan no se tocan)
  python -I era-flash-dos.py <era-flash.json> --medir    solo cuenta, no escribe
  python -I era-flash-dos.py <era-flash.json> --grandes N   imprime los ids de mas de N MB (para el --sin de la note)
Corre en la maquina que tiene el Flashpoint (lee Data/flashpoint.sqlite; no escribe la base).
"""
import json, os, re, sqlite3, sys, collections

sys.stdout.reconfigure(encoding="utf-8")
FP = os.environ.get("FLASHPOINT", r"C:\Flashpoint")
RAIZ = "De a dos en el mismo teclado\\"
GRUPOS = {  # orden = precedencia: el primero que calza gana
    "dos-deportes": ("Deportes - fútbol, básquet, tenis y más", {"Sports", "Soccer", "Volleyball", "Basketball", "Tennis", "Hockey", "Football", "Baseball", "Golf", "Boxing"}),
    "dos-autos": ("Carreras y autos", {"Racing", "Driving"}),
    "dos-peleas": ("Peleas - anime, palitos y luchadores", {"Fighting", "Beat 'Em Up"}),
    "dos-tiros": ("Tiros, tanques y artillería", {"Shooter", "Artillery", "Shoot 'Em Up"}),
    "dos-plataformas": ("Plataformas en equipo - Fireboy y Watergirl y parecidos", {"Platformer"}),
    "dos-arcade": ("Arcade - bombas, laberintos y acción", {"Arcade", "Action", "Bomb Maze"}),
}
NO = {"Tabletop", "Tic-Tac-Toe", "Mouse-only", "Quiz", "Educational", "Unity WebGL", "Chess", "Mathematics",
      "Card Game", "Board Game", "Checkers", "Connect Four", "Mancala", "Reversi", "Dating Sim", "Gambling",
      "Dress Up", "Unavailable Online Multiplayer", "Variety", "Battleship", "Dots and Boxes", "Go", "Backgammon",
      "Solitaire", "Hangman", "Trivia", "Word", "Typing", "Pong"}


def candidatos():
    db = sqlite3.connect(os.path.join(FP, "Data", "flashpoint.sqlite"))
    q = """select g.id, g.title, g.platformName, g.tagsStr, coalesce(d.size, 0) from game g
           left join game_data d on d.id = g.activeDataId
           where g.library='arcade' and g.extreme=0 and g.broken=0
             and (g.playMode like '%Multiplayer%' or g.playMode like '%Cooperative%')
             and g.platformName in ('Flash','HTML5') order by g.title"""
    vistos, out = set(), []
    for gid, titulo, plat, tags, size in db.execute(q):
        t = {x.strip() for x in (tags or "").split(";")}
        if t & NO:
            continue
        grupo = next((k for k, (_, s) in GRUPOS.items() if t & s), None)
        if grupo is None:
            continue
        nombre = re.sub(r'[<>:"/\\|?*]', "-", titulo).strip(" .")
        clave = (grupo, nombre.lower())
        if clave in vistos:        # la misma version en Flash y en HTML5: queda la primera (Flash va antes por el order)
            continue
        vistos.add(clave)
        out.append({"id": gid, "nombre": nombre, "grupo": grupo, "_mb": size / 1e6})
    return out


def main():
    ruta = sys.argv[1]
    lista = json.load(open(ruta, encoding="utf-8"))
    nuevos = [c for c in candidatos() if c["id"] not in {j["id"] for j in lista["juegos"]}]
    if "--grandes" in sys.argv:
        n = float(sys.argv[sys.argv.index("--grandes") + 1])
        print(",".join(c["id"] for c in nuevos if c["_mb"] > n)); return
    print(len(nuevos), "nuevos;", f"{sum(c['_mb'] for c in nuevos) / 1e3:.1f} GB;",
          dict(collections.Counter(c["grupo"] for c in nuevos)))
    if "--medir" in sys.argv:
        return
    for k, (nombre, _) in GRUPOS.items():
        lista["grupos"][k] = RAIZ + nombre
    lista["juegos"] += [{k: v for k, v in c.items() if not k.startswith("_")} for c in nuevos]
    # un juego por renglon, como esta escrito el archivo (no reformatear lo curado a mano)
    cuerpo = ",\n".join("    " + json.dumps(j, ensure_ascii=False) for j in lista["juegos"])
    cab = {k: v for k, v in lista.items() if k != "juegos"}
    txt = json.dumps(cab, ensure_ascii=False, indent=2)[:-2] + ',\n  "juegos": [\n' + cuerpo + "\n  ]\n}\n"
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from json_curado import _controlar          # leccion 262: ningun renglon viejo puede cambiar
    _controlar(open(ruta, encoding="utf-8").read(), txt)
    open(ruta, "w", encoding="utf-8").write(txt)
    print("escrito:", ruta, len(lista["juegos"]), "juegos en total")


if __name__ == "__main__":
    main()
