"""Lo que le da vida a la app (docs/30 §5; L0-23), cada idea con su efecto mirado.

  python tienda/probar_vida.py [parte]      los casos (todas las partes, o una: navidad ...)
  python tienda/probar_vida.py --sabotaje   una rotura por idea, cada una con su caso en rojo
"""
import json, os, re, subprocess, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
WEB = os.path.join(AQUI, "web")
malos = []


def caso(n, bien, que=""):
    print(f"[{'BIEN' if bien else 'MAL'}] {n}" + (f": {que}" if que else ""), flush=True)
    if not bien:
        malos.append(n.split()[0])


def leer(f):
    with open(os.path.join(WEB, f), encoding="utf-8") as h:
        return h.read()


# ============================== Navidad: caras.js corrido de verdad, con la fecha en la direccion y con la de la compu ==============================

NODE = """
const vm = require('vm'), fuente = require('fs').readFileSync(0, 'utf8'), sale = {};
for (const f of %s) {
  const [compu, dir] = f.split('|'), D = class extends Date { constructor() { super(compu + 'T23:30:00'); } };
  const c = vm.createContext({ Date: D, URLSearchParams, encodeURIComponent, location: { search: dir ? '?hoy=' + dir : '' }, document: { createElement: () => ({}), head: { append() {} }, documentElement: { style: {} } } });
  sale[f] = vm.runInContext(fuente + ';Object.fromEntries(Object.keys(CARAS).map(k => [k, dibujo(k)]))', c);
}
console.log(JSON.stringify(sale));
"""


def caras(fechas, fuente=None):
    r = subprocess.run(["node", "-e", NODE % json.dumps(fechas)], input=fuente or leer("caras.js"), capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        sys.exit("caras.js no corre: " + r.stderr[-600:])
    return json.loads(r.stdout)


def navidad(fuente=None):
    f = ["2026-12-07", "2026-12-08", "2026-12-24", "2026-12-31", "2027-01-01", "2027-01-06", "2027-01-07", "2026-06-14", "2026-06-14|2026-12-31", "2026-12-24|2026-06-14", "2026-10-31"]
    r = caras(f, fuente)
    # que se ve en cada fecha, en las seis caras: «si» es en todas, «no» en ninguna, «a medias» es un error
    def hay(fecha, marca):
        n = sum(marca in d for d in r[fecha].values())
        return "si" if n == len(r[fecha]) else "no" if not n else "a medias"
    dice = {x: (hay(x, 'class="cae"'), hay(x, 'class="gorro"'), hay(x, 'class="fuego"')) for x in f}
    todo, nada = ("si", "si", "no"), ("no", "no", "no")
    caso("V1 nieve y gorritos del 8/12 al 6/1, en las seis caras", [dice[x] for x in ("2026-12-08", "2026-12-24", "2027-01-06")] == [todo] * 3, str(dice["2027-01-06"]))
    caso("V2 ni un día antes ni uno después, ni en junio", [dice[x] for x in ("2026-12-07", "2027-01-07", "2026-06-14")] == [nada] * 3)
    caso("V3 fuegos artificiales el 31 y el 1, con la nieve", [dice[x] for x in ("2026-12-31", "2027-01-01")] == [("si", "si", "si")] * 2)
    caso("V4 ?hoy= manda sobre la fecha de la compu, para los dos lados", (dice["2026-06-14|2026-12-31"], dice["2026-12-24|2026-06-14"]) == (("si", "si", "si"), nada))
    caso("V5 otra fecha es una fila de la tabla: el 31/10, gorro de bruja y sin nieve", dice["2026-10-31"] == ("no", "si", "no"))
    caso("V6 el que pidió menos movimiento lo ve quieto", bool(re.search(r"prefers-reduced-motion:reduce\) \{ \*, \*::before, \*::after \{ animation:none !important", leer("casa.css"))))


PARTES = {"navidad": navidad}


# ============================== sabotaje ==============================

def rota_navidad():
    s = leer("caras.js")
    a = "hoy >= f.de || hoy <= f.a"   # la fiesta que cruza el anio
    assert s.count(a) == 1
    navidad(s.replace(a, "hoy >= f.de && hoy <= f.a"))


ROTURAS = {"la Navidad no cruza el año": (rota_navidad, {"V1", "V3"})}


def main():
    if "--sabotaje" in sys.argv:
        bien = True
        for que, (f, quiero) in ROTURAS.items():
            malos.clear()
            f()
            ok = quiero <= set(malos)
            bien = bien and ok
            print(f"  => {'ROJO, como tiene que ser' if ok else 'NO SE VIO'}: {que} ({', '.join(malos)})", flush=True)
        sys.exit(0 if bien else 1)
    for p in [a for a in sys.argv[1:] if a in PARTES] or PARTES:
        PARTES[p]()
    print("TODO BIEN" if not malos else f"{len(malos)} MAL: {', '.join(malos)}")
    sys.exit(1 if malos else 0)


if __name__ == "__main__":
    main()
