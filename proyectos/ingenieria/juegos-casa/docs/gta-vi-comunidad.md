# GTA VI con VODKA: qué dice la comunidad (registro para no reinvestigar)

**Leído el 2026-12-15, 15:30-16:15, en la PC.** Versión vigente ese día: **0.7.5** (15/12, 02:57). Cada dato vale para la
versión que nombra. Antes de repetir una búsqueda, mirar acá; lo nuevo se agrega con fecha. Sin nombres de personas (repo
público): de Facebook va el número del post, la placa y lo que dijo.

Dónde mirar: los reportes de GitHub (`https://github.com/skuza-oss/vodka/issues/<n>`) tienen las causas y las pruebas;
Facebook tiene opiniones y configuraciones, casi siempre con FPS **contando cuadros generados**. Los buscadores no ven los
grupos: hace falta la cuenta de Fran en el navegador del panel. Reddit no se pudo leer.

## 1. Estelas y errores de imagen: causa y arreglo

| Qué se ve | Causa | Arreglo | Quién lo probó | Reportes |
|---|---|---|---|---|
| **Estelas, dobles y manchas en reflejos** (pintura de autos, cromados, pisos, agua) al mover la cámara | `LARP_PINGPONG_EXCHANGE`, prendido de fábrica desde la 0.7.2 | `LARP_PINGPONG_EXCHANGE=0` y volver a preparar sombreadores. No cuesta FPS: un sombreador bajó de ~13-22 ms a ~0,3 ms por cuadro | RTX 5070 Ti (dos), 5070 Ti Laptop, 5060. **Nadie con una RTX 30 todavía** | #2789, #2264, #2185, #2222, #2835 |
| **Franjas, bloques y texturas cambiadas de lugar** sobre superficies iluminadas | el reparto de iluminación de la 0.7.4 (`LARP_LIGHTING_SPLIT`, `LARP_P11_SPLIT`) corre sin sincronizar | las dos en `0`. En el registro desaparece `lighting split: installed` | RTX 3080 (dos), 4060 Laptop, otra sin decir | #2676, #2798, #2704, #2751 |
| **Ropa, patentes, rejas y follaje que cambian de color o parpadean** | los «promoted bindings» de la 0.7.2 en NVIDIA | `LARP_PROMOTE_BINDINGS=0` (pierde parte de la ganancia de FPS de la 0.7.2; recompila una vez) | RTX 3060, 5070 Ti | #2396, #2749; Facebook: post 3440625219469913, comentario |
| **Estela en todo lo que se mueve** con DLAA (nativo) o Ultra Calidad | DLSS por encima de Calidad | `Calidad` o menos | RTX 5080, 4090, 5090, y **una 3090 a 1440p con la 0.7.5** | #775 |
| **Mancha oscura detrás de los autos** al manejar | vectores de movimiento de los vehículos, sin arreglar | sólo queda limpio con el escalador **del juego (TAAU)**; DLSS preset K y J, y FSR, igual | **una 3090 a 1440p, Series X, 0.7.5** | #2981 |
| **Titileo en árboles y rejas** al girar | generación de cuadros de DLSS con MFG Unlocker | apagar la generación: desaparece | **otra 3090, 0.7.5** | #2046 |
| Auto que mancha el piso, sombra doble, borde de pantalla | generación de cuadros FSR | apagarla | varias | #1604 |
| HUD y minimapa que tiemblan | generación de cuadros DLSS o FSR | apagarla; XeSS no lo hace | 5060 Ti, RX 6800 XT | #2456 |
| Sombras de sol que aparecen y se van en autos | sombras de sol por rayos en «alto» | dejarlas en el valor del juego y subir «calidad de sombra del sol» | 5070 Ti | #2690 |
| Rectángulos de noche | sombras locales por rayos arriba de «bajo» | dejarlas de fábrica | leído sólo el título | #1431 |
| Brillitos y bandas en todo modo menos Rendimiento, a 1080p | sin causa confirmada | — | RTX 3080, 4060 Laptop | #3022 |

