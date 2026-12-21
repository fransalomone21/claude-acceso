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

## 6. La 0.7.7 y el equilibrio para la PC (2026-12-17)

**Versión:** la PC quedó en la **0.7.7** (la actualizó el lanzador el 17/12 a la 01:56, después de la última partida; compilación
`6a4f304a73eb-20261217013752`, la misma de las notas oficiales). Las dos últimas partidas fueron con la 0.7.5.

**Lo medido en esas dos partidas** (15/12 22:40-00:05 y 16/12 23:50-00:31, registro de VODKA cruzado con el de rendimiento):

| Tramo | FPS (mediana) | Placa | Procesador / núcleo más cargado | RAM libre |
|---|---|---|---|---|
| 15/12, DLSS Calidad | 30,4 | 78 % | 94 % / 100 % | 2,2 GB |
| 15/12, DLSS Equilibrado | 27,7 | 72 % | 94 % / 100 % | 2,2 GB |
| 16/12, DLSS Equilibrado | 27,8 | 71 % | 93 % / 100 % | 2,0 GB |

- **En la ciudad manda el procesador, no la placa** (`probable`: sale de los registros, falta el después). A igual cantidad de
  dibujos (6-8 mil), Calidad dio 28,9 FPS y Equilibrado 27,2 y 28,8: bajar el DLSS no sumó.
