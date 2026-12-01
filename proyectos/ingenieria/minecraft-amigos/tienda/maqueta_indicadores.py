"""Maqueta de los indicadores por aspecto (diseno de S4b, pedido de Fran: «didacticos» y que «se vea copado»).

Genera docs/maqueta-indicadores.html con los numeros REALES de aspectos.py para un combo: cada barra dice que mide,
cuanto da, por que (quien sube y quien baja, con su motivo) y que tocar para moverla. No es la pagina: es el diseno que
la S4b implementa en tienda/web/.

  python maqueta_indicadores.py [combo]     (por defecto: aventura)
"""
import html, os, sys
import aspectos as A

QUE_MIDE = {
    "dificultad": ("Qué tan bravo es sobrevivir", "Suben los jefes y los mobs más fuertes; bajan las comodidades como mochilas grandes."),
    "aventura": ("Cuánto hay para explorar y pelear", "Suben las estructuras, dimensiones, jefes y bichos nuevos."),
    "minecraftidad": ("Qué tan «Minecraft de siempre» se siente", "Arranca en 10. Bajan las dimensiones nuevas, los biomas que reemplazan a los de siempre y las máquinas; suben los mods que pulen lo que ya existe."),
    "granja": ("Cuánto hay para construir, cultivar y criar", "Suben la comida, la decoración, los animales de granja y los conejos."),
    "tecnica": ("Cuánto sistema hay que aprender", "Suben las máquinas (Create), la magia y el almacenamiento."),
    "visual": ("Cuánto cambia cómo se ve", "Suben los shaders, las texturas y las animaciones."),
    "peso": ("Cuánto le pide a la máquina", "Suma cada mod; los shaders suman más."),
}
ICONO = {"dificultad": "⚔️", "aventura": "🗺️", "minecraftidad": "🟩", "granja": "🐰", "tecnica": "⚙️", "visual": "✨", "peso": "🎒"}
COLOR = {"dificultad": "#e5533d", "aventura": "#e8a33d", "minecraftidad": "#5aa83c", "granja": "#d9779b",
         "tecnica": "#4f8fd6", "visual": "#a66ad6", "peso": "#7d8790"}


def palabra(p):
    return "nada" if p < 1 else "poco" if p < 3.5 else "medio" if p < 6.5 else "mucho" if p < 9 else "al palo"


def main():
    tabla, curado, catalogo = A.cargar()
    cid = sys.argv[1] if len(sys.argv) > 1 else "aventura"
    combo = next(c for c in curado["combos"] if c["id"] == cid)
    cartas = {c["id"]: c for c in curado["cartas"]}
    r = A.puntajes(combo["cartas"], tabla, curado, catalogo)
    motivo = {}
    for i in combo["cartas"]:
        for a, (v, ms) in A.aporte_carta(cartas[i], tabla, catalogo).items():
            motivo[(cartas[i]["nombre"], a)] = ms[-1]
    filas = []
    for a in tabla["aspectos"]:
        p = r[a]["puntaje"]; titulo, como = QUE_MIDE[a]
        def lista(xs, signo):
            return "".join('<li><b>%s</b> <span class="v %s">%+d</span> <i>%s</i></li>' % (
                html.escape(n), signo, v, html.escape(motivo.get((n, a), ""))) for n, v in xs)
        sub, baj = lista(r[a]["suben"], "mas"), lista(r[a]["bajan"], "menos")
        filas.append("""
<div class="ind">
  <div class="cab"><span class="ico">%s</span><span class="nom">%s</span><span class="num" style="color:%s">%.1f<small>/10</small></span><span class="pal">%s</span></div>
  <div class="barra"><div class="lleno" style="width:%d%%;background:%s"></div>%s</div>
  <div class="que">%s. <span>%s</span></div>
  <details><summary>¿Por qué da %.1f?</summary>
    <div class="por">%s%s</div></details>
</div>""" % (ICONO[a], tabla["nombres"][a], COLOR[a], p, palabra(p), int(p * 10), COLOR[a],
             "".join('<span class="marca" style="left:%d%%"></span>' % x for x in (25, 50, 75)),
             titulo, como, p,
             ('<p>Suben:</p><ul>%s</ul>' % sub) if sub else "",
             ('<p>Bajan:</p><ul>%s</ul>' % baj) if baj else ('<p class="nada">Nada lo baja.</p>' if a != "peso" else "")))
    perilla = "".join('<span class="esc%s">%s</span>' % (" on" if i == 1 else "", n) for i, n in enumerate(["Tranqui", "Vanilla+", "Bravo", "Muy bravo"]))
    out = """<!doctype html><html lang="es"><meta charset="utf-8"><title>Maqueta: indicadores</title>
<style>
body{font-family:"Segoe UI",sans-serif;background:#1e2128;color:#e8e8e8;margin:0;padding:24px;display:flex;gap:24px}
.panel{background:#2a2e37;border-radius:14px;padding:20px 22px;width:520px;box-shadow:0 6px 20px #0006}
h1{font-size:20px;margin:0 0 4px} .sub{color:#9aa3ad;font-size:13px;margin-bottom:16px}
.ind{margin:0 0 16px} .cab{display:flex;align-items:baseline;gap:8px}
.ico{font-size:20px} .nom{font-weight:600;font-size:15px;flex:1} .num{font-weight:700;font-size:20px} .num small{font-size:12px;color:#9aa3ad}
.pal{font-size:12px;color:#9aa3ad;width:52px;text-align:right}
.barra{position:relative;height:12px;background:#3a3f4a;border-radius:6px;margin:6px 0 4px;overflow:hidden}
.lleno{height:100%%;border-radius:6px;transition:width .4s} .marca{position:absolute;top:0;width:1px;height:100%%;background:#0004}
.que{font-size:12.5px;color:#c9ced4} .que span{color:#8e97a1}
details summary{cursor:pointer;color:#7fb8ff;font-size:12.5px;margin-top:3px}
.por{background:#232730;border-radius:8px;padding:6px 12px;margin-top:6px;font-size:12.5px}
.por p{margin:6px 0 2px;color:#9aa3ad} ul{margin:0;padding-left:18px} li i{color:#8e97a1}
.v{font-weight:700} .mas{color:#7ad17a} .menos{color:#ff8a7a} .nada{color:#8e97a1}
.perilla{display:flex;margin:6px 0 4px;border-radius:8px;overflow:hidden;border:1px solid #444b57}
.perilla span{flex:1;text-align:center;padding:6px 0;font-size:13px;color:#9aa3ad} .perilla .on{background:#e5533d;color:#fff;font-weight:600}
.nota{font-size:12px;color:#8e97a1}
</style>
<div class="panel"><h1>%s</h1><div class="sub">Así va a ser tu mundo · %d cartas · los números cambian al tildar</div>%s</div>
<div class="panel" style="width:360px;height:fit-content"><h1>Perilla de dificultad</h1>
<div class="sub">Mueve un conjunto de mods de dificultad de una; la barra roja lo muestra al instante.</div>
<div class="perilla">%s</div>
<p class="nota">Tranqui saca los jefes que aparecen solos · Vanilla+ es el balance de siempre · Bravo suma mobs más listos ·
Muy bravo suma mobs más fuertes y menos recursos.</p></div>
</html>""" % (html.escape(combo["nombre"]), len(combo["cartas"]), "".join(filas), perilla)
    dest = os.path.join(A.AQUI, "..", "docs", "maqueta-indicadores.html")
    open(dest, "w", encoding="utf-8").write(out)
    print("maqueta:", os.path.abspath(dest))


if __name__ == "__main__":
    main()
