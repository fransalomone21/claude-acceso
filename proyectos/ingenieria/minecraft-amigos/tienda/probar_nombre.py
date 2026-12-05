"""Que nombres de jugador acepta el server, medido por el efecto (rojo 1 de V1; L1-13, R-01).

Levanta un server NeoForge 1.21.1 DESCARTABLE (sin mods, mundo plano, puerto 25597, RCON 25594 con clave al azar que
no se imprime) en una carpeta aparte, y para cada nombre:
  1. un cliente minimo (protocolo 767, sin conexion) hace el login entero: login -> configuracion -> juego;
     el veredicto sale del server: el rechazo que manda o la linea '<nombre> joined the game' de su log;
  2. con el jugador adentro, por RCON: 'op <nombre>', 'tp <nombre> 0 120 0' sin comillas y 'tp "<nombre>" ...'
     con comillas; se anota lo que contesta el server; despues 'deop'.
Controles: 'Malita :3' tiene que salir rechazado (es lo que vio V1) y 'malita_3' tiene que entrar; si alguno no da
eso, el instrumento no discrimina y el resultado del nombre pedido no vale.
Uso: python tienda/probar_nombre.py ["malita:3" ...]  (sale 0 si los controles dan lo esperado)
"""
import hashlib
import os
import re
import secrets
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import threading
import time
import uuid
import zlib

PRUEBA = r"C:\Users\frans\MinecraftServer\tienda\prueba"   # de ahi salen las librerias de NeoForge (no se tocan)
JAVA = os.path.join(os.environ.get("APPDATA", ""), "PrismLauncher", "java", "java-runtime-delta", "bin", "java.exe")
NEOFORGE = "21.1.267"
PROTOCOLO = 767   # 1.21.1
PUERTO, PUERTO_RCON = 25597, 25594
CONTROL_NO, CONTROL_SI = "Malita :3", "malita_3"


# --- el protocolo, lo minimo ---

def varint(n):
    n &= 0xFFFFFFFF
    out = b""
    while True:
        b, n = n & 0x7F, n >> 7
        if n:
            out += bytes([b | 0x80])
        else:
            return out + bytes([b])


def leer_varint(buf, i):
    n = s = 0
    while True:
        b = buf[i]
        i += 1
        n |= (b & 0x7F) << s
        s += 7
        if not b & 0x80:
            return n, i


def cadena(s):
    b = s.encode("utf-8")
    return varint(len(b)) + b


def texto(d):
    """El motivo de un corte, legible (JSON en login, NBT despues): sus tramos imprimibles."""
    return " ".join(re.findall(r"[\x20-\x7e\u00a0-\uffff]{3,}", d.decode("utf-8", "replace")))[:300]


class Cliente:
    def __init__(self, puerto):
        self.s = socket.create_connection(("127.0.0.1", puerto), timeout=20)
        self.umbral = -1
        self.lock = threading.Lock()

    def _recv(self, k):
        d = b""
        while len(d) < k:
            c = self.s.recv(k - len(d))
            if not c:
                raise ConnectionError("el server cerro la conexion")
            d += c
        return d

    def enviar(self, pid, datos=b""):
        cuerpo = varint(pid) + datos
        if self.umbral >= 0:
            cuerpo = (varint(len(cuerpo)) + zlib.compress(cuerpo)) if len(cuerpo) >= self.umbral else varint(0) + cuerpo
        with self.lock:
            self.s.sendall(varint(len(cuerpo)) + cuerpo)

    def recibir(self):
        n = s = 0
        while True:
            b = self._recv(1)[0]
            n |= (b & 0x7F) << s
            s += 7
            if not b & 0x80:
                break
        d = self._recv(n)
        if self.umbral >= 0:
            largo, i = leer_varint(d, 0)
            d = zlib.decompress(d[i:]) if largo else d[i:]
        pid, i = leer_varint(d, 0)
        return pid, d[i:]


def entrar(nombre, puerto):
    """(estado, detalle, cliente): estado = 'rechazado' | 'cortado' | 'adentro'."""
    c = Cliente(puerto)
    c.enviar(0x00, varint(PROTOCOLO) + cadena("127.0.0.1") + struct.pack(">H", puerto) + varint(2))
    perfil = uuid.UUID(bytes=hashlib.md5(("OfflinePlayer:" + nombre).encode("utf-8")).digest(), version=3)
    c.enviar(0x00, cadena(nombre) + perfil.bytes)
    while True:                                   # login
        pid, d = c.recibir()
        if pid == 0x03:
            c.umbral = leer_varint(d, 0)[0]
        elif pid == 0x00:
            return "rechazado", f"en el login: {texto(d)}", None
        elif pid == 0x01:
            return "rechazado", "pide cifrado (online-mode)", None
        elif pid == 0x04:                         # pedido de plugin (NeoForge): 'no entiendo'
            c.enviar(0x02, varint(leer_varint(d, 0)[0]) + b"\x00")
        elif pid == 0x05:                         # pedido de cookie: no hay
            c.enviar(0x01, d + b"\x00")
        elif pid == 0x02:
            c.enviar(0x03)                        # login reconocido
            break
    c.enviar(0x00, cadena("es_es") + bytes([2]) + varint(0) + b"\x01" + bytes([0x7F]) + varint(1) + b"\x00\x01")
    while True:                                   # configuracion
        pid, d = c.recibir()
        if pid == 0x02:
            return "cortado", f"en la configuracion: {texto(d)}", None
        if pid == 0x03:
            c.enviar(0x03)
            break
        if pid == 0x04:
            c.enviar(0x04, d[:8])
        elif pid == 0x05:
            c.enviar(0x05, d[:4])
        elif pid == 0x0E:
            c.enviar(0x07, d)                     # los mismos packs que conoce el server
        elif pid == 0x00:
            c.enviar(0x01, d + b"\x00")
    c.corte = None

    def mantener():                               # juego: responder los keep alive hasta que se cierre
        try:
            while True:
                pid, d = c.recibir()
                if pid == 0x26:
                    c.enviar(0x18, d[:8])
                elif pid == 0x1D:
                    c.corte = texto(d)
                    return
        except (OSError, ConnectionError, zlib.error, IndexError):
            return
    threading.Thread(target=mantener, daemon=True).start()
    return "adentro", "login y configuracion completos", c


