# Indicadores por aspecto — diseño de la vista (S4b)

**2026-11-30, S4a.** Pedido de Fran (por la sesión «Vegeta world loading issue»): «deben ser didacticos los
indicadores, si no te alcanza este 5 porciento, disenia y luego implementamos, debe verse copado». Cumple L1-39, L1-42,
L1-43 y L1-44; el motor ya está (`tienda/aspectos.py`, `tienda/datos/aspectos.json`, verificar VERDE).

**La maqueta:** `docs/maqueta-indicadores.html` (y su captura `.png`), generada por `tienda/maqueta_indicadores.py
<combo>` con los números **reales** del motor. Se regenera; no se edita a mano.

## Qué se ve

Un panel por selección (la que se arma o un combo), fondo oscuro, una tarjeta por aspecto:

| Pieza | Qué muestra | De dónde sale |
|---|---|---|
| Ícono y nombre | ⚔️ Dificultad, 🗺️ Aventura, 🟩 Minecraftidad, 🐰 Granja y vida tranqui, ⚙️ Técnica y magia, ✨ Visual, 🎒 Peso | `aspectos.json` → `nombres` |
| Número grande en el color del aspecto | 0,0 a 10,0 | `puntajes()`: 10·(1−e^(−suma/k)); minecraftidad 10·e^(−resta/k) |
| Palabra al lado | nada · poco · medio · mucho · al palo (cortes 1 / 3,5 / 6,5 / 9) | del número |
| Barra con marcas en 2,5 / 5 / 7,5 | el número, animado al cambiar (0,4 s) | del número |
| Qué mide (una línea) y cómo se mueve | «Qué tan bravo es sobrevivir. Suben los jefes…; bajan las comodidades…» | texto fijo por aspecto (en `maqueta_indicadores.py`, pasa a la página) |
| «¿Por qué da 6,8?» (desplegable) | **Suben:** las tres cartas que más aportan, con su `+n` en verde y su motivo; **Bajan:** las tres que restan, en rojo | `puntajes()` → `suben`/`bajan` + el motivo de `aporte_carta()` |

Al costado, la **perilla de dificultad**: cuatro escalones (Tranqui · Vanilla+ · Bravo · Muy bravo) con una línea de qué
hace cada uno; al moverla, la barra roja cambia en el momento.

## Lo didáctico, en reglas

1. Ningún número sin su porqué a un clic: siempre las cartas que lo mueven y el motivo en palabras.
2. Cada aspecto dice qué mide y qué lo sube o lo baja, sin jerga (nada de «categoría `worldgen`» en la vista: el motivo
   de Modrinth se muestra como «estructuras y mundo», traducido en la página).
3. La palabra al lado del número para leerlo de un vistazo.

## Lo que falta decidir al implementar (de la sesión, no de Fran)

- Los motivos que vienen de Modrinth («Modrinth: technology») se traducen a castellano en la vista.
- Los escalones de la perilla: qué cartas forman cada uno (L1-43) — sale de las cartas curadas de dificultad.
- En la tienda la vista va arriba de las cartas y se recalcula al tildar (L1-40, ≤ 1 s, en el navegador con el motor
  portado a JS o por `/api/aspectos`); en Minecraft.exe, un resumen de las siete barras del mundo elegido.
