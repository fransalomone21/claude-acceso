# La carpeta Juegos: cómo está ordenada y qué hay (26 de diciembre de 2026)

Fran: esto es lo que ves en `Escritorio\Juegos`, igual en la note y en la PC. Lo técnico vive en el repo
(`proyectos/ingenieria/juegos-casa/`); acá va lo que cambia para vos.

## Cómo está ordenada

Arriba, numeradas, las **puertas**: de dónde se juega (01 a 07), las dos formas de buscar (08 y 09) y las tiendas (10). Abajo, sin
número, las **tripas**: lo que necesitan los emuladores y BLACK para andar, que no se abre para jugar.

| Dónde | Qué hay |
|---|---|
| **01 - Juegos de PC** | los juegos de PC, uno por acceso, con el ícono del juego (The Last of Us, Sparking ZERO, Isaac, Gang Beasts…). En la PC, «GTA VI» abre el VODKA; los otros están en «GTA VI - otras versiones» |
| **02 - Sega** | los clásicos de Mega Drive, con su carátula. Cada uno abre «los dos en esta máquina»; las formas en red (ser anfitrión / unirse) están en «Jugar en red (cada uno en su pantalla)» |
| **03 - PS2** · **04 - PS3** · **05 - Android** | los juegos de cada consola, con su carátula (PS2) o el ícono del juego (PS3). Android sólo en la PC (en la note el 05 falta a propósito: así cada carpeta se llama igual en las dos) |
| **06 - Friv 2010** | los Flash y los de Facebook de la época, por tema, y «De a dos en el mismo teclado» |
| **07 - Minecraft** | un solo acceso: «Minecraft» (mundos, mods, servers: todo adentro), el mismo del Escritorio |
| **08 - De a dos** | una carpeta por juego de a dos, con sus accesos y «Como jugar de a dos.txt»: la de las juntadas |
| **09 - Por tipo y modo** | todos los juegos otra vez, por modo (un jugador, cooperativo, cada uno en su pantalla…), por tipo (acción, construcción…) y por versión (original, con mods, de fans) |
| **10 - Tiendas y emuladores** | Steam, Epic, EA, Google Play, BlueStacks, PCSX2, RPCS3 y RetroArch (cada máquina, los que tiene) |
| BLACK | el proyecto de BLACK, con sus lanzadores |
| Emuladores · Juegos de emulador · Mods · Utilidades | las tripas: BIOS, ISOs, mods y herramientas (DS4Windows, Cheat Engine). Quedan donde estaban porque BLACK y los scripts las usan por su ruta |

Los dos juegos que estaban instalados adentro del Escritorio (Enter the Gungeon y Gang Beasts) se mudaron a
`C:\Games`, con todos los demás; sus accesos siguen en 01 y 08.

**Todo esto se arma solo desde la lista de juegos del repo**: si un juego nuevo se instala, la próxima vez que
se arma aparece; si algo se borra de estas carpetas, se vuelve a poner. Lo de adentro no se toca a mano.
En la note las carpetas ya están en íconos grandes; en la PC, si se ven chiquitos: Ver > Íconos grandes.

