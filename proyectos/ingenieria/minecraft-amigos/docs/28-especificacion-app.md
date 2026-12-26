# La app, cerrada: cada pestaña, cada opción, sus valores, quién la ve y desde cuándo vale

**2026-12-24, 16:40.** Fran: «asegurate de que las opciones de la app sean coherentes […] intuitiva y tenga muchas opciones de configuracion» y
después «Reduci la ambiguedad». Es la especificación contra la que se fabrica; los pedidos textuales y lo que eligió están en
[`26-todo-en-el-programa.md`](26-todo-en-el-programa.md). Lo que acá no está, no se fabrica: se anota al final y se le propone.
**Corregida el 24/12 a las 17** con lo que ya resolvieron otros: [`29-investigacion-app.md`](29-investigacion-app.md) §5 dice qué cambió y por qué.

## 1. Las diez reglas que valen en toda la app

1. **Un solo mundo elegido.** Arriba de todo, en las cinco pestañas: `[Mundo ▾] [Quién juega ▾]`. Cambiarlo cambia todas. Ninguna página tiene
   otro selector. El último renglón del selector es «+ Mundo nuevo…».
2. **Quién manda.** Los dueños están en `casa.json` (`"duenios": ["fran"]`). Si «Quién juega» es un dueño, se ve todo; si no, la app simple (§7).
   Lo hace cumplir la Casa: un pedido que cambia mods, reglas, respaldos o mundos sin un dueño en `quien` contesta 403 con el motivo. No es una
   clave: el que ponga una cuenta «fran» entra como Fran.
3. **Cada sección dice a quién le cambia algo:** «Para todos», «Sólo vos, en esta compu» o «Esta compu».
4. **Cada opción dice desde cuándo vale:** «ya», «al prender el server» o «al abrir el juego».
5. **Dos maneras de aplicar y ninguna más.** Los valores se guardan juntos con «Guardar» (abajo, con «Deshacer»). Las acciones (Sacar, Volver a
   éste, Prender…) son un botón y pasan en el momento. La barra de «Guardar» aparece sólo si tocaste algo, y lo sin guardar no se pierde al cambiar de
   pestaña. Piden confirmación sólo las que hacen perder algo o echan a alguien: volver a un respaldo,
   sacar a un jugador, apartar un mundo y apagar con gente adentro.
6. **Lo que no se sabe dice «no se sabe».** Nunca un 0, nunca un hueco.
7. **Lo que ahora no se puede queda a la vista, apagado y con el porqué al lado** («cerrá el juego», «hace falta la notebook prendida»).
8. **Criollo y con acentos.** No van: «la Casa» (→ «la notebook» o «la PC»), «confirmar y publicar» (→ «Probar y poner en el mundo»), «combo» (→
   «combinación»), «instancia» (→ «tu juego»), «publicado», «pack», «testigo». «Prism» aparece una sola vez, en Máquinas › Cuentas. Las
   distancias se dicen en bloques (1 pedazo = 16).
9. **Todo se explica solo al pasarle el mouse** (Fran: «cuando pise una opcion con el mouse debe haber una breve descripcion de que hace eso y algo
   importante a tener en cuenta»). Cada opción, botón, barra y valor abre un globito con dos renglones: **Qué hace** (una frase) y **Tené en cuenta**
   (lo único importante: qué se pierde, qué pide, con qué se cruza). También con el teclado, y en Jugar. El texto vive al lado de la opción, en el mismo
   dato que la dibuja, y una prueba da error si a alguna le falta uno de los dos. **Primero se usa lo ya escrito:** el juego trae en castellano el nombre y
   la descripción de sus reglas y opciones (`es_ar`), y los mods, los de las suyas; a mano va sólo lo que falta o no se entiende. Al pie, chico, el
   nombre oficial («En Minecraft: Regenerar salud»), para reconocerla en el juego. **Lo que hace perder algo o echa a alguien no va sólo en el
   globito:** se ve siempre, al lado del botón y en la confirmación. El globito sale también con el teclado, se va con Escape, no tapa lo que
   explica y se le puede poner el mouse encima.
