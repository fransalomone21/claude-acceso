"""Ajustes de la instancia Vegeta (1.21.4) para jugar fluido en la base sin perder lo lindo (Fran, 2026-11-30).
Se corre con el juego CERRADO (Minecraft reescribe sus archivos al salir). Uso: python vegeta-config.py <carpeta .minecraft>

- Photon: sin sombras de cofres/cajones y bloques con entidad (la base esta llena), sin sombras trazadas en pantalla
  (SSRT, lo mas caro), rayos de luz de color en la niebla apagados, distancia de sombras 128. Se queda: sombras
  de color, oclusion ambiental, reflejos, caustica del agua, luces de color.
- Xaero: los bichos amigos (las granjas), los items tirados y el resto de las entidades van como puntos en el
  radar, no como dibujitos; hostiles y jugadores siguen con su icono.
- Fresh Animations (EMF): baja el detalle de animacion lejos cuando caen los FPS (no se nota de cerca).
Cada archivo queda con copia .antes-vegeta-config la primera vez.
"""
import json, os, shutil, sys

mc = sys.argv[1]


def copia(p):
    if os.path.exists(p) and not os.path.exists(p + ".antes-vegeta-config"):
        shutil.copy2(p, p + ".antes-vegeta-config")


# Photon
p = os.path.join(mc, "shaderpacks", "Photon_v1.3b.zip.txt")
copia(p)
op = {}
if os.path.exists(p):
    for l in open(p, encoding="utf-8"):
        if "=" in l and not l.startswith("#"):
            k, v = l.rstrip("\n").split("=", 1)
            op[k] = v
op.update({"SHADOW_SSRT": "false", "BLOCK_ENTITY_SHADOWS": "false", "ENTITY_SHADOWS": "false",
           "AIR_FOG_COLORED_LIGHT_SHAFTS": "false", "shadowDistance": "128.0", "shadowMapResolution": "2048"})
with open(p, "w", encoding="utf-8") as f:
    f.write("".join(f"{k}={v}\n" for k, v in sorted(op.items())))
print("photon:", {k: op[k] for k in ("SHADOW_SSRT", "BLOCK_ENTITY_SHADOWS", "shadowDistance")})

# Xaero: radar
p = os.path.join(mc, "config", "xaero", "minimap", "profiles", "entity_radar_categories", "default.cfg.json")
if os.path.exists(p):
    copia(p)
    d = json.load(open(p, encoding="utf-8"))
    clave = "settingOverrides" if "settingOverrides" in d else "settings"
    puestos = []

    def walk(n):
        if n.get("name") in ("gui.xaero_entity_category_friendly", "gui.xaero_entity_category_items",
                             "gui.xaero_entity_category_other_entities"):
            n.setdefault(clave, {})["icons"] = 0.0
            puestos.append(n["name"].split("_")[-1])
        for c in n.get("subCategories", []):
            walk(c)
    walk(d)
    json.dump(d, open(p, "w", encoding="utf-8"), indent=2)
    print("xaero: puntos en", puestos)

# EMF
p = os.path.join(mc, "config", "entity_model_features.json")
if os.path.exists(p):
    copia(p)
    d = json.load(open(p, encoding="utf-8"))
    d["retainDetailOnLowFps"] = False
    json.dump(d, open(p, "w", encoding="utf-8"), indent=2)
    print("emf: retainDetailOnLowFps=False")
