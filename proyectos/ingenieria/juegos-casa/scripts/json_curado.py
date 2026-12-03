"""Agregar a un JSON curado a mano (catalogo.json, era-flash.json) sin reformatearlo.

Leccion 262 (2026-09-27, repetida el 2026-12-03 aca): json.dump sobre un JSON con formato propio lo reescribe
entero (2045+/175- por cinco juegos). Esto inserta texto y exige que cada renglon que habia siga estando.

  agregar_a_lista(ruta, clave, nuevos)   agrega objetos, uno por renglon, al final de la lista "clave"
  python -I json_curado.py sabotaje       prueba que el control da rojo con un reformateo
"""
import json, re, sys


def _controlar(viejo, nuevo):
    json.loads(nuevo)
    faltan = [r for r in viejo.splitlines() if r.strip() and r.rstrip(",") not in {x.rstrip(",") for x in nuevo.splitlines()}]
    if faltan:
        raise ValueError(f"se perderia el formato: {len(faltan)} renglones viejos cambiaron (el primero: {faltan[0][:80]!r})")


def agregar_a_lista(ruta, clave, nuevos, sangria="    "):
    viejo = open(ruta, encoding="utf-8", newline="").read()
    m = re.search(r'\n(\s*)\]', viejo[viejo.index(f'"{clave}": ['):])
    corte = viejo.index(f'"{clave}": [') + m.start()
    texto = viejo[:corte] + "".join(",\n" + sangria + json.dumps(n, ensure_ascii=False) for n in nuevos) + viejo[corte:]
    _controlar(viejo, texto)
    open(ruta, "w", encoding="utf-8", newline="").write(texto)


if __name__ == "__main__" and sys.argv[1:] == ["sabotaje"]:
    viejo = '{\n  "juegos": [\n    {"id": "a"}\n  ]\n}\n'
    try:
        _controlar(viejo, json.dumps(json.loads(viejo), indent=1))
        print("VERDE: el control esta ciego"); sys.exit(1)
    except ValueError as e:
        print("ROJO como debe:", e)
    _controlar(viejo, '{\n  "juegos": [\n    {"id": "a"},\n    {"id": "b"}\n  ]\n}\n')
    print("y el agregado bien hecho pasa")
