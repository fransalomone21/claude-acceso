# Ficha de la PC de casa (PCFRAN): equipo, mediciones y dónde está cada registro

**Para qué es:** decidir qué conviene comprar (disipador, memoria, procesador) y entender qué limita a los juegos, sin
volver a medir lo que ya se midió. **Medido el 2026-12-22** salvo donde dice otra fecha. El estado se mide, no se lee: antes de
decidir, se corre la ficha de nuevo (abajo). Sin números de serie (el repo es público): la salida completa queda en la PC.

## 0. Cómo la usa una sesión nueva

| Para | Comando (en la PC, `proyectos/ingenieria/juegos-casa/scripts/`) | Deja |
|---|---|---|
| el equipo de hoy (piezas, memoria, placa de video, discos, Windows, errores de hardware) | `powershell -NoProfile -File ficha-pc.ps1` | `C:\Games\_registros\pc-ficha\ficha-<fecha>.txt` |
| una partida del GTA: FPS por cantidad de dibujos, tirones, uso de placa, procesador y RAM | `python medir-partida.py` (lee `launcher.log` de VODKA y `C:\Games\_registros\rendimiento-*.csv`) | por pantalla |
| qué eligió Fran en el lanzador o en F10, y qué cambió | `python leer-vodka.py --cambios` | `C:\Games\_registros\vodka-ajustes\` |
| el procesador: reloj, temperatura, vatios, topes y 7-Zip (3 min, pide admin) | `medir-procesador.ps1` | `C:\Games\_registros\procesador\<fecha>\` |
| comparar runners o versiones con un recorrido fijo (VIrage) | `comparar-runners.ps1` (por la tarea `VODKA-sombreadores-Juegos`) | `C:\Games\_pruebas\gta6-comparacion\` |

Lo que se mide se registra acá con su fecha; la historia y las fuentes, en `gta-vi-comunidad.md` (§6-§8) y `gta-vi-larpcity.md`.

## 1. El equipo

| Pieza | Qué es | Dato que importa para comprar |
|---|---|---|
| Procesador | **AMD Ryzen 7 5700G**, 8 núcleos y 16 hilos, zócalo **AM4**, 16 MB de caché L3 (un 5800X tiene 32, un 5800X3D 96) | jugando va a 4,22-4,44 GHz frenado por el tope de corriente (EDC 95 A, en el tope en todas las mediciones); su máximo es 4,65 |
| Disipador del procesador | **el de fábrica (AMD Wraith Stealth)** (dicho por Fran el 15/12; no se ve desde Windows) | 0,7 °C por vatio medido; 81 °C a fondo con 60 W; el límite para acelerar es la temperatura |
| Placa madre | **ASUS ROG Strix B450-F Gaming II**, BIOS **5602** (12/01/2025), AGESA ComboAM4v2PI 1.2.0.E | 4 ranuras de memoria (A1, A2, B1, B2), máx. 128 GB; PCIe 3.0 (la placa de video va a Gen 3 x16) |
| Memoria | **16 GB**: 2 × 8 GB Corsair Vengeance RGB Pro **CMR16GX4M2C3000C15**, en A2 y B2. Chips **SK Hynix 8 Gb AFR** (`probable`: etiqueta ver5.30 y fecha 2017) | va a **DDR4-3200 CL16-19-19-38 afinada, bus interno 1:1 a 1600, 1,40 V** (desde el 21/12; de fábrica 3000 CL15); 3400 no arrancó dos veces: es el techo del chip. Los módulos miden 51 mm de alto |
| Placa de video | **NVIDIA RTX 3090 Zotac, 24 GB**, driver **591.86** (no se actualiza: §7 de gta-vi-comunidad), vBIOS 94.02.42.80.9f (Zotac), Resizable BAR prendido (BAR1 32 GB) | tope de potencia 350 W (máx. 385); 61-68 °C jugando |
| Disco | **Samsung PM981 NVMe 1 TB**, salud bien; C: con 89 GB libres (22/12) | un solo disco |
| Monitor | **Dell S2716DG**, 2560 × 1440 a 144 Hz con G-Sync | |
| Windows | 11 Pro, build 26200; memoria virtual fija 32 GB; programación de GPU por hardware prendida; plan Alto rendimiento; aislamiento del núcleo apagado; 0 errores de hardware (WHEA) en 30 días | |
| Fuente | **600 W, 80 Plus Bronce** (Fran, 22/12; marca y modelo sin saber) | **por debajo del mínimo de NVIDIA para una 3090 (750 W)**; la 3090 hace picos de ~1 ms de hasta 550-570 W (Guru3D, Seasonic). Ver §3 |
| Gabinete | **Sharkoon** (Fran, 22/12; modelo sin saber) | el modelo dice la altura máxima de disipador; según el modelo, Sharkoon va de ~150 a ~165 mm: **pedirle el modelo o una foto** antes de elegir disipador |

## 2. Qué rinde y qué limita (medido)

**En el GTA VI (VODKA) en la ciudad manda el procesador**, y los tirones vienen de la poca RAM libre:

| Fecha y versión | Ajustes | FPS (mediana, escenas de >3000 dibujos) | Placa | Procesador / núcleo más cargado | RAM libre (mínimo) |
|---|---|---|---|---|---|
| 15-16/12, 0.7.5 | sin recortes | 27,7-28,8 | 71-78 % | 93-94 % / 100 % | 2,0-2,2 GB (0,36) |
| 17/12, 0.7.7 | gente 75 %, tráfico 65 %, distancia 80 %, tope 40 | **33,7**; tirones >100 ms: 13 | 77 % | 86 % / 100 % | 2,8 GB (0,64) |
| 21/12 20:37, 0.9.0-rc.4 | lo mismo, DLSS Calidad | 30,6; tirones >100 ms: 38 | 85 % | 94 % / 100 % | 1,8 GB (0,32) |
| 21/12 21:09, 0.9.0-rc.4 | DLSS Ultra Calidad y nativo, reconstrucción de rayos | 26,7 | **97 %** | 67 % / 88 % | 1,7 GB (0,34) |

- La placa de video sola daría ~44 FPS con DLSS Calidad (`probable`: 33,7 / 0,77). Con DLSS por encima de Calidad pasa a ser ella el límite.
- Cada 1000 dibujos cuestan 2,4 ms de procesador por cuadro (1305 muestras, 15-16/12).
- VIrage, recorrido «ciudad y ruta», sin recortes (21/12): 0.7.7 23,5 FPS en el centro; 0.8.1 23,0; las dos no llegan a cargar el mundo a 180 km/h.

**El procesador, con `medir-procesador.ps1`** (3 min; reposo, 6 hilos y 16 hilos con 7-Zip):

| Fecha | Memoria | 6 hilos | 16 hilos | 7-Zip (16 hilos) |
|---|---|---|---|---|
| 15/12 | 3000, Curve Optimizer −20 (ya estaba) | 4337 MHz, 73 °C, 46,5 W | 4250 MHz, 79 °C, 50,8 W | 79 076 MIPS |
| 21/12 19:56 | 3200 afinada, PBO «Motherboard», tope 90 °C | 4292 MHz, 74 °C, 48,8 W | 4227 MHz, 81 °C, 60,3 W | **89 923 (+13,7 %)** |
| 21/12 20:19 | lo mismo | 4258 MHz, 75 °C, 48,5 W | 4219 MHz, 81 °C | 89 048 |

Los topes de energía del procesador siguen de fábrica (PPT 88 W, TDC 65 A, EDC 95 A): el PBO «Motherboard» de esta BIOS no los levanta con
este APU. Ponerlos a mano no se llegó a probar.

## 3. Lo que hay que saber para cada compra

- **Fuente (lo primero, por riesgo):** 600 W Bronce con una 3090 de 350 W de tope y picos de ~570 W. NVIDIA pide 750 W; los que prueban
  fuentes recomiendan 850 W para una 3090. Medido acá: la placa llegó a **339,6 W** de promedio de 5 s (registros del 14-17/12) y el total
  del equipo jugando anda en ~450-500 W sin contar los picos. **Apagones de golpe (Kernel-Power 41, sin pantalla azul):** 64 desde febrero.
  Cruzados con el registro de rendimiento (22/12, `apagones.ps1` de la sesión, no está en el repo), casi todos fueron **sin juego abierto**
  y con horas hasta el arranque siguiente (cortes de luz o apagado desde la zapatilla), y el del 21/12 18:37 fue el overclock de la BIOS.
  **Uno calza con la fuente:** el **14/12 a las 22:08**, con LarpCity jugando, la placa al 94 % y 309 W; el registro se corta y la PC vuelve
  a arrancar a las 22:23 con apagón de golpe (`probable`; también puede ser un cuelgue). Fran no recuerda otros mientras jugaba
  (sin preguntar todavía). **Qué comprar:** una de **850 W, 80 Plus Gold, ATX 3.0 o 3.1** (bancan los picos por norma) de una marca con
  buenas pruebas; también es la que permite un procesador más potente después. **Mientras tanto, gratis:** bajar el tope de potencia de la
  placa a ~280-300 W (`nvidia-smi -pl`, pide admin, se pierde al reiniciar salvo que lo ponga una tarea): con el procesador como límite en
  el GTA, casi no cuesta FPS (la placa iba al 75-85 %) y achica los picos (`hipótesis`, sin medir).
- **Disipador del procesador:** es lo que hoy limita acelerar (temperatura, 0,7 °C por vatio). Referencia: en un 5700X con 3 hilos, el de
  fábrica dio 79,9 °C y un be quiet! Pure Rock 2, 52,9 °C (ComputerBase). En el GTA se espera poco, +2-5 % (`hipótesis`), más el techo
  +200 MHz que recién con un disipador mejor vale la pena, y mucho menos ruido. **Que entre:** altura del gabinete (sin saber) y la memoria
  de 51 mm en A2 (una torre de 120 mm con el ventilador del lado de afuera, o de perfil compatible).
- **Memoria:** lo que más se notaría es **32 GB** (2 × 16): los tirones de la ciudad coinciden con menos de 1-2 GB libres. Lo ideal, un kit
  2 × 16 nuevo en vez de sumar módulos sueltos (8 + 8 + 8 deja una parte en canal simple y mezcla kits; hay casos de inestabilidad en B450).
  El controlador del 5700G banca DDR4-4000 parejo; el techo lo pone el chip de la RAM (el AFR de hoy no pasa de 3200).
- **Procesador:** el límite del GTA. En AM4 el que más rendiría en juegos es el **5800X3D** (96 MB de caché; estimado +30-50 % en escenas de
  procesador, sin medir con este juego). Antes de comprar: que la BIOS de esta placa lo soporte (lista de procesadores de ASUS para la
  B450-F Gaming II), **una fuente nueva** (con 600 W y la 3090, no: ver arriba) y otro disipador (el de fábrica no alcanza).
- **Orden sugerido por lo medido:** fuente → RAM 2 × 16 → disipador → procesador. La fuente es riesgo; la RAM saca los tirones; el
  disipador da poco solo; el procesador es lo que más FPS da, y necesita las tres anteriores. Al sacar el 5700G se pierde su
  video integrado (sin importancia con la 3090).
- **Placa de video:** no limita en el GTA con DLSS Calidad.

## 4. Dónde está cada registro (en la PC; no van al repo)

| Carpeta | Qué hay |
|---|---|
| `C:\Games\_registros\pc-ficha\` | las fichas fechadas de `ficha-pc.ps1` |
| `C:\Games\_registros\procesador\<fecha>\` | `resumen.txt`, `reposo.txt`, `hilos6.txt`, `hilos16.txt` (CPU-Z con sensores, topes de energía, 7-Zip) |
| `C:\Games\_registros\rendimiento-<fecha>.csv` | cada 5 s mientras hay un juego abierto: quién está en pantalla, placa (%, MHz, W, °C, ventilador, memoria), procesador total y núcleo más cargado, RAM libre, páginas por segundo, memoria comprometida |
| `C:\Games\_registros\cpuz-pci.txt`, `gpuz-2026-12-15.xml` | informes completos de CPU-Z y GPU-Z (15/12) |
| `C:\Games\_registros\ventilador-<fecha>.log` | el control del ventilador de la placa de video (tarea SYSTEM) |
| `C:\Games\GTA VI - VODKA\logs\launcher.log` | VODKA: FPS y dibujos cada 5 s, tirones, versión, ajustes leídos |
| `C:\Games\_registros\vodka-ajustes\` | lecturas de `leer-vodka.py` |
| `C:\Games\_pruebas\gta6-comparacion\corridas\` | corridas de VIrage (cuadro por cuadro) |
| `C:\Games\_respaldos\` | respaldos fechados: partidas, configuraciones, el vBIOS de la placa de video (`vbios-zotac-3090`) |
| `C:\Users\Fran\Downloads\SPD_Corsair_CMR16GX4M2C3000C15_0x52.spd` | el volcado de la memoria (21/12) |
| BIOS, **Tool → ASUS User Profile** | perfil 1 = de fábrica con D.O.C.P. 3000, Resizable BAR y Above 4G; perfil 2/3 = 3200 afinada (gta-vi-comunidad §8) |
