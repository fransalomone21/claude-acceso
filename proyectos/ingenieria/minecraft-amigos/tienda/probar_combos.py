"""Las combinaciones que ofrece la app, probadas enteras y sin publicar nada: el server de prueba con su presupuesto de tick y el juego hasta el
menu (L1-05, L1-24, L1-37), como al tocar «Probar y poner». Y L1-29: Full Minecrafty genera los biomas de siempre, con /locate biome de seis; de
control va uno que en ese mundo no existe y tiene que dar que no. Los puntajes los mira aspectos.py --calibrar, que tarda segundos.

  python tienda/turno.py python tienda/probar_combos.py [id ...]     unos 4 minutos cada una; abre Minecraft en esta maquina
  python tienda/turno.py python tienda/probar_combos.py --biomas     solo los biomas (no abre el juego)
"""
import os, shutil, subprocess, sys, threading, time

import armar as A

SEIS = ("plains", "cherry_grove", "desert", "mangrove_swamp", "taiga", "jungle")   # llanura, cerezal, desierto, manglar, taiga, jungla
CONTROL = "the_void"
MUNDO = os.path.join(A.PRUEBA, "prueba-mundo")
malos = []


def caso(n, bien, que=""):
    print(f"[{'BIEN' if bien else 'MAL'}] {n}" + (f": {que}" if que else ""), flush=True)
    if not bien:
        malos.append(n)


class HastaAca(Exception):
    pass


def entera(c):
    """Todo el camino de «Probar y poner», cortado justo antes de publicar."""
    def cortar():
        raise HastaAca
    log, t = [], time.time()
    try:
        r = A.armar(combo=c["id"], log=log.append, antes_de_publicar=cortar)
        bien, motivo = False, r["motivo"]
    except HastaAca:
        bien, motivo = True, " | ".join(l for l in log if "prueba" in l and ("arranco" in l or "tick mediana" in l or "cliente" in l))
    caso(f"{c['nombre']} ({len(c['cartas'])} cartas): server y juego", bien, f"{time.time() - t:.0f} s. {motivo}"[:420])


def biomas(combo="full-minecrafty", semillas=("20261226", "7", "1234")):
    """Los seis tienen que aparecer; con una semilla puede quedar uno lejos, asi que se prueban hasta tres."""
    r = A.armar(combo=combo, hasta="jars", log=lambda l: None)
    es, hallados, control = r["es"], {}, None
    A.lado_por_jar(es, lambda l: None)
    props = os.path.join(A.PRUEBA, "server.properties")
    antes = open(props, encoding="utf-8").read() if os.path.exists(props) else None
    try:
        for s in semillas:
            shutil.rmtree(MUNDO, ignore_errors=True)
            A.preparar_server(A.PRUEBA, es, A.PUERTO_PRUEBA, "prueba-mundo", lambda l: None, reglas={"level-seed": s})
            p = subprocess.Popen(A.comando_server(), cwd=A.PRUEBA, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
            salida = []
            threading.Thread(target=lambda: salida.extend(iter(p.stdout.readline, "")), daemon=True).start()

            def esperar(de, tope, *textos):
                hasta = time.time() + tope
                while time.time() < hasta and p.poll() is None:
                    for l in salida[de:]:
                        if any(x in l for x in textos):
                            return l.strip()
                    time.sleep(.3)

            if not esperar(0, A.TOPE_PRUEBA_S, "For help"):
                p.kill()
                caso(f"L1-29 el server de «{combo}» arranca", False, (salida or ["sin salida"])[-1].strip())
                return
            for b in [b for b in SEIS if b not in hallados] + ([CONTROL] if control is None else []):
                de = len(salida)
                p.stdin.write(f"locate biome minecraft:{b}\n"); p.stdin.flush()
                l = esperar(de, 120, f"The nearest minecraft:{b}", "Could not find a biome")
                if b == CONTROL:
                    control = l or "no contestó"
                elif l and "The nearest" in l:
                    hallados[b] = l.split("The nearest ")[1] + f" (semilla {s})"
            p.stdin.write("stop\n"); p.stdin.flush()
            try:
                p.wait(90)
            except subprocess.TimeoutExpired:
                p.kill()
            if len(hallados) == len(SEIS):
                break
    finally:
        shutil.rmtree(MUNDO, ignore_errors=True)
        if antes is not None:
            open(props, "w", encoding="utf-8").write(antes)
    caso("control: un bioma que ese mundo no tiene da que no", "Could not find" in (control or ""), control)
    for b in SEIS:
        caso(f"L1-29 «{combo}» genera {b}", b in hallados, hallados.get(b, "no apareció con ninguna semilla"))


if __name__ == "__main__":
    pedidas = [a for a in sys.argv[1:] if not a.startswith("--")]
    if "--biomas" not in sys.argv:
        for c in A.cargar()[1]["combos"]:
            if c["id"] in pedidas if pedidas else not c.get("oculta"):
                entera(c)
    if "--biomas" in sys.argv or not pedidas:
        biomas()
    print("TODO BIEN" if not malos else f"{len(malos)} MAL: {', '.join(malos)}")
    sys.exit(1 if malos else 0)