# --- RCON ---

class Rcon:
    def __init__(self, puerto, clave):
        self.s = socket.create_connection(("127.0.0.1", puerto), timeout=10)
        self.n = 0
        if self._pedir(3, clave)[0] == -1:
            raise RuntimeError("RCON rechazo la clave")

    def _pedir(self, tipo, cuerpo):
        self.n += 1
        p = struct.pack("<ii", self.n, tipo) + cuerpo.encode("utf-8") + b"\x00\x00"
        self.s.sendall(struct.pack("<i", len(p)) + p)
        largo = struct.unpack("<i", self.s.recv(4))[0]
        d = b""
        while len(d) < largo:
            d += self.s.recv(largo - len(d))
        rid = struct.unpack("<i", d[:4])[0]
        return rid, d[8:-2].decode("utf-8", "replace")

    def __call__(self, cmd):
        return re.sub(r"\u00a7.", "", self._pedir(2, cmd)[1]).strip()


# --- el server descartable ---

def armar_server(d, clave):
    shutil.copytree(os.path.join(PRUEBA, "libraries"), os.path.join(d, "libraries"))
    open(os.path.join(d, "eula.txt"), "w").write("eula=true\n")
    open(os.path.join(d, "user_jvm_args.txt"), "w").write("-Xms1G\n-Xmx2G\n")
    props = {"online-mode": "false", "server-port": PUERTO, "enable-rcon": "true", "rcon.port": PUERTO_RCON,
             "rcon.password": clave, "level-name": "nombres", "level-type": "minecraft\\:flat", "spawn-protection": 0,
             "generate-structures": "false", "view-distance": 2, "simulation-distance": 2, "max-players": 4,
             "motd": "prueba de nombres (descartable)"}
    open(os.path.join(d, "server.properties"), "w").write("".join(f"{k}={v}\n" for k, v in props.items()))


def log_de(d):
    try:
        return open(os.path.join(d, "logs", "latest.log"), encoding="utf-8", errors="replace").read()
    except OSError:
        return ""


def esperar(d, patron, seg, proc=None):
    fin = time.time() + seg
    while time.time() < fin:
        if re.search(patron, log_de(d)):
            return True
        if proc is not None and proc.poll() is not None:
            return False
        time.sleep(1)
    return False


def probar(nombre, d, rcon):
    estado, detalle, c = entrar(nombre, PUERTO)
    r = {"nombre": nombre, "estado": estado, "detalle": detalle}
    if c is None:
        m = re.findall(r".*(?:Invalid characters|lost connection|Disconnecting).*", log_de(d))
        r["log"] = m[-1].strip()[-160:] if m else ""
        return r
    r["joined"] = esperar(d, re.escape(nombre) + r" joined the game", 20)
    if r["joined"]:
        r["op"] = rcon(f"op {nombre}")
        r["tp sin comillas"] = rcon(f"tp {nombre} 0 120 0")
        r["tp con comillas"] = rcon(f'tp "{nombre}" 0 120 0')
        r["deop"] = rcon(f"deop {nombre}")
    c.s.close()
    esperar(d, re.escape(nombre) + r" left the game", 10)
    return r


def main(nombres):
    d = tempfile.mkdtemp(prefix="mc-nombres-")
    clave = secrets.token_hex(16)
    proc = None
    try:
        armar_server(d, clave)
        t0 = time.time()
        proc = subprocess.Popen([JAVA, "@user_jvm_args.txt", f"@libraries/net/neoforged/neoforge/{NEOFORGE}/win_args.txt",
                                 "nogui"], cwd=d, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL,
                                stderr=subprocess.DEVNULL, creationflags=0x08000000)
        if not esperar(d, r"Done \(", 300, proc):
            print(f"[REVENTO] el server descartable no termino de arrancar (log en {d}\\logs)")
            return 2
        print(f"server descartable NeoForge {NEOFORGE} sin mods arriba en {time.time() - t0:.0f} s (:{PUERTO})")
        rcon = Rcon(PUERTO_RCON, clave)
        res = [probar(n, d, rcon) for n in [CONTROL_NO, CONTROL_SI] + nombres]
        for r in res:
            print(f"- '{r['nombre']}': {r['estado']} ({r['detalle']})" + (f"; log: {r['log']}" if r.get("log") else ""))
            for k in ("joined", "op", "tp sin comillas", "tp con comillas", "deop"):
                if k in r:
                    print(f"    {k}: {r[k]}")
        bien_no = res[0]["estado"] == "rechazado" and "Invalid characters" in (res[0]["detalle"] + res[0].get("log", ""))
        bien_si = res[1].get("joined") is True
        print(f"[{'BIEN' if bien_no else 'MAL'}] control '{CONTROL_NO}' rechazado por caracteres invalidos (lo de V1)")
        print(f"[{'BIEN' if bien_si else 'MAL'}] control '{CONTROL_SI}' entra")
        try:
            rcon("stop")
        except OSError:
            pass
        proc.wait(timeout=60)
        return 0 if bien_no and bien_si else 1
    finally:
        if proc is not None and proc.poll() is None:
            proc.kill()
        shutil.rmtree(d, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:] or ["malita:3"]))
