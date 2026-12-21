"""Resume las corridas de comparar-runners.ps1 (VIrage): cuadros por segundo, tirones y ruido de cada runner.

  python resumir-comparacion.py [carpeta de corridas] [desde AAAAMMDDTHHMM en UTC]
  python resumir-comparacion.py --autotest

Cuenta sobre frames.csv (un renglon por cuadro), no sobre el resumen de VIrage. El 1 % peor es el promedio del 1 %
de cuadros mas lentos, pasado a FPS. No descarta las corridas "contaminated": dice que programa metio la carga.
"""
import collections
import csv
import json
import statistics as st
import sys
from pathlib import Path

CORRIDAS = Path("C:/Games/_pruebas/gta6-comparacion/corridas")


def medidas(ms):
    ms = sorted(ms)
    n = len(ms)
    peor = ms[-max(1, n // 100):]
    return {
        "cuadros": n,
        "fps": 1000 * n / sum(ms),
        "p50": ms[n // 2],
        "p99": ms[min(n - 1, int(n * .99))],
        "bajo1": 1000 / (sum(peor) / len(peor)),
        "t50": sum(x > 50 for x in ms),
        "t100": sum(x > 100 for x in ms),
        "t500": sum(x > 500 for x in ms),
    }


def leer(carpeta):
    run = json.loads((carpeta / "run.json").read_text(encoding="utf-8"))
    # dos zonas pueden llamar igual a su pasada ("day-night"): se nombran por numero y nombre
    nombres = {str(p["index"]): f'{p["index"]}-{p["name"]}' for p in run.get("passes", [])}
    por_ruta = collections.defaultdict(list)
    f = carpeta / "frames.csv"
    if f.exists():
        with f.open(encoding="utf-8", newline="") as h:
            for r in csv.DictReader(h):
                if r["frametime_ms"]:
                    por_ruta[nombres.get(r["pass"], r["pass"])].append(float(r["frametime_ms"]))
    return run, por_ruta


def renglon(nombre, m):
    return (f"  {nombre:24s} {m['fps']:5.1f} FPS | 1% peor {m['bajo1']:5.1f} | mediana {m['p50']:5.1f} ms | p99 {m['p99']:6.1f} ms"
            f" | >50 ms {m['t50']:4d} | >100 ms {m['t100']:3d} | >500 ms {m['t500']:2d}")


def autotest():
    parejo = medidas([20.0] * 1000)
    tirones = medidas([20.0] * 990 + [200.0] * 10)
    assert abs(parejo["fps"] - 50) < 1e-9 and parejo["t100"] == 0 and abs(parejo["bajo1"] - 50) < 1e-9
    assert tirones["t100"] == 10 and abs(tirones["bajo1"] - 5) < 1e-9 and tirones["fps"] < 50
    print("autotest OK: lo parejo da 50 y 0 tirones; diez cuadros de 200 ms dan 10 tirones y 1 % peor en 5")


def main():
    if "--autotest" in sys.argv:
        return autotest()
    raiz = Path(sys.argv[1]) if len(sys.argv) > 1 else CORRIDAS
    desde = sys.argv[2] if len(sys.argv) > 2 else ""
    juntas = collections.defaultdict(lambda: collections.defaultdict(list))
    for runner in sorted(p for p in raiz.iterdir() if p.is_dir()):
        for c in sorted(p for p in runner.iterdir() if (p / "run.json").exists() and p.name >= desde):
            run, rutas = leer(c)
            print(f"== {runner.name}  {c.name}  {run.get('status')}  {run.get('reason') or ''}")
            todo = []
            for ruta, ms in rutas.items():
                print(renglon(ruta, medidas(ms)))
                juntas[runner.name][ruta].append(medidas(ms))
                todo += ms
            if todo:
                m = medidas(todo)
                print(renglon("TODO", m))
                juntas[runner.name]["TODO"].append(m)
    print("\n== medianas por runner (de las corridas de arriba)")
    for nombre, rutas in juntas.items():
        for ruta, ms in rutas.items():
            print(f"  {nombre:9s} {ruta:24s} n={len(ms)}  {st.median(m['fps'] for m in ms):5.1f} FPS  1% peor "
                  f"{st.median(m['bajo1'] for m in ms):5.1f}  >100 ms {st.median(m['t100'] for m in ms):5.1f}")


main()
