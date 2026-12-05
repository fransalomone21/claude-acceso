"""El contrato Casa <-> programa (docs/16 §5.5: 'un esquema que validan los dos lados; un campo renombrado da rojo').

  K1  el programa: cada campo que Lanzador.cs lee (S/I/B(x, "campo") y x["campo"]) esta en datos/contrato.json
  K2  la Casa: /api/mundos, /api/programa, /pack/mundo-<id>.json, /api/catalogo y /api/doctor/<id> traen sus campos
  S1  sabotaje del lado de la Casa: /api/mundos con 'puerto' renombrado -> ROJO nombrando /api/mundos.puerto
  S2  sabotaje del lado del programa: Lanzador.cs leyendo 'puertito' -> ROJO nombrando 'puertito'
Uso: python tienda/probar_contrato.py  (sale 0 si K1 y K2 verdes y S1 y S2 rojos por su motivo)
"""
import copy
import json
import os
import re
import sys
import urllib.request

AQUI = os.path.dirname(os.path.abspath(__file__))
CASA = "http://127.0.0.1:8765"
C = json.load(open(os.path.join(AQUI, "datos", "contrato.json"), encoding="utf-8"))


def campos_del_programa(fuente):
    return set(re.findall(r'\b[SIB]\(\w+, "(\w+)"', fuente)) | set(re.findall(r'\w+\["(\w+)"\]', fuente))


def falta_en_contrato(fuente):
    declarados = set(C["_opcionales"]) | set(C["_fuera_de_la_casa"])
    for ruta, d in C.items():
        if not ruta.startswith("_"):
            for k, v in d.items():
                declarados |= set(v) | ({k.split(" ", 1)[1]} if k.startswith("cada ") else set())
    return sorted(campos_del_programa(fuente) - declarados)


def falta_en_respuesta(ruta, resp):
    """Los campos del contrato que la respuesta no trae, como 'ruta.campo'."""
    d, out = C[ruta], []
    out += [f"{ruta}.{k}" for k in d.get("raiz", []) if k not in resp]
    for k, campos in d.items():
        if k.startswith("cada "):
            lista = resp.get(k.split(" ", 1)[1]) or []
            for i, item in enumerate(lista):
                out += [f"{ruta}.{k.split(' ', 1)[1]}[{i}].{c}" for c in campos if c not in item]
    return out


def leer(p):
    return json.load(urllib.request.urlopen(CASA + p, timeout=15))


def main():
    r = []
    fuente = open(os.path.join(AQUI, "lanzador", "Lanzador.cs"), encoding="utf-8").read()
    f = falta_en_contrato(fuente)
    r.append(not f)
    print(f"[{'BIEN' if not f else 'MAL'}] K1 el programa lee {len(campos_del_programa(fuente))} campos; fuera del contrato: {f or 'ninguno'}")
    mundos = leer("/api/mundos")
    vivo = next(m["id"] for m in mundos["mundos"] if m.get("estado") == "vivo")
    resp = {"/api/mundos": mundos, "/api/programa": leer("/api/programa"), "/pack/mundo-{id}.json": leer(f"/pack/mundo-{vivo}.json"),
            "/api/catalogo": leer("/api/catalogo"), "/api/doctor/{id}": leer(f"/api/doctor/{vivo}")}
    f = [x for ruta, v in resp.items() for x in falta_en_respuesta(ruta, v)]
    r.append(not f)
    print(f"[{'BIEN' if not f else 'MAL'}] K2 la Casa ({len(resp)} respuestas, mundo {vivo}): falta {f[:5] or 'nada'}")
    roto = copy.deepcopy(mundos)
    roto["mundos"][0]["port"] = roto["mundos"][0].pop("puerto")
    f = falta_en_respuesta("/api/mundos", roto)
    bien = any(x.endswith(".puerto") for x in f)
    r.append(bien)
    print(f"[{'BIEN' if bien else 'MAL'}] S1 sabotaje 'puerto' renombrado en /api/mundos: {f or 'no lo vio'}")
    f = falta_en_contrato(fuente + '\nS(m, "puertito");')
    bien = f == ["puertito"]
    r.append(bien)
    print(f"[{'BIEN' if bien else 'MAL'}] S2 sabotaje el programa lee 'puertito': {f or 'no lo vio'}")
    print(f"{sum(r)} de {len(r)} casos bien")
    return 0 if all(r) else 1


if __name__ == "__main__":
    sys.exit(main())
