"""200 selecciones al azar por las barreras 1 y 2 (docs/16 §5.5): cada una da ok o un motivo, nunca una excepcion.

Arma cartas al azar (semilla fija: la corrida se repite igual) con armar(..., hasta='jars'): resolver, dependencias
leidas de los jars, choques e incompatibles; sin servers ni publicar. Lo publicado de Fran se mide por SHA-1 antes y
despues. Sale 0 si las 200 dan ok o motivo y lo publicado quedo igual.
Uso: python tienda/probar_azar.py [cantidad] [semilla]
"""
import hashlib
import os
import random
import sys
import time
import traceback

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import armar as A  # noqa: E402
import mundos as M  # noqa: E402


def huellas():
    return {f: hashlib.sha1(open(os.path.join(M.PUBLICADO, f), "rb").read()).hexdigest()
            for f in sorted(os.listdir(M.PUBLICADO)) if os.path.isfile(os.path.join(M.PUBLICADO, f))}


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    rnd = random.Random(int(sys.argv[2]) if len(sys.argv) > 2 else 20261205)
    _, cur = A.cargar()
    ids = [c["id"] for c in cur["cartas"]]
    antes = huellas()
    ok = motivo = 0
    malas = []
    t0 = time.time()
    for i in range(n):
        sel = rnd.sample(ids, rnd.randint(1, min(25, len(ids))))
        try:
            r = A.armar(cartas=sel, hasta="jars", log=lambda *a, **k: None)
            if isinstance(r, dict) and r.get("ok"):
                ok += 1
            elif isinstance(r, dict) and str(r.get("motivo") or "").strip():
                motivo += 1
            else:
                malas.append((sel, f"sin ok ni motivo: {r!r}"[:200]))
        except Exception as e:
            malas.append((sel, f"EXCEPCION {type(e).__name__}: {e} | {traceback.format_exc().splitlines()[-3].strip()}"[:300]))
        if (i + 1) % 25 == 0:
            print(f"  {i + 1}/{n}: {ok} ok, {motivo} con motivo, {len(malas)} mal ({time.time() - t0:.0f} s)", flush=True)
    # controles: el camino del rechazo tambien tiene que correr sin excepcion y nombrar el motivo
    controles = []
    for nombre, extra, palabra in (("choque Cosmicore + Galosphere", ("cosmicore", "galosphere"), "cosmicore"),
                                   ("castigo Tough As Nails", ("tough-as-nails",), "tough")):
        try:
            r = A.armar(cartas=ids[:1], slugs_extra=extra, hasta="jars", log=lambda *a, **k: None)
            m = str(r.get("motivo") or "")
            controles.append(not r.get("ok") and palabra in m.lower())
            print(f"  [{'BIEN' if controles[-1] else 'MAL'}] control {nombre}: ok={r.get('ok')} motivo={m[:120]}")
        except Exception as e:
            controles.append(False)
            print(f"  [MAL] control {nombre}: EXCEPCION {type(e).__name__}: {e}")
    if not all(controles):
        malas.append((["controles"], "un control del rechazo no dio su motivo"))
    igual = huellas() == antes
    for sel, que in malas[:5]:
        print(f"  MAL {sel[:6]}...: {que}")
    bien = not malas and igual
    print(f"[{'BIEN' if bien else 'MAL'}] {n} selecciones al azar: {ok} ok, {motivo} con motivo, {len(malas)} mal; "
          f"lo publicado de Fran {'igual' if igual else 'CAMBIO'} ({time.time() - t0:.0f} s)")
    return 0 if bien else 1


if __name__ == "__main__":
    sys.exit(main())
