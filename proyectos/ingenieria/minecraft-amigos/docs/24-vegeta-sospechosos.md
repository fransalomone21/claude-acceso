# Vegeta: qué mods serruchar si vuelve el atraso al explorar (2026-12-15)

Pedido de Fran: «registrá los mods sospechosos de eso que antes no pasaba por si queremos serruchar rápido y jugar bien».
La causa y el arreglo (C2ME en el server) están en `ESTADO_ACTUAL.md`, bloque del 2026-12-15. **Nada de esta lista se sacó.**

**Qué está medido y qué no.** Medido: quién aparecía en las 21 pilas tomadas durante las trabas (`reloj4`, `reloj5`) y la fecha en
que entró cada jar. **No está medido cuánto baja cada uno al sacarlo**: son sospechosos, no culpables probados. Eso lo
dice `medir_generacion.py` sobre la copia, unos 3 minutos por mod (base 6,7 pedazos por segundo sin C2ME; 35,5 con C2ME).

## El orden para serruchar

| # | Mod (jar) | Entró | Por qué es sospechoso | Grado | Qué se pierde al sacarlo |
|---|---|---|---|---|---|
| 1 | **WilderWild + FrozenLib** (van juntos) | 29/11 | FrozenLib frena el server en cada tic preguntando en qué estructura está el jugador: 9 de las 15 pilas sin C2ME | confirmado que frena ahí; sin medir cuánto mejora sacarlo | **sus bloques y bichos ya puestos desaparecen**; sale del server, la note, la PC y el kit de Agus |
| 2 | **Oh The Biomes We've Gone** (+ Trees, CorgiLib) | 29/11 | biomas nuevos sobre Terralith y Tectonic; ya colgó el server el 29/11 por CorgiLib | hipótesis | sus maderas y bloques desaparecen; de las cuatro partes |
| 3 | **Structory, Structory Towers, Tidal Towns, Battle Towers, Trek, Medieval Buildings** | 29/11 | más estructuras que sortear en cada pedazo, en el hilo lento | hipótesis | sólo las estructuras nuevas: lo ya generado queda si usa bloques de Minecraft |
| 4 | **Repurposed Structures** | 27/11 | aparece armando estructuras en las pilas | probable | estructuras nuevas |
| 5 | **Moog's** (Voyager, Soaring, Nether, End + `moogs_structures`) | 27/11 | aparece en las pilas probando si la estructura entra | probable | estructuras nuevas |
| 6 | Dungeons and Taverns, Towns and Towers, Explorify, Formations, Additional Structures | 27/11 | mismo tipo de trabajo; no aparecieron con nombre | hipótesis | estructuras nuevas |

**Los del 29/11 son los que coinciden con «antes no pasaba».** El primer tajo, por riesgo, es el **3**: no se llevan bloques.
El de más efecto esperado es el **1**, y cuesta lo construido con WilderWild.

**No tocar:** Lithostitched aparece en 12 de 15 pilas, pero es la librería que arma las estructuras de los demás (Tectonic la usa):
es el obrero, no el que pide el trabajo. Terralith y Tectonic son el terreno del mundo: sacarlos deja cortes rectos en el mapa.

## Cómo se serrucha

1. Vegeta apagado y respaldo de `agus-1.21.4\world` (el de hoy: `tienda\respaldos\vegeta\20261215-antes-c2me`).
2. Probar primero en `diagnostico\vegeta-copia`: sacar el jar, `python medir_generacion.py <copia> sin-<mod>` y comparar con 35,5.
3. Si sube, sacar el mismo jar del server, la note, la PC y el kit, y comentar su línea en `pack/agregar.txt`.
