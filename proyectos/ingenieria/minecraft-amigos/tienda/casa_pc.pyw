"""La Casa de la PC (docs/25): mantiene prendida tienda.py con el MISMO codigo que la note. Lo instala y lo saca
paquete/instalar-casa-pc.ps1; arranca al iniciar sesion.

  <aca>\\python\\      el Python embebido         <aca>\\codigo\\   lo que sirve la note en /casa/codigo.zip
  <aca>\\datos\\       casa.json, los mundos, los testigos (TIENDA_RAIZ)         <aca>\\casa.log

Cada minuto: si la Casa se cayo la levanta; si la note publica otro codigo y aca no hay ningun server prendido, se iguala. Si al
arrancar ya hay una Casa (quedo de un cuidador que murio), la cuida igual: el 2026-12-24 se iba, y la dejo siete horas sin nadie.
"""
import hashlib, io, json, msvcrt, os, re, shutil, socket, subprocess, sys, time, urllib.request, zipfile

AQUI = os.path.dirname(os.path.abspath(__file__))
DATOS, CODIGO = os.path.join(AQUI, "datos"), os.path.join(AQUI, "codigo")
PUERTO = int(os.environ.get("CASA_PUERTO", "8765"))
CADA = float(os.environ.get("CASA_CADA", "60"))
ABRIR = urllib.request.build_opener(urllib.request.ProxyHandler({})).open


def anotar(t):
    f = os.path.join(AQUI, "casa.log")
    if os.path.exists(f) and os.path.getsize(f) > 5 << 20:
        os.replace(f, f + ".1")
    with open(f, "a", encoding="utf-8") as h:
        h.write(time.strftime("%Y-%m-%d %H:%M:%S ") + t + "\n")


def de_la_note(ruta):
    """Los bytes de una ruta de la Casa que publica, o None si no contesta."""
    c = json.load(open(os.path.join(DATOS, "casa.json"), encoding="utf-8-sig"))
    hosts = [h for v in c["vecinas"] if v.get("publica") for h in v["hosts"]]
    try:
        hosts += json.load(open(os.path.join(DATOS, "relevo", "vecinas.json"), encoding="utf-8")).get("note", [])
    except (OSError, ValueError):
        pass
    for h in hosts:
        host, _, puerto = h.partition(":")
        try:
            return ABRIR(f"http://{host}:{puerto or 8765}{ruta}", timeout=5).read()
        except OSError:
            continue
    return None


def sha_puesto():
    try:
        return open(os.path.join(CODIGO, "sha1.txt")).read().strip()
    except OSError:
        return None


def igualar():
    """Trae el codigo de la note si es otro. True si cambio. Lo que llega roto no se pone."""
    r = de_la_note("/api/codigo")
    quiero = json.loads(r).get("sha1") if r else None
    if not quiero or quiero == sha_puesto():
        return False
    z = de_la_note("/casa/codigo.zip")
    if not z or hashlib.sha1(z).hexdigest() != quiero:
        return False
    nuevo = CODIGO + ".nuevo"
    shutil.rmtree(nuevo, ignore_errors=True)
    zipfile.ZipFile(io.BytesIO(z)).extractall(nuevo)
    open(os.path.join(nuevo, "sha1.txt"), "w").write(quiero)
    shutil.rmtree(CODIGO + ".viejo", ignore_errors=True)
    if os.path.exists(CODIGO):
        os.replace(CODIGO, CODIGO + ".viejo")
    os.replace(nuevo, CODIGO)
    lanzador = os.path.join(CODIGO, "tienda", "casa_pc.pyw")
    if os.path.exists(lanzador):
        shutil.copy2(lanzador, os.path.abspath(__file__))   # vale desde el proximo inicio de sesion
    anotar(f"codigo de la note puesto: {quiero[:10]}")
    return True


def libre():
    """Ningun server prendido ni arrancando aca: se puede reiniciar la Casa."""
    try:
        ms = json.loads(ABRIR(f"http://127.0.0.1:{PUERTO}/api/relevo", timeout=5).read())["mundos"]
        return not any(m.get("en_uso") for m in ms.values())
    except (OSError, ValueError, KeyError):
        return False


def prender():
    env = dict(os.environ, TIENDA_RAIZ=DATOS, PYTHONUTF8="1", CASA_PUERTO=str(PUERTO))
    log = open(os.path.join(AQUI, "tienda.log"), "a", encoding="utf-8")
    anotar("prendo la Casa")
    return subprocess.Popen([sys.executable, os.path.join(CODIGO, "tienda", "tienda.py"), str(PUERTO)], env=env, stdin=subprocess.DEVNULL,
                            stdout=log, stderr=log, cwd=os.path.join(CODIGO, "tienda"),
                            creationflags=subprocess.CREATE_NO_WINDOW | subprocess.NORMAL_PRIORITY_CLASS)


class Ajena:
    """Una Casa de esta PC que prendio otro cuidador, ya muerto: se la mira por su puerto."""

    def poll(self):
        try:
            socket.create_connection(("127.0.0.1", PUERTO), timeout=2).close()
            return None
        except OSError:
            return 1

    def kill(self):
        r = subprocess.run(["netstat", "-ano", "-p", "TCP"], capture_output=True, text=True, errors="replace", creationflags=subprocess.CREATE_NO_WINDOW).stdout
        for pid in set(re.findall(rf":{PUERTO}\s+\S+:0\s+\S+\s+(\d+)", r)):
            subprocess.run(["taskkill", "/PID", pid, "/F"], capture_output=True, creationflags=subprocess.CREATE_NO_WINDOW)

    def wait(self):
        for _ in range(50):
            if self.poll() is not None:
                return
            time.sleep(0.2)


def main():
    unico = open(os.path.join(AQUI, "cuidador.lock"), "a+b")   # uno solo: el candado lo suelta Windows si este proceso muere
    unico.seek(0)
    try:
        msvcrt.locking(unico.fileno(), msvcrt.LK_NBLCK, 1)
    except OSError:
        return
    p = Ajena() if Ajena().poll() is None else None
    if p:
        anotar("ya había una Casa andando: la cuido")
    while True:
        try:
            if p is None or p.poll() is not None:
                igualar()
                if os.path.exists(os.path.join(CODIGO, "tienda", "tienda.py")):
                    p = prender()
            elif libre():
                r = de_la_note("/api/codigo")
                if r and json.loads(r).get("sha1") not in (None, sha_puesto()) and libre():
                    p.kill()
                    p.wait()
                    continue
        except Exception as e:
            anotar(f"error: {e}")
        time.sleep(CADA)


if __name__ == "__main__":
    main()
