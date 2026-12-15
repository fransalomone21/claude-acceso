# Sirve carpetas de SOLO LECTURA a una lista de IPs (juegos-casa, 2026-12-13: Friv a la compu de Agus por ZeroTier).
#   python servir_carpetas.py --manifiesto m.json --ip 10.147.20.3 --permitir 10.147.20.6 [--puerto 8133]
# El manifiesto (lo arma compartir-friv.ps1) dice que archivos se sirven: nada fuera de el se puede pedir, ni con
# '..' ni con rutas absolutas (se sirve por NUMERO de entrada, no por ruta). Una IP que no esta en --permitir recibe
# 403 y queda anotada. Rutas:  /  (pagina con las instrucciones)   /manifiesto.json   /traer.ps1   /a/<n>  (archivo n)
# Soporta Range (retomar un archivo grande cortado). Ctrl+C lo cierra: sin la ventana abierta no hay nada servido.
import argparse, ipaddress, json, os, sys, time
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler

ap = argparse.ArgumentParser()
ap.add_argument('--manifiesto', required=True)
ap.add_argument('--ip', required=True, help='IP propia donde escuchar (la de ZeroTier)')
ap.add_argument('--permitir', required=True, nargs='+', help='IPs o redes (192.168.1.0/24) que pueden bajar')
ap.add_argument('--puerto', type=int, default=8133)
ap.add_argument('--extra', nargs='*', default=[], help='nombre=ruta de archivos sueltos (traer.ps1, la pagina)')
ap.add_argument('--registro', help='archivo donde anotar cada pedido (para poder medir despues si se bajo)')
a = ap.parse_args()
REG = open(a.registro, 'a', encoding='utf-8', buffering=1) if a.registro else None

def anotar(cli, cod, ruta, n_bytes):
    if REG:
        REG.write(f'{time.strftime("%Y-%m-%d %H:%M:%S")}\t{cli}\t{cod}\t{ruta}\t{n_bytes}\n')

with open(a.manifiesto, encoding='utf-8-sig') as f:
    M = json.load(f)
ARCH = M['archivos']                      # [{origen, destino, tam, sha256}]
EXTRA = dict(x.split('=', 1) for x in a.extra)
PERM = [ipaddress.ip_network(x, strict=False) for x in a.permitir]   # una IP sola es una red de una
pedidos = {'ok': 0, 'negados': 0}

class H(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

    def _negar(self, cod, msg):
        anotar(self.client_address[0], cod, self.path, 0)
        self.send_response(cod); self.send_header('Content-Type', 'text/plain; charset=utf-8'); self.end_headers()
        self.wfile.write(msg.encode('utf-8'))

    def _archivo(self, ruta, tipo='application/octet-stream'):
        tam = os.path.getsize(ruta); ini, fin = 0, tam - 1
        rng = self.headers.get('Range')
        if rng and rng.startswith('bytes='):
            a_, b_ = rng[6:].split('-', 1)
            ini = int(a_) if a_ else 0
            fin = min(int(b_), tam - 1) if b_ else tam - 1
            if ini >= tam or fin < ini:
                return self._negar(416, 'rango fuera del archivo')
            self.send_response(206); self.send_header('Content-Range', f'bytes {ini}-{fin}/{tam}')
        else:
            self.send_response(200)
        self.send_header('Content-Type', tipo); self.send_header('Content-Length', str(fin - ini + 1))
        self.send_header('Accept-Ranges', 'bytes'); self.end_headers()
        enviados = 0
        try:
            with open(ruta, 'rb') as f:
                f.seek(ini); quedan = fin - ini + 1
                while quedan > 0:
                    b = f.read(min(1 << 20, quedan))
                    if not b:
                        break
                    self.wfile.write(b); quedan -= len(b); enviados += len(b)
        finally:
            anotar(self.client_address[0], 206 if rng else 200, self.path, enviados)

    def do_GET(self):
        cli = self.client_address[0]
        if not any(ipaddress.ip_address(cli) in red for red in PERM):
            pedidos['negados'] += 1
            print(f'{time.strftime("%H:%M:%S")}  NEGADO a {cli}: {self.path}', flush=True)
            return self._negar(403, 'esta compu no esta en la lista')
        p = self.path.split('?', 1)[0]
        try:
            if p == '/manifiesto.json':
                return self._archivo(a.manifiesto, 'application/json')
            if p.lstrip('/') in EXTRA:
                n = p.lstrip('/')
                return self._archivo(EXTRA[n], 'text/html; charset=utf-8' if n.endswith('.html') else 'text/plain; charset=utf-8')
            if p == '/' and 'index.html' in EXTRA:
                return self._archivo(EXTRA['index.html'], 'text/html; charset=utf-8')
            if p.startswith('/a/'):
                n = int(p[3:])
                if not 0 <= n < len(ARCH):
                    return self._negar(404, 'no existe')
                pedidos['ok'] += 1
                if pedidos['ok'] % 200 == 0 or ARCH[n]['tam'] > 200 * 1024 * 1024:
                    print(f'{time.strftime("%H:%M:%S")}  {cli} lleva {pedidos["ok"]} de {len(ARCH)} pedidos ({ARCH[n]["destino"]})', flush=True)
                return self._archivo(ARCH[n]['origen'])
            return self._negar(404, 'no existe')
        except (ConnectionError, BrokenPipeError):
            pass
        except ValueError:
            return self._negar(400, 'pedido mal formado')

s = ThreadingHTTPServer((a.ip, a.puerto), H)
tot = sum(x['tam'] for x in ARCH) / 1024**3
print(f'Sirviendo {len(ARCH)} archivos ({tot:.1f} GB) en http://{a.ip}:{a.puerto}/  solo para: {", ".join(a.permitir)}')
print('Ctrl+C (o cerrar esta ventana) corta todo.', flush=True)
if os.name == 'nt':      # que la compu no se suspenda mientras sirve (se suelta solo al cerrar)
    import ctypes
    ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
try:
    s.serve_forever()
except KeyboardInterrupt:
    print(f'cerrado. pedidos servidos: {pedidos["ok"]}, negados: {pedidos["negados"]}')