Los accesos viejos (los sueltos de Juegos, «Juegos de a dos», «Sega - los dos en la PC», «Juegos de PC\Accesos»
y el Minecraft viejo) no se borraron: están en `C:\Games\_indice\accesos\` de cada máquina, con la misma ruta
que tenían, y de ahí los copia el índice.

**Hoy (26/12):** la note tiene 55 juegos y la PC 51. Un juego que se desinstala sale solo del índice, aunque su acceso exista. Lo que está en un disco USB (Battlefront II original, tres BT3)
aparece con «(disco USB)» en el nombre: hay que enchufarlo antes.

## De a dos

- **Los clásicos de Sega** (Double Dragon II y 16 más: Streets of Rage 1-3, Golden Axe I-III, Double Dragon 1 y
  3, Battletoads, Tortugas Ninja, Gunstar Heroes, Contra Hard Corps, ToeJam & Earl, Sonic 2 y 3, Mega
  Bomberman): **lo recomendado es los dos en la PC con dos joysticks** («los dos en esta maquina»). En red
  («ser anfitrion» en una, «unirse a ...» en la otra) anda, pero anoche se ralentizó y se desincronizó; desde
  hoy RetroArch juega en red con 2 cuadros de margen y chequea cada medio segundo que las dos vayan iguales,
  que es el arreglo para eso. Falta probarlo jugando.
- **The Last of Us de PS3, Facciones (el multijugador), uno en la note y otro en la PC** — *casi*: el acceso
  «The Last of Us - Facciones de a dos» (carpeta PS3 y Clasificados\De a dos) prende solo el servidor casero de
  la PC, chequea que el juego sea el mismo en las dos y abre el juego. Cuentas: **Fran** en la note, **Male** en
  la PC. Ya entra a Facciones y habla con el servidor; **falta una traba**: la versión 1.00 pide el «Online Pass»
  (el código que venía en la caja), y la 1.11 pide unos mapas gratis de la tienda de PS3, que ya no existe. Hasta
  resolver una de las dos, no se llega a la partida. Los gráficos verdes tienen arreglo puesto (parches oficiales
  de RPCS3 + ajustes de la wiki), sin mirar todavía en pantalla.
- **Nuevos, gratis y de a dos (3/12/2026)**, sueltos en Juegos y en las dos máquinas, cada uno con su
  «Como jugar de a dos.txt» en Clasificados\De a dos:
  - **Super Smash Flash 2** — peleas estilo Smash; en la misma compu o cada uno en la suya (LAN).
  - **SuperTuxKart** — carreras de karts; pantalla dividida o cada uno en la suya (LAN).
  - **Teeworlds** — tiros 2D; cada uno en la suya, uno crea la partida en LAN.
  - **OpenRA** — Red Alert y Comando y Conquista rehechos; cada uno en la suya. La primera vez pide bajar el
    contenido original desde el menú (gratis).
  - **Liero** — los gusanos a los tiros, de a dos en el mismo teclado.
  Para jugar con Kevin por ZeroTier: el que crea la partida le pasa su IP (la de la PC es 10.147.20.3).
- **Friv 2010 \ De a dos en el mismo teclado**: 1.390 juegos Flash de dos jugadores más, en seis carpetas
  por tipo (peleas, plataformas, deportes, tiros, carreras, arcade). El detalle, en el LEEME de Friv 2010.
- **CoD World at War**: pantalla dividida en una compu (la receta entera está en la carpeta PS3 y en «Clasificados\De a dos»).
- **Minecraft**: abajo.
- Cada juego de a dos dice en su txt si está **probado**, **probable** o **sin probar**.

## Minecraft

1. En la **note**: «Server de la tienda». Prende el server **y** el pack (las dos cosas, de una).
2. En cada máquina: **Prism Launcher** > instancia **«Tienda 1.21.1»** > Jugar. Se pone igual al pack sola y
   entra directo al server.
3. Para cambiar los mods: **«Tienda de mods»** en la note, elegís y confirmás; la próxima vez que abran el
   juego, las dos máquinas se actualizan solas. Hoy está publicada **Aventura minecraftera** (106 mods).
4. **Kevin** desde su casa: el paquete de Kevin (`C:\Users\frans\MinecraftServer\tienda\paquete-kevin.zip`),
   una sola vez.
- Probado hoy: el server acepta a la PC por ZeroTier y por la red de casa; todos los jars del catálogo (297)
  están también guardados en la PC en `C:\Games\Minecraft-mods`, ordenados por familia.
- **Lo tuyo**: en Prism de cada máquina, la cuenta sin conexión (Cuentas > Agregar sin conexión): en la PC,
  **Kheven**; en la note, la tuya (hoy la note no tiene ninguna, y sin cuenta Prism no abre el juego).

## Lo que se puede sumar (y qué hace falta)

| Qué | Qué hace | Qué hace falta |
|---|---|---|
| **RetroBat con tema de cajas** | la vitrina con las cajitas, como en la captura que mandaste | una sesión; que elijas el tema entre 2 o 3 que te muestro |
| **PS Rewired** | revive el online de juegos de PS2 y PS3 en el emulador | una cuenta gratis (la hacés vos) y las ISOs (vos) |
| **DCNet** | el online de Dreamcast desde el emulador Flycast | instalar Flycast (gratis) y las imágenes (vos) |
| **OnlineCTR** | Crash Team Racing de PS1 en red, cada uno en su pantalla | DuckStation y el mod (gratis); la copia NTSC-U (vos) |
| **Remote Play Together** | juegos de Steam de a dos por internet: sólo el que hostea tiene el juego | Steam en la PC con el juego |
| **Streaming PC → note** (Apollo + Moonlight) | la note juega lo pesado de la PC sin tenerlo instalado | una sesión y una partida para medir la demora |

**Lo que todavía es prueba, no promesa**: que la PC dibuje un juego de pantalla dividida y mande una mitad a
la note. Es el spike de la fase 3.

## Lo que pide tu mano

- **Las cuentas sin conexión de Prism** (arriba): sin eso Minecraft no abre en la note.
- **Jugar y decir si van**: los Sega en red con el arreglo nuevo, y Minecraft con Kevin en el server de la tienda.
- **Mirar la carpeta y decir si te gusta así**: se cambia en un rato y se rearma solo.
- **El sí al concepto** de la biblioteca y a sus requisitos, que es lo que cierra la fase 0.
