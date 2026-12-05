# Terror en Apretundo (pedido de Fran para Joaqui, 2026-12-05)

Pedido (textual, docs/16 §9): mods de terror que no rompan el juego, elegidos por la sesión, para que Joaqui juegue
Apretundo en la PC. Sustos y ambiente, sin gore explícito, 1.21.1 NeoForge, fluido. Cumple L1-05, L1-06, L1-38, L1-49.

## Búsqueda (2026-12-05)

- **Modrinth** (API, `versions:1.21.1` + `categories:neoforge`, 14 consultas: horror, scary, creepy, jumpscare, paranormal,
  fear, terror, spooky, haunted, creature, stalker, entity, herobrine, ambience) y la versión de cada candidato.
- **CurseForge** (API, gameId 432, 1.21.1, NeoForge, 6 consultas: horror, scary, creepy, jumpscare, fear, haunted): los mods
  de terror que están ahí con versión 1.21.1 NeoForge son los mismos que en Modrinth (whispering-spirits, server-side-horror,
  spooky-doors, arphex, obsessed). Nada nuevo que Modrinth no tenga; los saltos de susto sueltos son datapacks de un solo gag.
- **Web**: no se abrió aparte; las dos tiendas cubren lo que existe para 1.21.1 NeoForge.

## Los que entran (8; el resto del sistema ya trae GeckoLib por Mowzie's Mobs y Cataclysm)

| Mod (slug) | Descargas | Peso | Lado | Qué hace | Por qué entra |
|---|---|---|---|---|---|
| server-side-horror | 309 K | 388 KB | server (pide Deimos) | ambiente de terror configurable, todo en el server | no pide nada en el cliente: no pesa en el FPS |
| haunted-sounds | 17 K | 21 KB | los dos | ruidos que parecen venir del entorno | el más liviano; sólo sonido |
| midnight-nightmares | 150 K | 115 KB | los dos | angustia al dormir en la cama | sin entidades ni render nuevo |
| spooky-doors | 230 K | 143 KB | los dos | las puertas chirrían como en un juego de terror | sólo sonido y animación de puertas |
| the-knocker | 2,77 M | 970 KB | los dos | un acechador humano que te sigue y puede visitarte cuando dormís | el más jugado; un solo bicho |
| whispering-spirits | 1,04 M | 1,9 MB | los dos | espíritus atmosféricos para un pack de terror | ambiente, no combate |
| face-of-horror | 190 K | 4,4 MB | los dos | una cara que te mira desde la sombra | susto por sugerencia |
| the-boiled-one-reimagined | 665 K | 4,8 MB | los dos | el Hervido, entidad de terror | uno solo, con GeckoLib que el pack ya trae |

## Los que se descartaron

| Mod | Por qué no |
|---|---|
| arphex | arañas realistas «que dan fobia» y jefes: más pesado y más duro que un susto |
| no_moon | «arrastra el mundo al caos»: cambia el mundo de forma que no se deshace sacándolo |
| grim-and-bleak | dimensión entera: un riesgo más de estructura en un mundo que ya tiene seis dimensiones |
| cave-dweller-reevolved | pide dos dependencias más y se parece al Knocker |
| obsessed, ravenous, hollowsteve, cryptid | otro acechador / jefe: con el Knocker alcanza, y cada bicho suma carga |
| horror-messages, haunted-chat | mandan mensajes por el chat cada tanto: molesta más que asusta |
| zoniex | muertos vivientes; Apretundo ya trae los suyos |

## Cómo se mide que no rompen

1. **Cartas**: `terror-ambiente` y `terror-criaturas` (familia nueva «Terror y sustos»); `verificar_cartas.py` en verde (98).
2. **Prueba 1** (`probar_sin_publicar.py cartas:terror-ambiente,terror-criaturas`): las dos cartas solas arrancan en el server de prueba.
3. **Prueba 2** (`probar_sin_publicar.py combo:todo`): todo Apretundo con las dos cartas arranca. Lo publicado no cambia.
4. **Publicar** (`armar.py --mundo apretundo --combo todo`): barreras 1 a 4 (jars, choques, server y cliente) y respaldo del
   mundo antes (L1-38).
5. **Sin medir todavía**: el FPS en la PC (el banco de la noche lo mide cuando Joaqui no juegue; la meta es 60 o más).
   Los dos mods con más archivo pesan menos de 5 MB cada uno y no traen shaders ni mundo nuevo.

Respaldo del mundo antes de tocar: `MinecraftServer\tienda\respaldos\apretundo\20261205-151823` (la lista y el mundo).

## Segunda tanda: bichos hostiles manejables (pedido de Fran, 2026-12-05)

Textual: «fijate de agregar mas mods de terror que tengan mobs hostiles pero que sean manejables, nada absurdo, asi vamos
sacando y poniendo con joaqui». Cada mod va en **su propia carta** (familia «Terror y sustos», sub «Bichos hostiles») para
prenderlo y apagarlo. Fuente: Modrinth (API, 1.21.1 + NeoForge, 16 consultas: slenderman, siren head, scp, weeping
angel, skinwalker, wendigo, ghost, werewolf, zombie variants, undead mobs, creepy mobs, monster mobs, scary mobs,
phantom, demon, nightmare creatures) y la página de cada candidato; CurseForge no sumó nada que Modrinth no tenga.

| Mod | Descargas | Peso | Qué agrega | Veredicto |
|---|---|---|---|---|
| rottencreatures | 4,08 M | 2,5 MB | zombis de muchas clases (pide Platform) | **entra** (`terror-zombis`): sólo bichos, se sacan sin tocar el mundo |
| obsessed | 1,30 M | 3,4 MB | un acechador que se vuelve más agresivo con cada encuentro (GeckoLib, que el pack ya trae) | **entra** (`terror-obsessed`): sólo bichos; si molesta, se apaga |
| flower-mimics | 242 K | 88 KB | de noche una flor se vuelve monstruo con nombre y cae un rayo; sólo en el server | **entra** (`terror-flores`): un solo bicho, liviano |
| weeping-angels | 1,67 M | 2,9 MB | el ángel que te toca te manda a un lugar al azar de una dimensión al azar, incluidas las de otros mods | **no**: con Aether, Undergarden, Nullscape y el espacio te puede dejar sin aire o varado (absurdo) |
| the-skinwalker-hunt | 25 K | 0,9 MB | un bicho que copia a otros y caza al jugador | **no**: su página dice que rompe bloques |
| zoniex | 94 K | 0,9 MB | no muertos con mecánicas propias | **no**: trae jefe y sangre |
| cave-dweller-reevolved | 62 K | 2 MB | el Cave Dweller | **no**: pide dos dependencias más y se parece al Knocker (ya está) |
| zombie-variants, luminous-monsters | 374 K / 126 K | — | más variantes de zombi | **no**: con Rotten Creatures y el «Luminous» del pack, zombis de más |

Ninguno de los tres agrega bloques ni estructuras (según sus páginas): se pueden sacar sin romper el mundo.
