"""El cuidador de la Casa de la PC (casa_pc.pyw; L1-16, L1-58), en una carpeta de juguete y en 127.0.0.1:8797.

  G1  ya habia una Casa andando, sin cuidador: se queda, y cuando esa Casa se cae la levanta
  G2  un segundo cuidador se va solo
  R   el cuidador de antes (ANTES) da rojo en G1
Uso: python tienda/turno.py python tienda/probar_cuidador.py
"""
import json, os, shutil, socket, subprocess, sys, tempfile, time

AQUI, PUERTO, ANTES = os.path.dirname(os.path.abspath(__file__)), 8797, "eb99e6dd"
CASA = """import http.server, json, sys
class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        b = json.dumps({"casa": "pc", "mundos": {}}).encode(); self.send_response(200); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
http.server.HTTPServer(("127.0.0.1", int(sys.argv[1])), H).serve_forever()
"""


def hay():
    with socket.socket() as s:
        s.settimeout(0.5)
        return s.connect_ex(("127.0.0.1", PUERTO)) == 0


def espera(f, tope):
    t0 = time.time()
    while time.time() - t0 < tope:
        if f():
            return True
        time.sleep(0.3)
    return False


def probar(fuente):
    d = tempfile.mkdtemp(prefix="mc-cuidador-")
    os.makedirs(os.path.join(d, "datos")); os.makedirs(os.path.join(d, "codigo", "tienda"))
    json.dump({"casa": "pc", "vecinas": []}, open(os.path.join(d, "datos", "casa.json"), "w"))
    casa = os.path.join(d, "codigo", "tienda", "tienda.py")
    open(casa, "w").write(CASA); open(os.path.join(d, "casa_pc.pyw"), "wb").write(fuente)
    env, ps = dict(os.environ, CASA_PUERTO=str(PUERTO), CASA_CADA="1"), []
    cuidar = lambda: ps.append(subprocess.Popen([sys.executable, os.path.join(d, "casa_pc.pyw")], env=env)) or ps[-1]
    try:
        huerfana = subprocess.Popen([sys.executable, casa, str(PUERTO)]); ps.append(huerfana)
        espera(hay, 10)
        c = cuidar(); time.sleep(3)
        queda = c.poll() is None
        otro = cuidar(); se_va = espera(lambda: otro.poll() is not None, 6)
        huerfana.kill(); huerfana.wait()
        return queda and espera(lambda: not hay(), 1) is not None and espera(hay, 12), se_va
    finally:
        [p.kill() for p in ps]
        r = subprocess.run(["powershell", "-NoProfile", "-Command", f"Get-CimInstance Win32_Process -Filter \"Name like 'python%'\" | Where-Object {{ $_.CommandLine -like '*{os.path.basename(d)}*' }} | ForEach-Object {{ Stop-Process -Id $_.ProcessId -Force }}"], capture_output=True)
        time.sleep(1); shutil.rmtree(d, ignore_errors=True)


if __name__ == "__main__":
    if hay():
        sys.exit(f":{PUERTO} ocupado")
    levanta, uno = probar(open(os.path.join(AQUI, "casa_pc.pyw"), "rb").read())
    viejo, _ = probar(subprocess.run(["git", "show", f"{ANTES}:./casa_pc.pyw"], cwd=AQUI, capture_output=True, check=True).stdout)
    for n, b in (("G1 cuida a la que ya estaba y la levanta si se cae", levanta), ("G2 el segundo cuidador se va", uno), ("R el de antes da rojo", not viejo)):
        print(f"[{'BIEN' if b else 'MAL'}] {n}")
    sys.exit(0 if levanta and uno and not viejo else 1)
