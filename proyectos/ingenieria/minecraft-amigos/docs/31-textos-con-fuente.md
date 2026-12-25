# Los textos de los globitos, contra su fuente

**2026-12-24.** Los textos de `web/opciones.json` se escribieron de memoria. Acá va cada afirmación comprobada (`docs/30` §6). **Hechos: los seis que dicen que algo se pierde o deja de andar.** Faltan los demás.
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
