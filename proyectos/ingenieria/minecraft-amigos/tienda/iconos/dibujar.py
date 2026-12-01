"""Los tres logos de los mundos, dibujados con codigo (sin imagenes ajenas).

    python tienda/iconos/dibujar.py     # escribe vegeta, conejitos y gatito (.png y .ico) al lado
"""
from pathlib import Path

from PIL import Image, ImageDraw

LADO = 1024
AQUI = Path(__file__).resolve().parent
TINTA = (28, 22, 34)
ICO = [(n, n) for n in (16, 24, 32, 48, 64, 128, 256)]


def lienzo(fondo, borde):
    im = Image.new("RGBA", (LADO, LADO), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([8, 8, LADO - 9, LADO - 9], 220, fill=fondo, outline=borde, width=34)
    return im, d


def forma(d, puntos, color, trazo=22):
    d.polygon(puntos, fill=color)
    d.line(puntos + puntos[:2], fill=TINTA, width=trazo, joint="curve")


def ovalo(d, caja, color, trazo=22):
    d.ellipse(caja, fill=color, outline=TINTA if trazo else None, width=trazo)


def vegeta():
    im, d = lienzo((255, 176, 46), (196, 98, 10))
    pelo, piel, azul, blanco, oro = (22, 18, 28), (244, 196, 152), (36, 66, 158), (242, 244, 250), (236, 182, 40)
    # pelo en llama, hacia arriba
    forma(d, [(290, 560), (190, 330), (320, 390), (280, 140), (420, 290), (512, 55), (604, 290),
              (744, 140), (704, 390), (834, 330), (734, 560)], pelo)
    # traje y armadura
    forma(d, [(150, 1000), (190, 810), (390, 730), (634, 730), (834, 810), (874, 1000)], azul)
    forma(d, [(330, 1000), (345, 780), (440, 750), (512, 830), (584, 750), (679, 780), (694, 1000)], blanco)
    forma(d, [(150, 870), (200, 760), (390, 735), (345, 850)], blanco)
    forma(d, [(874, 870), (824, 760), (634, 735), (679, 850)], blanco)
    d.line([(370, 920), (654, 920)], fill=oro, width=44)
    # cara, con el pico del pelo en la frente
    forma(d, [(320, 400), (704, 400), (688, 610), (590, 730), (512, 765), (434, 730), (336, 610)], piel)
    forma(d, [(300, 330), (724, 330), (712, 520), (640, 405), (590, 415), (512, 505), (434, 415),
              (384, 405), (312, 520)], pelo, 14)
    for s in (1, -1):
        x = lambda dx: 512 + s * dx
        d.line([(x(-170), 500), (x(-40), 555)], fill=TINTA, width=40)
        forma(d, [(x(-145), 545), (x(-52), 580), (x(-70), 615), (x(-130), 602)], blanco, 12)
        ovalo(d, [x(-88) - 17, 571, x(-88) + 17, 607], TINTA, 0)
    d.line([(512, 605), (490, 650), (522, 655)], fill=TINTA, width=12)
    d.line([(450, 700), (520, 690), (580, 668)], fill=TINTA, width=18)
    return im


def conejo(d, cx, cy, color, interior, hacia):
    """Cabeza y cuerpo de un conejito; hacia = +1 se apoya a la derecha, -1 a la izquierda."""
    for lado, punta in ((-1, -hacia * 70), (1, -hacia * 20)):
        x = cx + lado * 80
        forma(d, [(x - 55, cy - 90), (x - 62 + punta, cy - 300), (x - 15 + punta, cy - 365),
                  (x + 40 + punta, cy - 305), (x + 55, cy - 90)], color)
        d.line([(x, cy - 130), (x + punta * 0.85, cy - 295)], fill=interior, width=36)
    ovalo(d, [cx - 175, cy + 70, cx + 175, cy + 390], color)
    ovalo(d, [cx - 180, cy - 150, cx + 180, cy + 170], color)
    for lado in (-1, 1):
        x = cx + lado * 72
        d.arc([x - 40, cy - 25, x + 40, cy + 45], 200, 340, fill=TINTA, width=22)
        ovalo(d, [cx + lado * 118 - 34, cy + 40, cx + lado * 118 + 34, cy + 88], (255, 140, 160), 0)
    forma(d, [(cx - 24, cy + 42), (cx + 24, cy + 42), (cx, cy + 70)], (226, 90, 120), 8)
    d.arc([cx - 44, cy + 50, cx, cy + 102], 20, 160, fill=TINTA, width=12)
    d.arc([cx, cy + 50, cx + 44, cy + 102], 20, 160, fill=TINTA, width=12)


def conejitos():
    im, d = lienzo((150, 214, 140), (62, 132, 70))
    blanco, naranja, rosa = (250, 248, 244), (240, 148, 62), (250, 168, 184)
    conejo(d, 342, 530, blanco, rosa, 1)
    conejo(d, 682, 565, naranja, (255, 205, 175), -1)
    # los brazos cruzados: el abrazo
    for caja, color in (([330, 760, 690, 870], blanco), ([340, 845, 700, 950], naranja)):
        d.rounded_rectangle(caja, 52, fill=color, outline=TINTA, width=22)
    # corazon entre las orejas
    rojo = (232, 60, 90)
    ovalo(d, [440, 90, 526, 176], rojo, 0)
    ovalo(d, [498, 90, 584, 176], rojo, 0)
    d.polygon([(444, 150), (580, 150), (512, 235)], fill=rojo)
    return im


def gatito():
    im, d = lienzo((96, 178, 214), (30, 96, 130))
    pelaje, raya, crema, rosa, verde = (178, 138, 96), (86, 58, 38), (246, 232, 210), (244, 150, 160), (150, 200, 60)
    for s in (1, -1):
        x = lambda dx: 512 + s * dx
        forma(d, [(x(-355), 520), (x(-345), 110), (x(-90), 300)], pelaje)
        forma(d, [(x(-300), 380), (x(-295), 205), (x(-170), 300)], rosa, 10)
    ovalo(d, [132, 220, 892, 930], pelaje)
    # rayas atigradas: la M de la frente y las de los cachetes
    d.line([(390, 385), (415, 262), (512, 360), (609, 262), (634, 385)], fill=raya, width=46, joint="curve")
    d.line([(512, 232), (512, 300)], fill=raya, width=44)
    for s in (1, -1):
        x = lambda dx: 512 + s * dx
        for y, largo in ((520, 120), (610, 140), (700, 110)):
            d.polygon([(x(-372), y - 32), (x(-372 + largo), y), (x(-368), y + 32)], fill=raya)
    ovalo(d, [330, 620, 694, 880], crema, 0)
    for s in (1, -1):
        cx = 512 + s * 165
        ovalo(d, [cx - 90, 450, cx + 90, 625], verde)
        ovalo(d, [cx - 34, 470, cx + 34, 608], TINTA, 0)
        ovalo(d, [cx - 10, 488, cx + 38, 536], (255, 255, 255), 0)
        for y0, y1 in ((690, 655), (730, 735), (770, 815)):
            d.line([(512 + s * 130, y0), (512 + s * 355, y1)], fill=(255, 252, 244), width=14)
    forma(d, [(462, 655), (562, 655), (512, 712)], rosa, 14)
    d.arc([430, 670, 514, 780], 15, 165, fill=TINTA, width=18)
    d.arc([510, 670, 594, 780], 15, 165, fill=TINTA, width=18)
    return im


if __name__ == "__main__":
    for nombre, dibujo in (("vegeta", vegeta), ("conejitos", conejitos), ("gatito", gatito)):
        grande = dibujo()
        chico = grande.resize((256, 256), Image.LANCZOS)
        chico.save(AQUI / f"{nombre}.png")
        chico.save(AQUI / f"{nombre}.ico", sizes=ICO)
    # hoja de control: cada uno a 256 y a 32
    hoja = Image.new("RGBA", (860, 340), (240, 240, 240, 255))
    for i, nombre in enumerate(("vegeta", "conejitos", "gatito")):
        im = Image.open(AQUI / f"{nombre}.png").convert("RGBA")
        hoja.alpha_composite(im, (15 + i * 285, 10))
        hoja.alpha_composite(im.resize((32, 32), Image.LANCZOS), (127 + i * 285, 285))
    import sys
    if len(sys.argv) > 1:
        hoja.save(sys.argv[1])
    print("listo")