- **Cada mil dibujos cuestan 2,4 ms** (tiempo por cuadro = 18,5 + 2,41 por mil; 1305 muestras, R2 0,56). Un 5600X da casi lo
  mismo: 15,4 + 2,09 (#2942). Con la mediana de 7150 dibujos, 30 FPS piden 6100.
- **313 tirones de más de 100 ms**; en 232 lo que más pesa es la espera de los hilos que traducen los dibujos: otra vez el procesador.
- **La memoria comprometida llega al borde:** quedaron 359 MB libres en el peor momento (RAM de 16 GB y archivo de paginación
  automático de 12 GB). Es el mismo cuadro de #3832, donde recomiendan paginación fija de 24 a 32 GB. Fijado en 32 GB el 17/12
  a las 11:19 (`scripts/fijar-paginacion.ps1`); rige al reiniciar.

**Qué trae la 0.7.7 que importe acá** (notas oficiales y reportes):

| Qué | Efecto | Grado |
|---|---|---|
| Menos trabajo del procesador por cuadro | +6 % en la ciudad y +13 % manejando rápido, contra la 0.7.6 en una 3070 con 6 núcleos (VODKA). Un 5500 con 16 GB pasó de 19-20 a 25-29 FPS (#1896) | medido por otros |
| Las congelaciones al manejar rápido | en ese mismo 5500 **siguen**: 7 de más de medio segundo en 57 min (#1896) | medido por otros |
| `LARP_LIGHTING_SPLIT` y `LARP_P11_SPLIT` | vienen apagados: se sacaron de nuestra lista | notas oficiales y #3041 |
| `LARP_PINGPONG_EXCHANGE` | **sigue prendido de fábrica** (#2835 sin integrar): nuestro `0` se queda | #3041, 17/12 |
| Dibujo raro en asfalto, rejas y puentes | nuevo de la 0.7.7; se va con `LARP_SECONDARY_MIP_BIAS=0` (#3849) | probado por uno, 5080 |
| «Shader replacements: Fix needed» en PC Setup | **falsa alarma** de la 0.7.7 (#3834): no se toca nada | explicado con el código |
| Sombreadores | se traducen de nuevo una sola vez | notas oficiales |
| Mapa a 3 FPS | lo causa un mod (VI Script Extender), que acá no está (#3821) | otro usuario |

**El criterio:** la placa tiene aire, así que la imagen se queda alta; lo que se afloja es lo que cuesta dibujos.

| Opción | Antes | Ahora | Por qué |
|---|---|---|---|
| DLSS | Equilibrado | **Calidad** (1712x960) | no costó FPS en la ciudad |
| Distancia de dibujo (`draw_scale`) | 100 % | **80 %** | menos dibujos; es el valor del perfil Rendimiento de VODKA |
| Gente (`crowd_density`) | 100 % | **75 %** | menos dibujos y menos cálculo, con la calle todavía viva |
| Tráfico (`traffic_density`) | 100 % | **65 %** | cuenta también los autos estacionados |
| Tope de FPS | 60 | **40** | un tope que deja aire al procesador ayuda a que las texturas lleguen (#1896) |
| Sombra del sol alta, texturas completas, Series X, Reflex | igual | igual | las paga la placa o la memoria de video, que sobran (9-11 de 24 GB) |
| Cuadros generados, MFG, reconstrucción de rayos, DLSS 5 | apagados | apagados | suman estelas, y hay reportes de más carga del procesador (#3464) |

**Predicción, escrita antes de jugar:** en la ciudad, de ~28 a **32-37 FPS**; dibujos por cuadro 20-30 % abajo; placa al 80-90 %. Si
los dibujos no bajan, los ajustes no llegaron. Nadie publicó cuántos dibujos saca cada opción: es estimación de esta sesión.

**Si algo no gusta, con F10 y sin reiniciar:** se congela manejando rápido, tope en 30; la calle se ve vacía, tráfico y gente a 85 %;
aparecen cosas de golpe, distancia a 90 %.

**Lo que queda sin usar, en orden:** `LARP_THIN_STREAM_YIELD=1` (a dos les sacó las
congelaciones, a uno le costó 6 FPS: 35,7 a 29,3, #1896); `LARP_TITLE_PRIORITY_MAX=0` con `LARP_THIN_PRIORITY=above_normal` y
`LARP_THIN_THREADS=4` (un 5600X, 37,2 a 39,1 FPS y menos de la mitad de cuadros lentos, en la 0.7.5, #2942).

**Sin poder leer:** PortWatch (el navegador del panel le bloquea los programas) y los grupos de Facebook (no se abrieron).

## 7. Runners, driver y configuración de la PC (2026-12-21)

**El después del 17/12, medido** (partida de 19:38 a 23:06, VODKA 0.7.7 con el equilibrio de §6): mediana de **28 a 33,7 FPS** en escenas
de más de 3000 dibujos, 10 % peor en 28,8, tirones de más de 100 ms de 156 a **13**. La predicción de §6 (32-37) se cumplió.
La memoria virtual de 32 GB rige desde el reinicio del 21/12 (medido).

**Qué hay hoy:** LarpCity (`larpcity/larp`) está bloqueado en GitHub. VODKA: 0.8.1 estable (19/12) y 0.9.0-rc.4 de prueba (21/12).
Creció **LARP More Better** (LMB, `larp-more-better/larp-more-better`, 0.8.1 del 21/12). BuildWatch cerró y recomienda esos dos.

| Fuente | Equipo | Resultado |
|---|---|---|
| gamegpu, 18/12 | 7800X3D, RTX 5070, 32 GB, 1440p DLSS Calidad | LMB 0.6.3: 43,4 FPS y 1 % peor en 31,7; VODKA 0.7.7: 40,4 y 22,8; Victory Bogdy 34,7 y 20,2. LMB se ve más oscuro y con bruma |
| #4343 | RTX 3080, 5700X, **16 GB** | la 0.8.1 cayó a 5 FPS; el registro muestra 278-650 MB de RAM libre: era la memoria |
| #4428 | 4060 Ti, i5-14600KF | 0.8.1 contra 0.7.7: 23,3 contra 27,5 FPS y el doble de tirones |
| #5140 | 4070 portátil, driver 591.86 | 0.8.1 y 0.9.0-rc.4 iguales, salvo manejando rápido: peor la 0.9 |
| #4993 | 3070 con 16 GB; 3080 con 32 | congelaciones de 1 a 5 s en la 0.9 de prueba; **se van con `LARP_DSTORAGE_STORE_ZLIB=0`** (dos personas) |
| #4335 | RTX 3060, 5600X | con el MFG Unlocker prendido y sin cuadros generados, 4-5 ms más por cuadro: se deja apagado |

**El perfil para 16 GB** (#4233, 7800X3D con 16 GB): por debajo de 2 GB libres, VODKA crea y destruye memoria de la placa en el hilo que
dibuja. Con `LARP_PRELOAD_NO_DEPTH=drawn`, `LARP_INFLATE_CACHE_MB=64` y `LARP_ARENA_KEEP=128` los tirones de más de 100 ms pasaron de 15
a 0 (cambió también hilos y otras dos opciones a la vez). Las tres versiones de VODKA de esta PC leen esas variables; LMB no.

**Ya no hacen falta desde la 0.8.0:** `LARP_PINGPONG_EXCHANGE=0` (viene de fábrica) y, desde la 0.9, `LARP_SECONDARY_MIP_BIAS=0` (#3853).

**Driver de NVIDIA: se queda el 591.86.** El 621.47 (1/12) pierde hasta 18 % en el 1 % peor cuando frena el procesador (wccftech, un
usuario, 16 juegos), y lee mal una posición de memoria en las RTX 30, con parpadeos (foro de NVIDIA, con prueba reproducible). El 617.42
es el que recomienda la prensa, pero con una 3090 FE deja el monitor sin señal (foro de NVIDIA, un usuario, que con el 591.86 anda).
LMB pide 621.01 o más nuevo por parpadeos en autos y ropa: si aparecen, es la primera sospecha.

**Medido en esta PC, ya bien:** Resizable BAR (32 GB), programación de GPU por hardware, plan de alto rendimiento, aislamiento del núcleo
apagado, BIOS 5602, chipset 8.05.04 (el 8.09.28 no trae cambios que toquen el rendimiento de un 5700G). Nadie midió que forzar Resizable BAR con
Profile Inspector ayude en este juego: no se tocó.

**Lo que más pesa y es gratis:** la sesión de Fran abierta de fondo ocupa **10,4 de 15,3 GB** (la de `Juegos` sin juego, 2,3). Para jugar,
se **cierra** la sesión, no se cambia de usuario.

**Riesgo conocido, no visto acá:** #4776, el juego puede desconectar el disco NVMe (varias marcas, dos Samsung). En esta PC (Samsung PM981) hay
0 avisos de `stornvme` en 14 días. Si el juego muere con `0x800701B1`, no se insiste: se busca ese reporte.

**Cómo se comparó:** `scripts/comparar-runners.ps1` corre VIrage (recorrido automático, no toca partidas) como `Juegos`, en su sesión de
fondo; `scripts/resumir-comparacion.py` lo resume. Los cuatro con la misma base: Series X, 1440p, DLSS Calidad, sin cuadros generados,
gente, tráfico y distancia al 100 %, tope 60.

**Lo medido con VIrage el 21/12** (recorrido `virage-ciudad-y-ruta`: centro de Vice City y ruta a 180 km/h; base neutra, sin recortes):

| Runner | Centro: FPS, 1 % peor, >100 ms | Ruta: FPS, 1 % peor, >100 ms | ¿Llega al final de la ruta? |
|---|---|---|---|
| VODKA 0.7.7 (con sus dos interruptores) | 23,5 · 2,1 · 70 | 31,0 · 10,0 · 17 (264 cuadros >50 ms) | no: `camera_not_on_route` |
| VODKA 0.8.1 | 23,0 · 2,0 · 72 | 32,5 · 8,6 · 8 (79 cuadros >50 ms) | no |
| VODKA 0.9.0-rc.4 con `ZLIB=0` | sin dato: compiló más de 15 min al abrir y se cortó | — | — |
| LMB 0.8.1 | sin dato: hay que precompilar aparte (con el juego abierto y 16 GB se frena solo) | — | — |

Una corrida por runner: `probable`. Fran cortó las pruebas largas (no quiere tandas de horas). Las variantes con el perfil de 16 GB quedaron
sin medir.

**Lo que quedó puesto (21/12, en frío):** VODKA **0.8.1** en `C:\Games\GTA VI - VODKA` (la 0.7.7 en `GTA VI - VODKA 0.7.7 (anterior)`), con
la partida y los ajustes de §6 (47 archivos, MD5 iguales), el perfil de 16 GB y `SECONDARY_MIP_BIAS=0` en `scripts/vodka-variables.txt`,
sin MFG Unlocker (#4335) ni cuadros generados. Sombreadores Full hechos como `Juegos`. LMB 0.8.1 armado en `C:\Games\GTA VI - LMB` con
la misma partida, el perfil de NVIDIA de 2 GB que exige y las tuberías esenciales precompiladas (`vodka-preparar.ps1`, pedido
`precompilar-lmb essential|full`); se abre con su `larp-launcher.exe` desde `Juegos`.

**Gráficos con la placa que sobra:** lo que usa sólo la placa y no el procesador es la resolución interna del DLSS, y por encima de Calidad
vuelven las estelas (#775, también en una 3090 a 1440p). Las sombras, la gente, el tráfico y la distancia cuestan procesador. Se dejó el
equilibrio medido el 17/12 (33,7 FPS). Para probar en vivo con F10: DLSS Ultra Calidad (más nitidez, posibles estelas), gente y tráfico
al 85 %.

**Acelerar el procesador (revisado el 21/12, a pedido de Fran):** hay dos palancas distintas, y la del 15/12 era la menor.

| Palanca | Qué cambia | Ganancia esperable en el GTA | Fuente | Riesgo |
|---|---|---|---|---|
| Núcleos: PBO + Curve Optimizer | jugando va a 4,25-4,45 GHz frenado por la corriente (EDC 95 A, medido el 15/12); el techo de fábrica es 4,65 | +3-5 % de reloj; en Geekbench de un hilo PBO dio +0,9 % y en varios +11 % (SkatterBencher). En el juego, `hipótesis` +2-4 % | SkatterBencher, HotHardware (con disipador de caja: mitad de los 80 °C) | calor con el disipador de fábrica; cuelgues si el CO es muy agresivo |
| **RAM y su controlador** | hoy 3000 con latencias 15-17-17-35 y el bus interno a 1500; a 3600 el bus va a 1800 (1:1) | en juegos frenados por el procesador, un Zen 3: 3600 CL16 **+6 %** y 3800 ajustada **+12 %** contra 3200 CL14 (TechSpot); el 5700G tiene la mitad de caché que un 5800X y depende más de la memoria. En el GTA, `hipótesis` **+5-10 %**, sobre todo en el 1 % peor | TechSpot (Ryzen 5000 Memory Performance Guide); Tom's Hardware da sólo +1,3 % de 3200 a 3600 en su promedio, que mezcla escenas que frena la placa | la RAM es **SK Hynix** (CPU-Z del 15/12) y el chip exacto no se sabe; si no llega, se vuelve con «Load Optimized Defaults» o borrando el CMOS |

**Conclusión:** subir sólo los núcleos no vale la pena (+2-4 % estimado, con más calor). La memoria sí puede valer: si el kit llega a 3600 con
CL16-18 estable, se espera pasar de ~34 a ~36-37 FPS y menos caídas. Los dos juntos, +8-13 % (estimado), sin superar el tope de 40. Se
hace en una sesión aparte, en la BIOS, con prueba de estabilidad (TestMem5 o similar, ~1 h) y la partida del 17/12 como antes. Primero se
identifica el chip de la RAM (Thaiphoon Burner, o la etiqueta «ver» del módulo), porque decide hasta dónde llega.
Fuentes: <https://www.techspot.com/article/2140-ryzen-5000-memory-performance/>, <https://www.tomshardware.com/features/ryzen-5000-ram-guide>,
<https://skatterbencher.com/2021/04/27/skatterbencher-24-amd-ryzen-7-5700g-overclocked-to-4850-mhz/>,
<https://hothardware.com/reviews/amd-ryzen-5-5600g-and-ryzen-7-5700g-review?page=4>,
<https://www.tomshardware.com/reviews/amd-ryzen-7-5700g-review/2>.

**Más RAM:** un módulo de 8 GB deja 24 GB con 16 en doble canal y 8 en canal simple (todo a 3000, la del kit). Según #4233 y #4343, lo que
cambia con más RAM son los tirones, no el promedio. Mezclar kits en una B450 puede dar inestabilidad (foros): si se suma, se prueba con
TestMem5 antes de jugar.

Fuentes: <https://en.gamegpu.com/news/igry/entuziast-sravnil-chetyre-versii-porta-gta-vi-na-svyazke-ryzen-7-7800x3d-i-geforce-rtx-5070>,
<https://github.com/larp-more-better/larp-more-better/releases>, <https://github.com/skuza-oss/vodka/issues/4233>,
<https://github.com/skuza-oss/vodka/issues/4993>, <https://github.com/skuza-oss/vodka/issues/4343>,
<https://github.com/skuza-oss/vodka/issues/4428>, <https://github.com/skuza-oss/vodka/issues/4776>,
<https://github.com/skuza-oss/vodka/issues/5140>, <https://github.com/VIrage-bench/VIrage>,
<https://wccftech.com/nvidia-game-ready-driver-621-47-causes-18-percent-performance-drop-cpu-limited-scenes/>,
<https://forums.developer.nvidia.com/t/621-47-driver-bug-d3d12-texture-samples-return-zero-when-the-samplers-gpu-handle-ends-with-1ffe0-standalone-repro/392561>,
<https://www.nvidia.com/en-us/geforce/forums/game-ready-drivers/13/591391/geforce-grd-61742-feedback-thread-released-10626/>,
<https://gtasignal.net/updates/gta-6-vodka-0-8-1>.

## 8. Overclock de la RAM y del procesador (2026-12-21, en curso)

**Lo medido de fábrica** (ZenTimings v143.791, oficial de GitHub, SHA-256 igual al publicado, firmado y Defender limpio; lo abrió Fran como
admin, con PawnIO 2.2.0 instalado por su pedido; AGESA ComboAM4v2PI 1.2.0.E, SMU 64.74.0):

| Qué | Valor |
|---|---|
| Módulos | 2 × Corsair CMR16GX4M2C3000C15, 8 GB, **un rango, x8, chips SK Hynix de 8 Gb**, placa A rev. 0, en A2 y B2 |
| Velocidad | DDR4-3000 (MCLK 1500) y UCLK 1500, pero **FCLK 1700**: el bus interno no va 1:1 con la memoria (`confirmado`, ZenTimings) |
| Primarios | 16-17-17-35, tRC 70, 1T, GDM prendido (el XMP dice CL15; con GDM la placa lo sube a 16) |
| Secundarios | tRRDS 6, tRRDL 8, tFAW 32, tWTRS 4, tWTRL 12, tWR 24, tRTP 12, tCWL 14, tRFC 525 (350 ns), tRDRDSCL 5, tWRWRSCL 5 |
| Voltajes | VSOC 1,000 V, CLDO VDDP 0,751 V; VDIMM, VDDG CCD y VDDG IOD los da como n/d (esta placa no los informa) |
| Terminación | ProcODT 60 Ω, RttNom apagado, RttWr apagado, RttPark RZQ/5 (48); drive strengths 24 Ω |

**Qué chip es:** el SPD (volcado de 512 bytes, `C:\Users\Fran\Downloads\SPD_Corsair_CMR16GX4M2C3000C15_0x52.spd`) no lo dice: Corsair deja en
cero el *stepping*, la fecha y el número de serie. Lo dice la **etiqueta del módulo**, «ver 5.3Z»: 5 = Hynix, 3 = 8 Gb, y la última cifra es la
revisión, contando A = 0 y M = 9. Del foro de Corsair (2019, leído): 5.39 = MFR (confirmado), 5.30 = AFR (presumido), 5.32 = CJR (presumido);
por el mismo patrón 5.33 = DJR (`hipótesis`). Las listas de compatibilidad de placas dan este kit como **ver5.30, Hynix** (y otra tanda ver4.31,
Samsung): sólo por el buscador, sin abrir la lista. O sea, lo más probable es AFR, y la etiqueta lo decide.

**La etiqueta, leída** (fotos de Fran, 21/12 18:36, ampliadas): `CMR16GX4M2C3000C15 · DDR4 16GB(2X8GB) 3000MHz 15-17-17-35 1.35V ver5.30`,
y los cuatro primeros dígitos de la serie (la serie no se copia: el repo es público) son la fecha (aass): **semana 28 de 2017**, la
época del AFR (el CJR llegó después). Dos señales independientes coinciden: **Hynix 8 Gb AFR (H8A)**, `probable` (no se vio la marca del chip, que está bajo el
disipador). Se fotografió un solo módulo; el otro es del mismo kit. Después de volver a ponerlo, Windows ve los dos en A2 y B2 a 3000
(medido 18:37). Thaiphoon Burner no se usó: su sitio oficial (softnology.biz) es hoy un dominio en venta.

**Hasta dónde llega cada chip** (guía DDR4 de integralfx, leída entera la parte de chips, voltajes y tiempos):

| Chip | Techo típico | Voltaje de todos los días | tRFC típico | Lugar en la tabla de la guía |
|---|---|---|---|---|
| AFR (H8A) | ~3600 | hasta 1,45 V | 260-280 ns | D, bajo |
| CJR (H8C) | ~3800-4133 | hasta 1,45 V (más arriba se reportó desgaste) | 260-280 ns | B |
| DJR (H8D) | 4000+ | hasta 1,55 V | 240-260 ns | A |
| MFR (H8M) | 3200 o menos | — | — | F, malo |

En los tres Hynix el tRCD y el tRP **no bajan con voltaje** (sólo el CL): al subir la frecuencia hay que aflojarlos. El controlador de Cezanne
(5700G) es fuerte: FCLK 2000 a 1:1 es lo esperable (DDR4-4000), así que el techo lo pone el chip de la RAM, no el procesador.

**Voltajes del controlador** (misma guía, Ryzen 5000): SoC 1,00-1,125 V típico, inestable por encima de ~1,15-1,25 V; VDDG por lo menos
40 mV abajo del SoC; punto de partida 1,10 V SoC, 0,95 V VDDP, 0,95 V VDDG CCD y 1,05 V VDDG IOD. VDDP nunca más de 1,05 V. Prueba de
estabilidad de cada paso: TestMem5 con el perfil de anta777 o 1usmus (1,5-2 h con 16 GB), y para el FCLK, Prime95 Large FFT junto con OCCT VRAM.

**Los menús de esta placa** (manual oficial E18263, 2021, leído en las páginas 19-28 y 40-45): todo lo de memoria está en **Ai Tweaker**
(Ai Overclock Tuner, Memory Frequency, FCLK Frequency, DRAM Timing Control, CPU SOC Voltage, DRAM Voltage, VDDG CCD/IOD Voltage Control,
CLDO VDDP voltage) y repetido en **Advanced → AMD Overclocking**. PBO está en Ai Tweaker → Precision Boost Overdrive y en AMD Overclocking.
**Curve Optimizer no figura en el manual de 2021**; si la BIOS 5602 (AGESA 1.2.0.E) lo trae, va a estar dentro de Precision Boost Overdrive
(`hipótesis`, sin ver). Respaldo: **Tool → ASUS User Profile → Save to Profile** (8 lugares); vuelta: Load from Profile, o **Exit → Load
Optimized Defaults**, o el jumper Clear CMOS.

Fuentes: <https://github.com/irusanov/ZenTimings/releases/tag/v143.791>,
<https://cdn.jsdelivr.net/gh/integralfx/MemTestHelper@oc-guide/DDR4%20OC%20Guide.md>,
<https://forum.corsair.com/forums/topic/152314-die-versions-etc/>,
<https://www.corsair.com/explorer/diy-builder/memory/how-to-decode-your-corsair-memory/>,
<https://dlcdnets.asus.com/pub/ASUS/mb/SocketAM4/ROG_STRIX_B450-E_GAMING/summit.pdf> (lista de compatibilidad con la ver5.30),
<https://dlcdnets.asus.com/pub/ASUS/mb/SocketAM4/ROG_STRIX_B450-F_GAMING_II/E18263_ROG_STRIX_B450-F_GAMING_II_BIOS_Manual_EM_WEB.pdf>.

### 8.1 Lo que se aplica (decisión de Fran, 21/12 18:50)

Fran: «no me interesa hacer pruebas ni comparar. me interesa los resultados, total mejora que hagamos mejora que dejaremos permanente y
solo ajustaremos si hay problemas». O sea: **sin banco ni TestMem5**; se deja puesto y se corrige si aparece un problema. Por eso se
elige lo que tiene **margen**, no el techo:

| Qué | Antes | Queda | Por qué |
|---|---|---|---|
| Memoria | DDR4-3000, CL16-17-17-35 | **DDR4-3400, CL18-20-20-40** | el CL18 a 3400 da 10,6 ns, igual que hoy; el tRCD 20 da 11,8 ns, más que los 11,3 del XMP (en el AFR el tRCD no mejora con voltaje) |
| Bus interno (FCLK) | 1700, desparejo con la memoria (1500) | **1700, parejo 1:1** | 1700 ya anda en este procesador (medido hoy); parejo saca la demora de cruzar dos relojes |
| Voltaje de la RAM | 1,35 V | **1,40 V** | AFR: hasta 1,45 V todos los días |
| Voltaje del SoC | 1,00 V (auto) | **1,10 V** | el controlador pasa de 1500 a 1700; por encima de ~1,15 V empeora |
| Curve Optimizer | — | **−10 en todos los núcleos, con los topes de fábrica** (si la BIOS 5602 lo muestra) | menos voltaje, algo más de reloj y menos calor; con el disipador de fábrica no se suben los topes (§7, larpcity) |
| PBO con topes de placa | — | **no** | calor: 0,7 °C por vatio medido con el disipador de fábrica |

**Lo que no se hizo, y por qué:** 3600 (bus a 1800) daría ~2-3 % más, pero en el AFR 3600 es el techo típico: sin una prueba, un error de
memoria ahí se confunde con los cierres propios de VODKA. Queda como opción con 25 min de TestMem5 (ya bajado, oficial, Defender limpio:
`C:\Games\_herramientas\oc\TestMem5`, perfil `Extreme @ anta777`). Tampoco los tiempos secundarios: se dejan en Auto.

**Riesgo que queda:** memoria inestable puede dañar archivos sin avisar. Respaldo de las partidas del GTA: `C:\Games\_respaldos\gta6-2026-12-21`.

**Si aparece un problema** (para la sesión que lo atienda):

- **Se reinicia sola o pantalla azul en el escritorio o en reposo:** primero el Curve Optimizer a 0. Mirar antes en el Visor de eventos
  (Sistema) los `WHEA-Logger` 18/19 de núcleo, que apuntan a él.
- **El GTA o Windows se cierran jugando, archivos dañados:** la memoria. Volver al perfil 1 (abajo), o aflojar a CL18-21-21 con 1,42 V.
- **No da imagen al arrancar:** la placa reintenta sola y vuelve a la BIOS con «Overclocking failed»: F1, y cargar el perfil 1. Si queda
  en negro más de 5 minutos con la luz DRAM prendida (Q-LED, arriba a la derecha, al lado de la memoria): apagar, desenchufar, puentear
  los dos pines **CLRTC** 5-10 s (borde de abajo de la placa, entre el conector USB 2.0 del frente y los de luces; n.º 12 del plano, manual
  E17112 p. 1-2 y 1-17), enchufar, prender con Supr y cargar el perfil 1. Los perfiles viven en la memoria de la BIOS y no se borran con CLRTC.

**La vuelta atrás:** el perfil 1 de la BIOS (Tool → ASUS User Profile), guardado antes de tocar nada, con todo lo de hoy: D.O.C.P. 3000,
Resizable BAR y Above 4G. «Load Optimized Defaults» también sirve, pero borra esas tres cosas.

### 8.2 El primer intento (21/12, 19:05): 3400 no arrancó

- **Medido después** (Windows y ZenTimings, 19:09): la memoria en **DDR4-2133 CL15-15-15-36, GDM apagado, 1,2 V**, la de seguridad de la
  placa (los tiempos JEDEC del SPD); **VSOC 1,094 V** (el 1,10 sí quedó), Resizable BAR prendido (BAR1 32768 MiB). Fran vio que «arrancó
  bien»: la placa no logró entrenar la memoria a 3400 CL18-20-20-40 con 1,40 V y arrancó sola en lo seguro, sin cartel a la vista.
  Lección: después de tocar la RAM, «arrancó» no dice que quedó; se mide la velocidad.
- **Correcciones a lo de arriba:** (1) el **Curve Optimizer ya estaba en −20** en todos los núcleos (Fran, 19:10): lo medido el 15/12 como
  «de fábrica» en `gta-vi-larpcity.md` tenía ese −20 puesto. En el registro de Windows hay **0 errores WHEA desde febrero** y Fran nunca vio
  colgarse VODKA: el −20 tiene historia limpia. (2) Las frecuencias que muestra ZenTimings en este procesador **se mueven en reposo** (es un
  APU: baja el bus interno y la memoria cuando no hay carga; en la de las 19:09 dio MCLK 974 y FCLK 835 con la memoria en 2133). El «FCLK 1700
  con la memoria a 1500» del primer relevamiento puede ser eso; igual se fija el bus a mano, igual a la memoria.
- **Segundo intento:** DDR4-3200 **CL16-19-19-38** con 1,40 V, FCLK 1600, SoC 1,10 V, y **SoC/Uncore OC Mode** prendido (deja el bus y la
  memoria fijos al máximo: menos saltos de reloj y lecturas que valen). Es la receta de 1usmus para este chip (TechPowerUp: AFR 3200 CL16 con
  1,35-1,37 V), con 0,03-0,05 V de margen y el tRCD más flojo que el del XMP (11,9 contra 11,3 ns).

### 8.3 3200 CL16: arrancó a la primera (21/12, 19:22)

**Medido** (Windows y ZenTimings 19:25, con SoC/Uncore OC Mode prendido las lecturas quedan fijas): DDR4-3199, **MCLK = FCLK = UCLK =
1599,8** (1:1), 16-19-19-38, tRC 75, GDM prendido, 1T, VSOC 1,094 V, 0 errores WHEA. Los secundarios quedaron en Auto: tRRDS 6, tRRDL 9,
tFAW 34, tWTRS 4, tWTRL 12, tWR 24, tRTP 12, tCWL 16, tRFC 560 (350 ns), tRDRDSCL 5, tWRWRSCL 5; ProcODT 60 Ω. Fran: «arrancó de una».
Fran después: «podés hacer pruebas pero no me gusta que duren mucho» y «si podemos exprimir más, mejor».

**Prueba corta** (19:26): TestMem5 0.13.1, `Extreme @ anta777`, 15 minutos; prueba 6,9 GB de 15,7 (el 43 %: el resto lo ocupa la sesión de
Fran abierta). **Cortada a los 9 minutos por Fran («no quiero esperar tanto»), sin ningún error** (TestMem5 frena y lo anota en el primero):
3200 CL16 queda `probable` estable, no confirmado.

### 8.4 Exprimir más (21/12, 19:40): tiempos chicos y PBO con tope de temperatura

Con 3200 andando, lo que queda sin subir la frecuencia:

| Qué | Hoy (Auto) | Queda | Por qué |
|---|---|---|---|
| Trfc | 560 (350 ns) | **480 (300 ns)** | el AFR hace 260-280 ns; 300 deja margen para el calor de la placa de video |
| TrrdL / Tfaw | 9 / 34 | **6 / 24** | el preset «seguro» de la guía de integralfx (TrrdS queda en 6) |
| Twr / Trtp | 24 / 12 | **20 / 10** | «seguro», pares por el GDM |
| TrdrdScl / TwrwrScl | 5 / 5 | **4 / 4** | «seguro» |
| Trc | 75 | **58** | tRAS + tRP + 1 |
| Power Down Enable | Auto (prendido) | **Disabled** | un poco menos de demora; los presets de 1usmus lo apagan |
| PBO Limits | Auto (88 W, 65 A, 95 A) | **Motherboard** | el procesador frenaba en los 95 A medidos el 15/12 |
| Perform Thermal Throttle Limit | Auto (95 °C) | **Manual, 90 °C** | con el disipador de fábrica, el tope lo pone la temperatura; 90 deja 5 de margen al máximo del chip (95) |
| Curve Optimizer | −20 | **−20** | ya estaba y tiene historia limpia |
| Precision Boost Overdrive Scalar | Auto | **Auto** | el 10X sube el voltaje (SkatterBencher lo midió): más calor, y con este disipador el calor es el límite |
| Max CPU Boost Clock Override | 0 | **0 por ahora; +200 con un disipador mejor** | sube el techo de 4,65 a 4,85 GHz, pero con el de fábrica la temperatura corta antes, y es lo que más cuelgues en reposo da junto con un Curve Optimizer fuerte |

**Lo investigado para el procesador** (21/12, 19:45, pedido de Fran «dame los cambios definitivos así exprimimos de una»):
SkatterBencher #24 (5700G, refrigeración líquida, ASUS B550-I), leída entera la parte de PBO2: PBO + Curve Optimizer por núcleo + techo
+200 dio +6,7 % en un núcleo (Geekbench 5) y +16 % en varios; el Curve Optimizer −30 en todos los núcleos no aguantó, y dos de sus núcleos
sólo daban −13; el Scalar 10X sube el voltaje; el techo +200 «no rinde mucho sin las otras herramientas»; el ajuste a mano en todos los
núcleos (4,4 GHz con 1,325 V) pierde en un núcleo y sirve menos para jugar. En foros (sólo por el buscador): un 5700G sin dato de
disipador llegó a 4450 MHz con PBO Motherboard, 4525 sin límites y 4650 recién con −15; con Ryzen 5000, −15 a −20 aguanta carga pesada
y a veces se cuelga en reposo o con poca carga (AMD Community, Tom's Hardware, PCGH). Por eso el −20 se queda (acá no dio ni un error WHEA
desde febrero), pero no se le suma el techo +200 sin probarlo.

### 8.5 Medido después de la tercera visita (21/12, 19:56; `scripts\medir-procesador.ps1`, la misma de 3 minutos que el 15/12)

Datos: `C:\Games\_registros\procesador\2026-12-21-1956-despues-pbo`. Memoria leída por CPU-Z: 1600,3 MHz, 16-19-19-38, **tRC 58** (el valor
nuevo: los tiempos chicos entraron), 1T, controlador a 1595 MHz, SoC 1,09 V. WHEA: 0.

| Carga | 15/12 (3000, de fábrica salvo Curve −20) | 21/12 (3200 ajustada, PBO «Motherboard», tope 90) |
|---|---|---|
| 6 hilos | 4337 MHz, 73 °C, 46,5 W | 4292 MHz, 74 °C, 48,8 W |
| 16 hilos | 4250 MHz, 79 °C, 50,8 W | 4227 MHz, 81 °C, 60,3 W (núcleos 47,4) |
| **7-Zip, 16 hilos** | **79 076 MIPS** | **89 923 MIPS (+13,7 %)** |

- **La memoria rinde** (`probable`: una corrida de cada lado): el 7-Zip depende mucho de la memoria y subió 13,7 % con el mismo reloj.
- **El PBO «Motherboard» no cambió nada:** la tabla de energía del procesador (informe de CPU-Z) sigue con **PPT 88 W, TDC 65 A y EDC 95 A**,
  y el EDC está **en el tope (95,00 de 95,00) con 6 y con 16 hilos**, igual que el 15/12. El tope de temperatura sí entró (95 → 90). O sea:
  esa opción no levanta los topes con este APU en esta BIOS, o no quedó guardada (sin saber cuál). Los vatios de más son del controlador
  (SoC/Uncore OC Mode, SoC 1,10 V, memoria más rápida), no de los núcleos.
- **Cuarta visita:** PBO Limits **Manual** con los topes de fábrica de un 5800X en este mismo zócalo (PPT 142 W, TDC 95 A, EDC 140 A),
  con el tope de 90 °C. Si el EDC sigue en 95, la placa no lo deja subir con este APU y se vuelve a Auto.
- **Y la memoria, otra vez a 3400** (Fran: «¿no podemos subir un poco más la RAM?»). El primer 3400 (CL18-20-20-40, 1,40 V) no entrenó con
  tiempos que tenían margen en nanosegundos: el límite más probable es la frecuencia, y para eso las perillas son el voltaje y la
  terminación. Segundo intento: **DDR4-3400, FCLK 1700, 1,45 V** (el máximo diario del AFR), **18-21-21-42, tRC 64, tRFC 510** (300 ns a
  3400), **ProcODT 48 Ω** (estaba en Auto, 60), el resto como en §8.4. Ganancia esperada contra 3200 CL16: +2-3 % (`hipótesis`; el ancho
  de banda sube 6 % y el bus 6 %, la demora queda igual). Antes de tocar: **perfil 3** = 3200 afinado. Si vuelve a 2133: cargar el perfil 3
  y poner de nuevo los topes del PBO a mano.
- **20:14: 3400 tampoco con 1,45 V y ProcODT 48** (Fran: «no se pudo»). Windows volvió a 3200 (medido), con el perfil 3 cargado; 0 WHEA.

### 8.6 El techo de este chip, buscado (21/12, 20:20) y el último intento

- **La calculadora de 1usmus** (DRAM Calculator for Ryzen) tiene presets del AFR **hasta 3200-3333** («fix to the AFR safe preset for
  3200-3333 MHz», notas de la v1.6.0); TechPowerUp lista para MFR/AFR sólo 3200 CL16 con 1,35-1,37 V (leído).
- **Foros** (por el buscador): «Hynix A-die… mostly capable of 3200, but a good many unable to get past 2933» (Tom's Hardware); a un kit
  Corsair 3000 C15 le dijeron que 3200 es «probably the highest» (Linus Tech Tips); otro kit estable a 3200 no anduvo a 3466 «with any
  settings» (TechPowerUp). La guía de integralfx da 3600 como techo *promedio* del AFR: este kit está debajo del promedio.
- **El controlador no es el límite:** SkatterBencher corrió un 5700G a DDR4-4266 parejo (FCLK 2133).
- **Último intento:** DDR4-**3333** (el techo de los presets), FCLK 1667, **CL16-20-20-40**, tRC 61, tRFC 500 (300 ns), 1,45 V, ProcODT en
  Auto (el 48 no ayudó) y **CLDO VDDP 0,900 V** (hoy 0,751; la guía de integralfx dice que subirlo ayuda a entrenar, sin dato para
  Cezanne: `hipótesis`). Ganancia contra 3200 CL16: +1-2 % (`hipótesis`). Si no arranca: perfil 3 y los topes del PBO a mano, y la
  memoria queda en 3200 afinado, que ya da +13,7 % en 7-Zip.
- **Fran preguntó si vale la pena (20:20). Respuesta: no.** +1-2 % es ~0,5 FPS sobre ~34, no se ve a ojo; la chance de que arranque es
  baja (el chip ya falló dos veces a 3400 y 3333 es su techo de preset), y al límite los cierres se confunden con los de VODKA.
- **Medido 20:20** (`2026-12-21-2019-tras-intento-3400`): 7-Zip 89 048 MIPS (19:56 dio 89 923 con lo mismo: el banco varía ~1 %); 4258 MHz
  con 6 hilos, 4219 con 16, 81 °C, 0 WHEA. **Los topes del PBO siguen de fábrica: PPT 88, TDC 65, EDC 95, y el EDC en el tope.** El
  perfil 3 se guardó con «Motherboard»: los topes a mano nunca llegaron a medirse. Es lo único que queda que puede dar algo (+3-5 % de
  reloj con carga de juego, `hipótesis`, si la placa lo deja), y no tiene riesgo de no arrancar.
- **Lo que más se notaría y no es de la BIOS:** 32 GB (2 × 16). §7: con 16 GB los tirones vienen de la memoria libre, no del procesador.

**¿Un disipador mejor?** Sí conviene, si sale barato. Con el de fábrica se midieron 0,7 °C por vatio (15/12), y con PBO el que frena es la
temperatura: un disipador de torre le devuelve ese margen. En un 5700X, con 3 hilos, el de fábrica marcó 79,9 °C y un Pure Rock 2 52,9
(ComputerBase, leído el 15/12). En el GTA se espera poco, +2-5 % (`hipótesis`), más el techo +200 que recién ahí vale la pena, y mucho
menos ruido. Que entre: altura del gabinete y memoria alta (51 mm, en A2); una torre de 120 mm con el ventilador del lado de afuera.

Antes de tocar: perfil 2 de la BIOS = 3200 CL16 andando. **Si falla:** no arranca → la placa vuelve sola a 2133 → cargar el perfil 2. Se
reinicia sola o WHEA de núcleo → Curve Optimizer a −15 o PBO Limits a Auto. Errores de memoria o el GTA se cierra → perfil 2. Curve Optimizer: −20, como estaba.

## Conclusion

Las estelas tienen tres fuentes separadas y cada una su arreglo: los reflejos (`LARP_PINGPONG_EXCHANGE=0`), el DLSS en nativo
(bajar a Calidad) y los cuadros generados (apagarlos). Las franjas y bloques se sacan con los dos `SPLIT` en 0. Se aplica todo
junto porque cada arreglo está probado por separado por otros; si queda una mancha **sólo detrás de los autos**, es #2981 y el plan
B es el escalador del juego. Si la ropa cambia de color, `LARP_PROMOTE_BINDINGS=0`. En esta PC todo es `probable` hasta que Fran
juegue y lo vea. La 0.7.7 ya trae #2751 (los dos `SPLIT` se sacaron) y no #2835 (el otro queda).

**Equilibrio (2026-12-17, 0.7.7):** en la ciudad frena el procesador. DLSS en Calidad, y distancia 80 %, gente 75 %, tráfico 65 % y
tope 40 (§6). La tabla de §4 vale para la imagen; donde difiere de §6, manda §6.
