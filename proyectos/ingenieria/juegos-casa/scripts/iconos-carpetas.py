"""Los iconos de las carpetas (2026-12-26): una carpeta de color con un dibujo o una palabra, para entender el Escritorio y
Juegos de un vistazo. Solo dibuja; quien los pone es poner-iconos.ps1 (Escritorio) e indice.py (las puertas de Juegos).

  python iconos-carpetas.py <carpeta de salida> [minecraft.ico]      escribe carpeta-<clave>.ico y muestra.png
"""
import os, sys
from PIL import Image, ImageDraw, ImageFont

GLIFO = r"C:\Windows\Fonts\segmdl2.ttf"
LETRA = r"C:\Windows\Fonts\segoeuib.ttf"
# clave: (color, dibujo de Segoe MDL2 o palabra)
QUE = {
    "juegos": ("#7c3aed", "\ue7fc"), "01": ("#2563eb", "\ue977"), "02": ("#1d4ed8", "SEGA"), "03": ("#312e81", "PS2"),
    "04": ("#111827", "PS3"), "05": ("#16a34a", "\ue8ea"), "06": ("#ea580c", "Friv"), "07": ("#65a30d", "mc"),
    "08": ("#db2777", "\ue716"), "09": ("#0891b2", "\ue71c"), "10": ("#475569", "\ue719"),
    "personal": ("#0d9488", "\ue77b"), "facultad": ("#1e40af", "\ue7be"), "docencia": ("#b45309", "\ue82d"),
    "examenes": ("#dc2626", "\ue70f"), "herramientas": ("#475569", "\ue90f"), "plano": ("#0f766e", "\ue81e"),
    "cuarentena": ("#78716c", "\ue74d"),
}
N = 1024


def mezclar(c, f):
    r, g, b = (int(c[i:i + 2], 16) for i in (1, 3, 5))
    d = 255 if f > 0 else 0
    return tuple(round(v + (d - v) * abs(f)) for v in (r, g, b)) + (255,)


def dibujar(color, que, mc=None):
    im = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((60, 170, 480, 480), 60, fill=mezclar(color, -0.28))              # la solapa
    d.rounded_rectangle((60, 260, 964, 880), 70, fill=mezclar(color, -0.28))              # el fondo
    frente = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    f = ImageDraw.Draw(frente)
    for y in range(330, 890):                                                              # el frente, con degrade
        f.line((60, y, 964, y), fill=mezclar(color, 0.22 - 0.27 * (y - 330) / 560))
    masc = Image.new("L", (N, N), 0)
    ImageDraw.Draw(masc).rounded_rectangle((60, 330, 964, 890), 70, fill=255)
    im.paste(frente, (0, 0), masc)
    if que == "mc" and mc:
        p = Image.open(mc)
        p.size = max(p.info.get("sizes", {p.size}))
        p = p.convert("RGBA").resize((430, 430), Image.LANCZOS)
        im.alpha_composite(p, (297, 395))
        return im
    glifo = len(que) == 1
    tam = 430 if glifo else 400
    while True:
        fu = ImageFont.truetype(GLIFO if glifo else LETRA, tam)
        c = d.textbbox((0, 0), que, font=fu)
        if c[2] - c[0] <= 740 and c[3] - c[1] <= 430:
            break
        tam -= 10
    d.text((512 - (c[0] + c[2]) / 2, 610 - (c[1] + c[3]) / 2), que, font=fu, fill="white")
    return im


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    sal, mc = argv[0], (argv[1] if len(argv) > 1 else None)
    os.makedirs(sal, exist_ok=True)
    muestra = Image.new("RGB", (6 * 170, 3 * 170), "#2b2b33")
    for i, (k, (color, que)) in enumerate(QUE.items()):
        im = dibujar(color, que, mc)
        im.resize((256, 256), Image.LANCZOS).save(os.path.join(sal, f"carpeta-{k}.ico"),
                                                  sizes=[(s, s) for s in (16, 24, 32, 48, 64, 96, 128, 256)])
        m = im.resize((150, 150), Image.LANCZOS)
        muestra.paste(m, (10 + i % 6 * 170, 10 + i // 6 * 170), m)
    muestra.save(os.path.join(sal, "muestra.png"))
    print(len(QUE), "iconos en", sal)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
