"""La Casa sin ventana: lo que corre la tarea 'mc-casa' al iniciar sesion en la note (rojo 3 de V1; L1-36, L0-10).

Si :8765 ya contesta, no hace nada. Si no, corre tienda.py con la salida a MinecraftServer\\tienda\\casa.log (pythonw no
tiene consola: sin esto un print a la nada se pierde). La tarea la instala y la saca casa-al-iniciar.ps1.
"""
import os
import runpy
import socket
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(os.path.expanduser("~"), "MinecraftServer", "tienda", "casa.log")
PUERTO = 8765


def escucha(p):
    try:
        socket.create_connection(("127.0.0.1", p), timeout=2).close()
        return True
    except OSError:
        return False


if __name__ == "__main__":
    if escucha(PUERTO):
        sys.exit(0)
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    if os.path.exists(LOG) and os.path.getsize(LOG) > 5 * 1024 * 1024:
        os.replace(LOG, LOG + ".1")
    sys.stdout = sys.stderr = open(LOG, "a", encoding="utf-8", buffering=1)
    os.chdir(AQUI)
    sys.path.insert(0, AQUI)
    sys.argv = [os.path.join(AQUI, "tienda.py")]
    runpy.run_path(sys.argv[0], run_name="__main__")
