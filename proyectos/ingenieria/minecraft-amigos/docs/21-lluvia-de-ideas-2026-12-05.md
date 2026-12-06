# Lluvia de ideas — 2026-12-05: terminar barato, rápido y bien

Pedido de Fran (2026-12-05 noche): «no estamos construyendo el Hubble: desarrollá criterio y decime cómo hacer esto
barato, rápido y bien»; «no quiero tanta verificación»; «usá tu inteligencia en cuestionar lo que yo pido, el método y
el alto nivel». Esta página reemplaza, como plan, a `16-producto-v2.md` y `20-plan-hasta-terminar.md` hasta que Fran
elija camino.

## 0. La meta y el estado medido

La meta real es N-01: **jugar juntos**. Medido hoy: Fran y Joaqui jugaron Apretundo 2 h (18:46-20:48, `latest.log`),
o sea que **la casa ya juega**. Lo que falta para la meta es poco; lo que falta para el criterio de la fase 3 del PDP
(mundo nuevo sin sesión, Male con doble clic, cuatro sabotajes, máquina invitada) es mucho más, y casi todo es de una
meta que se infló.

## 1. Por qué rindió poco (medido)

| Hipótesis | Grado | Evidencia |
|---|---|---|
| El método cuesta más que la obra | confirmado | la puerta exigió **~141 K caracteres** antes de la primera acción de esta sesión (134 057 + m24), y **~30 K más** para escribir esta página, porque el título «La meta» del molde de la propia lluvia dispara el concepto alcance (DA-132) y `-Excepcion` no lo libera (DA-121); DA-160 midió ~45 % de la ventana en la entrada de una sesión de trabajo; ESTADO 52 KB de historia, HANDOFF 70 KB, 15 docs (~165 KB); 3 803 líneas de `.md` contra 7 222 de `.py`; la propia puerta propone sacar el contrato y el PDP del proyecto (12 sesiones sin uso) |
| Verificación como ritual | confirmado en parte | 13 `probar_*.py`, banco de la noche de 20 min por corrida (tres corridas gastadas en un modo, lección del 05/12); los tests encontraron bugs reales, pero **de piezas propias que no hacía falta construir** (puesta al día propia: `options.txt` roto, comando previo viejo que rechazó a Joaqui 3 veces, TLS 1.2) |
| Alcance inflado | confirmado | 18 necesidades, 20 L0, **52 L1** para jugar entre 4: indicadores por aspecto, perilla, fotos por carta, combos con concepto, sin internet, invitados, mundos sin límite, Doctor, semáforo, red de respaldo |
| Sesiones partidas | probable | una noche entera del hilo parado esperando un clic (lección del 05/12); DA-159; cada hija re-lee la entrada |
| Reinventar lo que existe | confirmado | `12-investigacion-sistema.md` ya había encontrado AutoModpack, packwiz y `.mrpack`; el spike de AutoModpack (S5) **se planeó y nunca se corrió**, y se construyó la puesta al día propia |

119 commits desde el 02/10, 89 entre el 29/11 y hoy, **62 sólo hoy**: mucha actividad, poco cierre. La causa, un nivel
arriba: el método no tiene un eje de «cuánto está en juego» (DA-161) y cada deseo de Fran se volvió un «deberá» con su
prueba. NASA ya tenía la tijera y no se usó: *«Distinguish between needs and wants. If it is not necessary, it is not
a requirement. Ask, "What is the worst that could happen if the requirement was not included?"»* (SEH App. C, C.4).
La meta que se deduce de la conducta fue «construir Minecraft Casa», no «jugar».

## 2. ¿El reloj estaba puesto?

Sí, y no se miró. Verificado hoy en la API de Modrinth (NeoForge 1.21.1): **AutoModpack** 46 versiones (5.0.0-rc.7,
24/10/2026), **Chunky** 1.4.23, **C2ME** 0.4.0-alpha (73 versiones). Packs curados de 1.21.1 NeoForge vanilla+ con
estructuras y jefes: WoX's Enhanced, Sibo's Vanilla Enhanced, Vanilla Modernized, Better MC 5 (ya medido).

## 3. El lag (prioridad 1, en cualquier camino)

Medido en Apretundo: **8 «Can't keep up» en 2 h**, picos de 2 a 16 s, no sostenidos. Coinciden con jugadores entrando
(2,6 y 2,0 s), con moverse rápido por terreno nuevo («moved too quickly» en bote, logro *Ice Maze*: 4,2, 2,4, **16,1** y
8,6 s) y una con spark muestreando. Fran se reconectó 4 veces. Server: 219 mods, view 10, **simulation 10**, 8 GB,
con lithium/ferritecore/modernfix/noisium, **sin Chunky**. Diagnóstico (probable): **generar terreno nuevo con 219
mods en el hilo del server**; el ping de 2 barras sale de esos tirones (se mide en ese hilo), no de la red (3 ms
medidos). Arreglo: respaldo → `simulation-distance` 10→6 → Chunky pregenera un radio alrededor de donde juegan, con la
note prendida y nadie adentro → Fran juega y dice. Si sigue: un `spark profiler` de 60 s jugando nombra al culpable.
C2ME no (alfa, riesgo con 219 mods de mundo).