Cambiar el escalador en vivo con F10 deja bloques unos segundos: se juzga después de reiniciar el juego (#775).
`LARP_LIGHTING_SPLIT=0` y `LARP_P11_SPLIT=0` mejoraron poco y empeoraron la fluidez en una 5060 (66 a 438 tirones, recorridos distintos; #2690).

## 2. Rendimiento

- `LARP_THIN_PRIORITY=normal`: un 9850X3D y un 4600G mejoran, un 8840HX **empeora** 1,7 veces (#2486). No se toca sin medir.
- Con 16 GB de RAM: «el problema son los 16 GB» y se arregló con 32 (Facebook, 3070, post 1418335733485365). Texturas que
  cargan tarde al ir rápido es la queja más repetida, en placas de 6 a 10 GB y discos lentos, y también con 32 GB de RAM.
- La 0.7.3 y la 0.7.5 gustaron menos que la 0.7.0 a una 3070 con 16 GB (post 3442455549286880); a una 3060 con 16 GB la 0.7.5
  le resultó mucho mejor. Opinión dividida.
- Una 3080 a 1440p con la 0.7.0 y DLSS Rendimiento: 18-26 FPS reales en la ciudad (gamegpu).
- Sitio que ordena los ports por pruebas: PortWatch (lo citan muchos posts).

## 3. Configuraciones de usuarios

| PC | Configuración | Resultado que cuenta | Dónde |
|---|---|---|---|
| **RTX 3090, 5700X, 16 GB** (casi la de Fran) | 0.4.13, Series S, 1440p, DLSS Calidad, generación DLSS 2x, tope 60 | «el mejor que me funcionó», nunca se cerró, hasta 12 GB de RAM; algo de demora por la generación | Steam Argentina, 3434939866705115 |
| RTX 3090, 5800X3D, 32 GB | — | va bien, placa casi al 100 % | comentario en 3440625219469913 |
| RTX 3070, R5 5600, 32 GB | Series S, 1080p, DLSS Calidad, nitidez 0,4, sin reconstrucción de rayos, generación 2x DLSS con desbloqueo, Reflex boost, tope 60, texturas −1, **desenfoque, profundidad de campo, viñetas, bordes oscuros y calor apagados**, distancia 80 %, peatones y tráfico 50 % | el post de ajustes más votado (380); en los comentarios, varios ven **pixelado el borde del personaje** | 3440625219469913 |
| RTX 5070, R7 9700X | 1440p, DLSS K Equilibrado, tope 30 y generación hasta 120 | «detalles, nada importante» | Steam Argentina, 12/12 |
| RTX 5070 | 1440p DLSS Calidad | más de 35 FPS reales | GAMERS DLG, 15/12 |
| RTX 3080, i5 11400F, 32 GB | ultrapanorámico | 8 horas sin cierres, algún error de texturas | Altos, Medios y Pocos, 12/12 |
| RTX 4070 Ti, i9 11900KF, 64 GB | 1440p ultrapanorámico, casi todo en ultra, distancias de textura en automático | conforme | Altos, Medios y Pocos, 10/12 |
| RTX 3070, i7 11700, 32 GB | — | 30 FPS reales; le recomiendan sacar la reconstrucción de rayos y bajar a Rendimiento | 1421718743147064 |

Otras opiniones: «con DLSS se ve difuso un poco, lo desactivé y mejoró la calidad» (3440625219469913); con generación 4x, otro
con una 5060 Ti lo siente raro y se queda en 2x (1421718743147064). Los «120-170 FPS» de los posts son con generación 3x o 4x.

Grupos leídos: Steam Argentina (193399494192518) y Juegos para PC de Altos, Medios y Pocos Requisitos (146961313956153).

## 4. Todas las opciones de la 0.7.5, y qué se hace con cada una en la PC de Fran

| Opción | Valor | Por qué |
|---|---|---|
| Perfil de consola | Series X | más detalle; la 3090 usa 10 de 24 GB |
| Resolución | 2560x1440 | la del monitor (Dell S2716DG) |
| Escalador y modo | **DLSS Calidad** (antes nativo) | el límite limpio de #775 |
| Generación de cuadros y MFG Unlocker | **apagados** (antes DLSS 2x) | tres clases de artefactos; a 40 FPS reales cada cuadro inventado se nota |
| Nitidez | **0,2** (antes 1) | al máximo agrega halos y titileo en follaje |
| Reconstrucción de rayos, DLSS 5, Frame Warp, INT8 | apagados | gastan placa o son experimentales |
| Reflex | sí | menos demora, sin costo de imagen |
| Tope de FPS | 60 | el monitor tiene G-Sync: los FPS reales quedan entre 35 y 60 sin cortes |
| Trazado de rayos | por placa, niveles de fábrica | subirlos trae sombras que parpadean (#2690, #1431) |
| Calidad de sombra del sol | **alta** | la forma sana de mejorar sombras (#2690) |
| Texturas | completas | sobra memoria de video |
| `texture_quality`, `desired_fps` | **de fábrica** | el propio archivo dice que el juego no las lee |
| Desenfoque de movimiento | no | pedido de Fran: sin estelas |
| Profundidad de campo, viñetas, bordes, calor | de fábrica | son parte de la imagen del juego, no errores; se sacan a gusto con F10 |
| Distancias, peatones, tráfico | de fábrica | bajarlas quita mundo; subirlas cuesta RAM, que es lo escaso |
| HDR, ultrapanorámico, primera persona, correcciones de clima y lluvia | no | no aplican o son experimentales |
| Compilación diferida | no | más fluido la primera vez que se visita un lugar |

Fuentes principales: <https://github.com/skuza-oss/vodka/issues/775>, <https://github.com/skuza-oss/vodka/issues/2981>,
<https://github.com/skuza-oss/vodka/issues/2264>, <https://github.com/skuza-oss/vodka/pull/2835>,
<https://github.com/skuza-oss/vodka/issues/2676>, <https://github.com/skuza-oss/vodka/pull/2751>,
<https://github.com/skuza-oss/vodka/issues/2046>, <https://github.com/skuza-oss/vodka/issues/2396>,
<https://cnfgta6.wiki/settings>,
<https://en.gamegpu.com/news/igry/do-52-fps-s-generatsiej-kadrov-v-grand-theft-auto-vi-na-geforce-rtx-3080-cherez-vodka-v0-7-0>,
<https://www.facebook.com/groups/193399494192518/permalink/3440625219469913/>,
<https://www.facebook.com/groups/193399494192518/permalink/3434939866705115/>.

## 5. La notebook (RTX 4060 de 8 GB, 24 GB de RAM), 2026-12-15

Leído en los reportes de VODKA; búsqueda «4060 laptop»: 62 resultados, cinco leídos enteros.

| Equipo | Ajustes | Qué le pasa | Reporte |
|---|---|---|---|
| 4060 Laptop, Ryzen 7 7840HS, **24 GB** (el más parecido) | 0.7.5, Series S, 1080p, DLSS Calidad, generación 2x, tope 30 | **20 FPS reales** de mediana en la ciudad; tirones de más de 100 ms, más seguidos que con la 0.7.3 | #2699 |
| 4060 Laptop, Ryzen 5 7535HS, 39 GB | 0.7.5, Series S, 1080p, DLSS Ultra Calidad, 3x | 14-15 FPS reales, lo frena el procesador (92 °C). **Caras negras al pasar la pantalla directo a la NVIDIA** (modo MUX); en modo híbrido, bien | #2827 |
| 4060, Ryzen 7 8845HS, **16 GB** | 0.7.5, Series S, 1080p | 4-10 FPS: no le alcanza la memoria | #2904 |
| 4060 Laptop, Ryzen 9 7945HX, 16 GB | 0.7.5, 1080p, DLSS Equilibrado, sin generación | se corta por falla de la placa a los 45-116 min | #2953 |
| 4060 Laptop, 8945HS, 32 GB | 0.7.4, 1200p, DLSS Calidad | rayitas de colores en la sombra: es el reparto de iluminación, que ya va apagado | #2704 |

Lo que publica VODKA con una 3070 de 8 GB: 33 FPS en la ciudad, Series S, 1080p, DLSS Calidad (versión 0.3.0, README).

**Valores de la note** (`ajustar-vodka.py aplicar note`): Series S, 1080p, DLSS Calidad, tope 30, **generación 2x de fábrica**
(la serie 40 la trae, sin MFG Unlocker), sombra del sol de fábrica, y los mismos tres interruptores. La generación va
prendida acá y no en la PC porque 20 FPS reales se notan; si deja estelas, se apaga con F10. Todo `probable`: nadie lo vio
en esta notebook.

## Conclusion

Las estelas tienen tres fuentes separadas y cada una su arreglo: los reflejos (`LARP_PINGPONG_EXCHANGE=0`), el DLSS en nativo
(bajar a Calidad) y los cuadros generados (apagarlos). Las franjas y bloques se sacan con los dos `SPLIT` en 0. Se aplica todo
junto porque cada arreglo está probado por separado por otros; si queda una mancha **sólo detrás de los autos**, es #2981 y el plan
B es el escalador del juego. Si la ropa cambia de color, `LARP_PROMOTE_BINDINGS=0`. En esta PC todo es `probable` hasta que Fran
juegue y lo vea. Cuando salga la 0.7.6 hay que mirar si trae #2835 y #2751 o #2784 de fábrica: ahí los interruptores sobran.
