"""Una prueba por vez en esta maquina. Las pruebas usan puertos fijos (8791, 8783, 9333, 25594...) y dos sesiones se los pisaron el 24/12/2026
aunque las dos tenian escrita la regla: la regla no alcanza, esto la hace cumplir.

  python tienda/turno.py python tienda/probar_app.py       espera su turno, corre el comando y sale con su mismo codigo
  python tienda/turno.py --quien                           quien tiene el turno ahora
  python tienda/turno.py --probar                          dos a la vez no se pisan, y si la que lo tiene muere, el turno se suelta solo

El turno es un candado del sistema sobre un archivo, no un archivo que hay que acordarse de borrar: si el proceso muere, Windows lo suelta.
Un comando que ya corre adentro de un turno (TURNO=1) pasa sin pedir otro.
"""
import json, msvcrt, os, subprocess, sys, tempfile, time

CANDADO = os.path.join(tempfile.gettempdir(), "minecraft-turno")


def quien():
    try:
        with open(CANDADO + ".json", encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def tomar(h):
    h.seek(0)
    try:
        msvcrt.locking(h.fileno(), msvcrt.LK_NBLCK, 1)
        return True
    except OSError:
        return False


def correr(comando, tope=5400):
    if os.environ.get("TURNO"):
        return subprocess.call(comando)
    t0, dicho = time.time(), None
    with open(CANDADO, "a+b") as h:
        while not tomar(h):
            q = quien()
            if q != dicho:
                dicho = q
                print(f"turno: espero a «{q['que']}», que empezó {q['desde']}" if q else "turno: espero", flush=True)
            if time.time() - t0 > tope:
                print(f"turno: esperé {tope // 60} minutos y no se soltó", flush=True)
                return 75
            time.sleep(1)
        try:
            with open(CANDADO + ".json", "w", encoding="utf-8") as f:
                json.dump({"que": " ".join(comando)[-120:], "desde": time.strftime("%H:%M:%S"), "pid": os.getpid()}, f)
            return subprocess.call(comando, env=dict(os.environ, TURNO="1"))
        finally:
            os.remove(CANDADO + ".json")
            h.seek(0)
            msvcrt.locking(h.fileno(), msvcrt.LK_UNLCK, 1)


def probar():
    d = tempfile.mkdtemp(prefix="mc-turno-")
    f = os.path.join(d, "x.txt")
    uno = "import sys,time; h=open(sys.argv[1],'a'); h.write('('); h.flush(); time.sleep(1.5); h.write(')')"
    pedir = lambda: subprocess.Popen([sys.executable, os.path.abspath(__file__), sys.executable, "-c", uno, f], stdout=subprocess.PIPE, text=True, encoding="utf-8", env={k: v for k, v in dict(os.environ, PYTHONIOENCODING="utf-8").items() if k != "TURNO"})
    ps = [pedir() for _ in range(3)]
    dichos = [p.communicate()[0] for p in ps]
    orden = open(f).read()
    bien = orden == "()()()" and any("espero" in x for x in dichos)
    print(f"[{'BIEN' if bien else 'MAL'}] tres a la vez: de a una ({orden})")
    # sin el candado se pisan: la prueba tiene que poder dar rojo
    open(f, "w").close()
    ps = [subprocess.Popen([sys.executable, "-c", uno, f]) for _ in range(3)]
    [p.wait() for p in ps]
    rojo = open(f).read() != "()()()"
    print(f"[{'BIEN' if rojo else 'MAL'}] sin turno se pisan ({open(f).read()})")
    p = pedir(); time.sleep(0.8); p.kill(); p.wait()
    t0 = time.time(); p = pedir(); p.communicate()
    solto = time.time() - t0 < 8
    print(f"[{'BIEN' if solto else 'MAL'}] la que lo tenía murió: la siguiente entró en {time.time() - t0:.1f} s")
    return 0 if bien and rojo and solto else 1


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--probar"]:
        sys.exit(probar())
    if a == ["--quien"] or not a:
        q = quien()
        print(f"«{q['que']}», desde las {q['desde']}" if q else "nadie")
        sys.exit(0)
    sys.exit(correr([sys.executable] + a[1:] if a[0] == "python" else a))