## 4. Las alternativas (de la más alta a la más baja en la escala)

| | Qué | Costo | Se deshace | Primer sondeo |
|---|---|---|---|---|
| **a** | **Cortar la meta**: congelar lo que hay (el exe y la tienda andan), cerrar el lag y los 2-3 huecos, no fabricar nada más | 1 sesión | sí | Fran juega una tarde sin tirones |
| **b** | a + **AutoModpack**: un jar en el server y en cada cliente; el cliente se pone al día al conectarse. Reemplaza la puesta al día propia, el comando previo y el kit de invitado; el exe queda en «prender server + abrir Prism» | a + 1 sesión (spike con conejito, después Apretundo) | sí (se saca el jar) | un cliente vacío entra a conejito y baja los 98 mods solo |
| **c** | Modpack curado (WoX's / Sibo's) para un mundo **nuevo**, más pocas cartas propias: la compatibilidad la resuelven sus autores | 1 sesión | sí, pero Apretundo no se migra (cambiar el mundo de mods rompe el terreno) | el pack arranca con las cartas de terror encima |
| — | **Mi estilo** sin código: shaders y texturas los elige cada uno en las Opciones del juego; sólo hace falta poner los zips en la instancia una vez | minutos | sí | Male elige un shader en el menú |
| — | Descartado: server alquilado (cuesta plata y la note tiene 24 GB), C2ME (alfa), seguir el plan v2 (16 §6) tal cual |

## 5. Lo que se deja de hacer

Indicadores por aspecto, perilla de dificultad, fotos por carta, combos con concepto, `compat.py` (las barreras 1-2 y
la prueba de server y cliente ya lo cubren), «Mundo nuevo» con ícono, banco de la noche, saboteadores nuevos, sin
internet, sesiones hijas. Se cumplen si salen solos; no se fabrican. Los requisitos pasan a una v0.5 que deja como
«deberá» sólo lo que sostiene el «terminado» de abajo; el resto queda escrito como deseo («debería»).

## 6. El calibre

- **Rigor alto sólo donde no hay vuelta atrás**: respaldo del mundo antes de tocarlo, y la prueba de server + cliente
  antes de publicar mods sobre un mundo con gente (ya existe). El firewall, con el sí de Fran.
- **Todo lo demás en frío**: se hace, Fran lo prueba jugando, y recién con su «anda» la sesión registra. Una sola
  verificación por pieza: el efecto que ve Fran.
- **Lectura de entrada**: ESTADO de una página (lo vigente; la historia a `docs/historia.md`, no exigida), HANDOFF de
  30 líneas, sin libro de NASA para este proyecto (clase de riesgo D, DA-161). De ~141 K a ~25 K caracteres.

## 7. Terminado (propuesto)

1. Doble clic en `Minecraft.exe`, en la note y en la PC, prende el mundo y entra; una tarde de juego sin tirones.
2. Fran suma o saca un mod desde la página, sin sesión, y la próxima apertura lo trae en las dos máquinas.
3. (si Fran lo elige) un amigo de afuera entra con una instalación de ~15 min.

## Las decisiones de Fran

1. ¿Qué camino: a, b o c?
2. ¿«Terminado» incluye amigos de afuera (línea 3) o sólo la casa?
3. ¿Sí a achicar lo que lee cada sesión de este proyecto (clase D)? Es un freno: decide él.

## Fuentes

- AutoModpack: <https://modrinth.com/mod/automodpack>, <https://www.curseforge.com/minecraft/mc-mods/automodpack>
- Chunky: API de Modrinth, `project/chunky/version?loaders=["neoforge"]&game_versions=["1.21.1"]` (1.4.23)
- C2ME NeoForge: <https://modrinth.com/mod/c2me-neoforge>
- Packs: <https://www.curseforge.com/minecraft/modpacks/woxs-enhanced>,
  <https://www.curseforge.com/minecraft/modpacks/sibo-s-vanilla-enhanced>,
  <https://www.curseforge.com/minecraft/modpacks/vanilla-modernized-neoforge>
- NASA: SEH App. C, C.4 (la tijera de los requisitos); SEH 6.8 p. 167 («commensurate with the consequences»);
  NPR 8705.4 (clases de riesgo A-D)
