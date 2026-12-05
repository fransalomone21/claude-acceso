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