10. **Lo que ayuda se marca, y se separa lo regalado de lo ganado.** Fran: «no quiero mas cosas que ayuden o hagan facil la experiencia» y, por el
    encantamiento de las vetas, «me parece bien porque te lo tenes que ganar, esa idea me gusta». Todo mod o regla que facilita lleva **«Lo hace más fácil»** y
    al lado **«desde el primer día»** o **«te lo ganás»** (`datos/ayudas.json`, mod por mod). Nada que ayude desde el primer día se recomienda ni viene
    prendido. En Mundo › Cómo es, un renglón cuenta cuáles hay puestas; en Mods, un filtro las muestra juntas.

**La ventana** tiene un solo tamaño para las cinco pestañas: 1040×700, agrandable, mínimo 900×600, y entra siempre en la pantalla.

## 2. Jugar

A la izquierda, lo de siempre, hecho por el programa (tiene que andar aunque no haya página): estado del server, «Prender server» / «Apagar
server», **Memoria de tu juego** (Liviano, Normal, A fondo, con los GB), **JUGAR**, y el renglón de «esta compu está al día». A la derecha, una
página: la cara animada del mundo, quién está adentro, **Novedades** (§6) y «Invitar». **«Avanzado» desaparece:** cada cosa va a su pestaña.

## 3. Mundo — «Para todos»

Un índice fijo a la izquierda con las secciones y **una sección por vez**: diez en fila no se recorren.

