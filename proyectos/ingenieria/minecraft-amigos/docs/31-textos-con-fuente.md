# Los textos de los globitos, contra su fuente

**2026-12-24, y el 26 los de shaders y texturas.** Los textos de `web/opciones.json` se escribieron de memoria. Acá va cada afirmación comprobada (`docs/30` §6). **Hechos: los de Mundo y Estilo que afirman algo del juego.** Sin comprobar contra una fuente: los consejos de gusto (qué conviene, qué marea) y cuánto pesa cada opción en cada compu.
Fuente: el código de Minecraft 1.21.1 que trae NeoForge 21.1.267, leído con `javap -c -p`, y sus tablas de botín.

| Opción | Qué afirma | Dónde se lee | Veredicto |
|---|---|---|---|
| Los creepers no rompen (`mobGriefing`) | los aldeanos dejan de cosechar y de juntar comida; los endermen no se llevan bloques | `HarvestFarmland`, `Mob` (juntar cosas del piso) y `EndermanTakeBlockGoal` preguntan `EventHooks.canEntityGrief` | bien |
| Para pasar la noche (`playersSleepingPercentage`) | cuenta sólo a los del mundo de siempre | `ServerLevel.updateSleepingPlayerList` pasa a `SleepStatus.update` los jugadores de esa dimensión | bien |
| El fuego no se propaga (`doFireTick`) | no pasa de un bloque a otro, la lava no prende, y el prendido no se apaga solo | `FireBlock.tick` sale entero si está en no (ni avanza ni envejece); `LavaFluid.randomTick` también la mira | bien |
| Lluvia y tormentas (`doWeatherCycle`) | la lluvia deja de regar los cultivos | `FarmBlock.randomTick` mira `isRainingAt`; en No, la app además despeja | bien |
| Sin saqueos ni patrullas (`disableRaids`, `doPatrolSpawning`) | no hay saqueos ni patrullas | `Raids` y `PatrolSpawner` miran cada una la suya | bien |
| Sin fantasmas (`doInsomnia`) | tres noches sin dormir | `PhantomSpawner`: 72000 ticks | bien |
| Sin fantasmas (`doInsomnia`) | «sin ellos no hay membranas» | `gameplay/cat_morning_gift.json` también las da | **mal**, corregido: quedan las que regala el gato |
| Dificultad | en Fácil el hambre no mata, en Normal deja medio corazón, en Difícil mata | `FoodData.tick`: corta en 10 de vida, en 1, y sin corte | bien |
| Dificultad | en Difícil los zombis rompen puertas | `Zombie`: pide `Difficulty.HARD` | bien |
| Modo | al entrar quedan en ese modo | `reglas.py` pone `force-gamemode=true` y se lo manda a los que están adentro | bien |
| Si le pegás a uno (`universalAnger`) | abejas, lobos, endermen y cerdos zombi | los cuatro son `NeutralMob`, que mira la regla | bien |
| Partículas, «Menos» | «se ven más o menos la mitad» | `LevelRenderer.calculateParticleLevel`: saca una de cada tres | **mal**, corregido: dos de cada tres |
| Gráficos | «las hojas, la lluvia y las sombras» | `EntityRenderDispatcher` mira `entityShadows`, no los gráficos | **mal**, corregido: hojas, lluvia y nieve |
| Memoria del server | en la PC, 6 como mucho | `ram_max_gb` del `casa.json` de la PC | bien |

## Shaders y texturas (2026-12-26)

Fuente: la página de cada autor en Modrinth, buscada por el SHA-1 del archivo que tenemos (no por el nombre), y lo que hay adentro del `.zip`. **Liviano, Medio y Pesado** salen de lo que
declara el autor: Liviano, para compus flojas (`potato`) antes que nada; Pesado, dice `high` y no `potato`; Medio, el resto. Cuántos cuadros da cada uno, sin medir.

| Opción | Qué afirmaba | Qué dice el autor | Veredicto |
|---|---|---|---|
| MakeUp Ultra Fast | sombras, agua y luces, hecho para andar rápido | «best quality / performance ratio»; todo se puede apagar | bien |
| Complementary Reimagined | «respeta los colores y los bloques» | conserva los elementos visuales de Minecraft; no habla de colores | corregido: «sin dejar de parecer Minecraft» |
| Complementary Unbound | más realista; «cambia los colores más que el otro» | más realista; se diferencian sólo en los ajustes de fábrica | la segunda mitad, corregida |
| BSL | «luces cálidas, como de película»; «de noche queda oscuro» | «bright, colorful, and distinct» | **mal**, corregido: no había fuente para ninguna de las dos |
| Bliss | «nubes y niebla, muy natural» | «fantasy styled», con escenas que varían | **mal**, corregido: es de fantasía |
| Photon | «cielos enormes, el más lindo para fotos» | cielo, luces y agua nuevos, y un cielo distinto cada día | corregido: se sacó la opinión |
| Hojas tupidas | «los árboles quedan redondos» | las hojas, más tupidas; los redondos son otro pack suyo. Trae las de Oh The Biomes We've Gone | **mal**, corregido |
| Animaciones nuevas | «parpadean, mueven las cejas» | animales y monstruos de Minecraft con más movimiento, «like the trailers» | corregido: no lo dice |
| Animaciones nuevas: agregados | va con la otra | se carga **arriba** de «Animaciones nuevas» | el texto, bien. **El programa las ponía al revés**: corregido (`probar_ajustes.py`, A8) |
| Cultivos lindos | trigo, papas y zanahorias con forma de planta | sí, con variaciones, y los de Farmer's Delight | completado |
| Fuego bajito | las llamas no tapan la pantalla | sí | bien |
| Minerales con brillo | un borde que brilla | sí, pero pide Continuity y, en NeoForge, Connector | bien: los dos están en todos los mundos (`continuity-3.0.0`, `connector-2.0.0`) |