| Sección | Opción | Valores (en negrita, el de hoy en conejito) | Vale |
|---|---|---|---|
| **Cómo es** | nueve barras | tocar una abre qué mide, qué la sube y qué la baja; no se editan | — |
| **Cómo se juega** | Dificultad | Pacífico · **Fácil** · Normal · Difícil | ya |
| | Modo | **Supervivencia** · Creativo · Aventura | ya |
| | Para pasar la noche | No se saltea · **Todos en la cama** · La mitad · Uno solo (`playersSleepingPercentage` 101, 100, 50, 1) | ya |
| | Lluvia y tormentas | **Sí** · No (`doWeatherCycle`, y despeja) | ya |
| | Pegarse entre ustedes | **Sí** · No (`pvp`) | al prender |
| | Al morir | no se elige: tus cosas quedan en una tumba (mod You're in Grave Danger). Fran: «con lo de la tumba es mas que suficiente» | — |
| **Lo hace más difícil** (apagado) | La vida no se recupera sola | **No** · Sí (`naturalRegeneration`) | ya |
| | Si le pegás a uno, se enojan todos | **No** · Sí (`universalAnger`) | ya |
| **Lo hace más fácil** (cerrado, todo apagado, con la cuenta de cuántas hay prendidas) | Los creepers no rompen | **No** · Sí (`mobGriefing`; en Sí, los aldeanos dejan de cosechar) | ya |
| | Siempre de día | **No** · Sí (`doDaylightCycle`, y pone la mañana) | ya |
| | Sin daño por caída | **No** · Sí (`fallDamage`) | ya |
| | Sin fantasmas por no dormir | **No** · Sí (`doInsomnia`) | ya |
| | Sin saqueos ni patrullas | **No** · Sí (`disableRaids`, `doPatrolSpawning`) | ya |
| | El fuego no se propaga | **No** · Sí (`doFireTick`) | ya |
| **Monstruos de los mods** | uno por renglón | **Sí** · No. La lista sale sola: las reglas verdadero/falso del mundo que no son de Minecraft (en conejito, las de Born in Chaos). El nombre, del mod; si no trae, el de la regla | ya |
| **El server** | Cuántos entran | 1 a 30 (**8**) | al prender |
| | Hasta dónde manda el mapa | 64 a 256 bloques (**160**); más de 192 avisa que puede trabarse al explorar | al prender |
| | Hasta dónde se mueven los bichos | 64 a 192 bloques (**96**) (`simulation-distance`) | al prender |
| | Memoria del server | 4 GB hasta lo que aguante la máquina (**8**; en la PC, 6), con lo libre a la vista | al prender |
| **Guía** | Cómo se entra a cada lugar | un renglón por dimensión de ese mundo (§5) | — |
| | Qué material sigue | la línea de progreso de ese mundo (§5) | — |
| **Jugadores** | por jugador | adentro o afuera · «Puede usar comandos» Sí/**No** · «Sacar» · un aviso para los de adentro · «Invitar» | ya |
| **Respaldos** | «Guardar ahora» | con nombre, hasta 40 letras. Los guardados a mano no se borran solos; de los diarios quedan 7 | ya |
| | la lista | fecha, motivo («Antes de cambiar mods», «Del día», «Guardado por vos: …», «La otra versión») y tamaño; «Volver a éste» con el server apagado. Lo de ahora se aparta, no se borra | ya |
| **Diario** | por jugador | horas, muertes, bichos vencidos, distancia y logros, leídos de `stats/` y `advancements/` del mundo; con la fecha de la última vez | — |
| **Álbum** | fotos | grilla con quién y cuándo (§6) | — |
| **Este mundo** | Nombre y cara | hasta 30 letras; caras: conejitos, gatito, Vegeta, espacio, castillo, granja | ya |
| | Dónde se puede abrir | sólo la notebook · **la notebook o la PC** | al prender |
| | «Apartar este mundo» | sale de la lista; los archivos quedan | ya |

Con el server apagado, lo que dice «ya» se anota en la entrada del mundo y se aplica solo al prender; la página lo dice. Las reglas de juego se
leen de `level.dat` con el server apagado y se le preguntan por la consola con el server prendido.

## 4. Mods y Estilo

**Mods — «Para todos».** Tres filtros: «En este mundo», «Todos», «Para probar». Un buscador: si no lo encuentra acá, ofrece «Buscar en Modrinth»
(sólo 1.21.1 con NeoForge, hasta 10 resultados). Un mod de «Para probar» o de Modrinth se suma con «Traer»: baja el archivo exacto, arma su ficha y
queda como uno más; **no entra a ningún mundo hasta «Probar y poner en el mundo»**. Por carta: ícono, nombre, dos renglones, los «ojo» y «Sumar» o
«Sacar» (si otro mod de ese mundo lo necesita, lo dice antes); «Ver ficha» abre fotos, en qué impacta, cómo se empieza, qué barras mueve, con qué choca y qué pasa si después lo sacás. A la derecha, el
carrito: las barras con la marca de dónde estaban antes, los «ojo» juntos y el botón. Las combinaciones van en un desplegable cerrado arriba.
**La perilla «Qué tan peligroso»** (26/12, L1-43): Tranqui · Justo · Bravo · Muy bravo. Cada escalón es una lista de jefes y monstruos (`dificultad`, en `datos/curado.json`); tocarlo cambia ésos en el
carrito y deja lo demás. Justo son los que esperan en su lugar, leído en el archivo de cada mod. **Ocho combinaciones**, cada una con qué es, qué no tiene y su balance; al pasarle el mouse a una,
las barras muestran la suya.

**Estilo — «Sólo vos, en esta compu, para este mundo».** Vale al abrir el juego; con el juego abierto se mira y no se guarda.

| Grupo | Opciones y valores |
|---|---|
| Perfil | Fluido · Equilibrado · Lindo · Para fotos. Tocar uno pone los valores de abajo a la vista; cambiar uno a mano lo deja en «A tu gusto» |
| Gráficos | Distancia que ves, 32 a 512 bloques, con la marca del server: «el server manda 160: más no se nota» · Cuadros por segundo: **Como el monitor** (`enableVsync`), 60, 90, 120, 144, Sin tope · Gráficos: Rápidos, Lindos · Nubes: No, Planas, Con volumen · Partículas: Todas, Menos, Mínimas · Campo de visión, 60 a 110 · Brillo · Pantalla completa · Tamaño de los menús |
| Más detalles (cerrado) | Sombras de los bichos · Mezcla de colores entre biomas · Distancia a la que se ven los bichos · Cámara que se mueve al caminar |
| Shader | Ninguno o uno de los del mundo, con dos renglones y su peso: Liviano, Medio, Pesado |
| Texturas | tildes, con dos renglones cada una |
| Sonido | General · Música · Monstruos · Animales · Ambiente · Clima · Subtítulos de los sonidos |
| Manejo | Sensibilidad del mouse · Saltar solo los bloques · Agacharse y Correr: mantener apretado o tocar una vez |
| Idioma y skin | Castellano (Argentina), Castellano (España), Inglés · «Sumar una skin…» |

| Perfil | Distancia | Cuadros | Gráficos | Nubes | Partículas | Sombras | Mezcla | Bichos | Shader |
|---|---|---|---|---|---|---|---|---|---|
| Fluido | 128 | 60 | Rápidos | No | Mínimas | No | 0 | 75 % | ninguno |
| Equilibrado | 160 | como el monitor | Lindos | Planas | Menos | Sí | 2 | 100 % | ninguno |
| Lindo | 192 | como el monitor | Lindos | Con volumen | Todas | Sí | 2 | 100 % | Complementary Reimagined |
| Para fotos | 256 | como el monitor | Lindos | Con volumen | Todas | Sí | 5 | 150 % | Photon |

**Los shaders y las texturas son los mismos en todas las compus** (Fran: «todos deberian tenerlas en sus maquinas y poder elegir en la app cuales usar»). No
hay «compartir»: salen de una sola carpeta (`MinecraftServer\tienda\estilos`, hecho el 24/12), llegan solos y ninguno viene prendido. El dueño suma o saca desde
acá con «Sumar un shader o una textura…» y «Sacar de todas las compus». Una opción que en ese mundo no haría nada no se ofrece.

La distancia nunca pasa la del server. «Recomendado» sale de la placa: integrada (Iris, UHD, Radeon Graphics) → Fluido; RTX o RX → Lindo; otra → Equilibrado.
Al lado va «medido: N cuadros, fecha» si está en `datos/fps.json`; si no, «sin medir». Los dos shaders viajan con todo mundo vivo, sin prenderse. Los
mods de rendimiento (BadOptimizations, ScalableLux) ya van en todos los mundos: no son opción.

## 5. La ficha de un mod y la guía: no quedan viejas porque salen del archivo

`tienda/fichas.py` abre cada mod y guarda **hechos** en `datos/fichas.json`, por SHA-1. Cada hecho vale un número, sí, no o `null` («no se sabe»).
**Si el mod trae algo que el lector no entiende, el hecho es `null`, no 0** (medido: Naturalist guarda sus animales a su manera y daba 0).

- **Si un bicho ataca o no, no está en el archivo.** Lo dice la familia de la carta: «Jefes y enemigos» y «Terror» → monstruos; «Animales» → animales. En
  un mod sin carta, «bichos que aparecen solos: no se sabe si atacan», y cuenta como «Ojo».
- **En qué impacta** (uno, el primero que se cumple): Dimensión nueva · Cambia el terreno · Biomas nuevos · Monstruos sueltos · Animales · Lugares para
  encontrar · y si ninguno, la familia de la carta (muebles, comida, máquinas, cómo se ve).
- **Veredicto:**
  - **«Puede joder el mundo»**: choca con algo del mundo; pisa el terreno de Minecraft (`data/minecraft/worldgen`, `data/minecraft/dimension`) en un
    mundo ya empezado; o le falta una dependencia para esta versión.
  - **«Ojo»**: mete monstruos que aparecen solos; agrega biomas o lugares; pesa mucho; o algún hecho de éstos no se sabe.
  - **«Tranqui»**: nada de lo anterior.
- **¿Toca lo ya explorado?** Sí (bichos sueltos) · Sólo terreno sin explorar (biomas, lugares, minerales) · No toca el terreno.
- **Si lo sacás después:** «desaparecen sus N bloques y M objetos» · «no deja rastro».
- **¿Lo hace más fácil?** Qué facilita, y si es «desde el primer día» o «te lo ganás» y cómo (`aspectos.ayudas`).
- **Compatibilidad:** «Sin probar en este mundo» hasta que pasa la prueba de server y de juego; después, «Probado con todo lo de este mundo» y la fecha.

**Los textos a mano** (`datos/guia.json`: cómo se entra, cómo se empieza, dónde está) tienen hasta 240 letras y su fuente. Nombran las cosas por su
id —`{ad_astra:launch_pad}`— y la página pone el nombre que se ve en el juego. **Se marcan «a revisar» solos** cuando un id ya no existe en el mod o
cambió su receta; un cambio de versión solo no los marca. Obligatorio: todas las dimensiones de los mundos vivos; la lista la da el lector, no la memoria.

**La línea de progreso** se arma con los mods de ese mundo: Piedra → Hierro → Diamante → Netherite, y cada material nuevo va **un escalón arriba** de lo
que se mejora para hacerlo (receta de la mesa de herrería) o de la herramienta que hace falta para sacarlo (`needs_…_tool`). Cada escalón dice de qué
mod es y cómo se hace. Si no hay ninguna de las dos cosas, va aparte: «sin lugar claro». Cuánto pega o protege no está en el archivo: «no se sabe».

## 6. Lo que le da vida

| Idea | Exactamente |
|---|---|
| Novedades | cada cambio de mods deja qué se sumó y qué se sacó. En Jugar, «Nuevo desde tu última vez», con qué trae, dónde está y cómo se empieza. «Visto» es por jugador y por compu. Quedan los últimos 10 cambios |
| Aviso de que entraron | cartel de Windows «Male entró a Mundo conejito». Sólo con la app abierta (también minimizada), nunca por vos mismo ni con tu juego abierto. Se apaga en Máquinas; viene prendido |
| Invitar | les llega un cartel a los que tienen la app abierta; tocarlo los deja en Jugar con ese mundo. Se dice a quién le llegó y a quién no |
| Álbum | al cerrar el juego, si sacaste fotos (F2): «Sacaste 3 fotos: ¿las sumo al álbum?». Nunca se suben sin ese sí. Se guardan en la notebook; el dueño puede borrar |

## 7. Máquinas, y la app de los demás

**Máquinas.** *Esta compu:* cada chequeo con su luz, una frase y el botón que lo arregla; placa, memoria y disco libres; «Avisarme cuando entra
alguien»; «Cuentas (abre Prism)»; «Carpeta del juego». *Dónde se abre este mundo:* Automático · La notebook · La PC, dónde está ahora, «Pasarlo ahora» y
cómo está en Drive. *Las compus* (dueño): la última vez que se vio cada una, si tiene la app y los mods al día. *Preparar otra compu* (dueño): arma el
paquete y da la dirección para bajarlo. *En la PC, si falta:* «Que esta PC también abra los mundos» y «Conectar Drive».

**El que no es dueño ve:** Jugar, entero · Mundo, para leer (los valores como texto, sin controles ni Respaldos), con Invitar y sumar fotos · Mods, para
leer («En este mundo» y las fichas) · Estilo, entero · Máquinas, sólo «Esta compu» y dónde está el mundo.

## 8. Quién fabrica qué, y cuándo está hecho

| Pieza | Archivos (de a un dueño) | Hecho cuando |
|---|---|---|
| **A. Fichas** | `tienda/fichas.py`, `tienda/probar_fichas.py`, `tienda/datos/fichas.json`, `tienda/datos/guia.json` | las cartas de conejito y Apretundo tienen ficha; todas sus dimensiones, cómo se entra, con fuente; los sabotajes en rojo: formato desconocido (tiene que dar `null`), id que ya no existe, receta cambiada, mod que pisa el terreno |
| **B. La app** | `tienda/lanzador/Lanzador.cs`, `tienda/web/`, `tienda/tienda.py`, `reglas.py`, `mundos.py`, `operar.py`, `catalogar.py`, `docs/10-requisitos.md` | cada renglón de §2 a §7 hecho desde `Minecraft.exe`, con su prueba de efecto (el valor quedó en el archivo o en el server); foto de cada pestaña |

**A está hecha** (4f4aa848). Cómo se usa: la nota `pieza-a-fichas-para-la-app.md`, copiada al final de este documento.

**B empieza por investigar, no por dibujar** (Fran: «prioriza que las ideas de como se hace todo esten bien conceptualmente y de que las solcuiones sean las
mejores, investiga cosas que ya puedan estar resuletas, descricpiones etc.»): cómo lo resuelven los lanzadores (Modrinth, Prism, CurseForge, ATLauncher) y los
paneles de server (Aternos, Exaroton, Crafty, Pterodactyl), qué textos oficiales en castellano ya existen, y qué se copia. Queda en `docs/29-investigacion-app.md`
con fuentes y conclusión, y **corrige esta especificación** donde otro lo haya resuelto mejor.

**Lo que A le entrega a B:** `fichas.de_mundo(cartas)` devuelve `{"cartas": {id: ficha}, "dimensiones": [...], "linea": [...]}`, con los textos ya
armados y `revisar: true` donde corresponda. B no abre los mods ni calcula veredictos.

**Mientras se fabrica, la app de hoy sigue andando:** las páginas nuevas son archivos nuevos (`jugar.html`, `mundo.html`, `mods.html`, `estilo.html`,
`maquinas.html`); `index.html` y `ajustes.html` no se tocan hasta que el programa nuevo esté puesto. Orden de B: ventana, selector único y Mundo →
Estilo → Mods → Máquinas → §6. Foto a Fran de cada una, **sin frenar a esperar**.

**Afuera, a propósito:** probar en una copia y apagado solo (Fran no los eligió); medir los cuadros de cada perfil (abre el juego: se hace con él);
cuánto pega cada arma.

## 9. Cómo se usan las fichas (de la sesión que las hizo)

- `fichas.de_mundo(cartas, candidatas=(), mundo=None)`: `cartas` son las que el mundo **ya tiene**; las que se están por sumar van en `candidatas`: ahí
  «pisa el terreno» da «Puede joder el mundo», y en una puesta, «Ojo». Una candidata suma lo que arrastra. Puede tirar `armar.Bloqueado`.
- `fichas.de_archivo(ruta, cartas, nombre=, familia=, desc=)`: la ficha de un mod recién bajado, sin carta.
- **Ficha:** `veredicto` (`joder`, `ojo`, `tranqui`) y `veredicto_texto`, `motivos`, `impacto_texto`, `toca` y `toca_texto`, `si_lo_sacas`, `compatibilidad`, `probado`,
  `choca`, `trae`, `empieza` (null o `{texto, fuente, revisar, por_que}`), `reglas` (`{id, nombre}`), `mb`, `ya_esta`, `mods`, `hechos` (`null` es «no se sabe»).
- **Dimensión:** `id, nombre, mod, slug, orden, texto, fuente, revisar, por_que`. **Línea:** `{nivel, nombre, de, materiales: [{id, nombre, mod, slug, piezas, que_da, como,
  cuanto, revisar}]}`; `nivel: null` es «sin lugar claro».
- `datos/fichas.json` se rehace solo cuando aparece un mod; se commitea.
