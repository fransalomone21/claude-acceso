# Handoff — minecraft-amigos

**Escrito el:** 2026-12-26 01:40 · **Fase al cerrar:** 3 (Minecraft Casa), NASA Phase C. **El primer bloque manda sobre los de abajo.**

## 2026-12-26 01:40: LA PC AL DÍA Y LO APROBADO, HECHO. QUEDA LA PRUEBA DE FRAN Y MALE (manda sobre los de abajo)

- **Entrar:** `.\cascada.ps1 minecraft-amigos -Necesidad diseno`; el estado, en `ESTADO_ACTUAL.md` (el primer bloque alcanza). NO leer enteros `Lanzador.cs`, `relevo.py` ni `fichas.py`. Un solo hilo.
- **Publicado:** `480E4910F2`, versión 202612260434, en la note y en la PC. Volver atrás: compilar el código de `eb99e6dd` (probado, U7); el `.exe` de antes, en `MinecraftServer\lanzador\publicados`.
- **Falta, y es de Fran:** (1) el sí a los requisitos v0.7; (2) en la BIOS de la PC, que se prenda sola al volver la luz; (3) la prueba que cierra la fase
  (`docs/30` §8): él solo crea un mundo, le suma un mod y entran los dos.
- **2026-12-26 20:25: conejito está en la notebook de Male hasta el 2027-01-09** («Prender conejito», `paquete/server-suelto/`; el primer bloque de `ESTADO_ACTUAL.md`). El testigo en Drive dice `male` (pase 28): la note y la PC se niegan a prenderlo, a propósito.
- **Al volver Fran (2027-01-09), traer el mundo de Male:** (1) su server apagado con ENTER; (2) respaldo de `server-conejito\mundo-granja-bichos` de la note; (3) copiar encima el `mundo-granja-bichos` de la carpeta `conejito-server` de ella, y comparar por SHA-1;
  (4) con el candado puesto, `relevo.escribir("conejito", 29, "note", turno)` y `nube.anotar("conejito", 29, "note", turno, huella)`: la Casa lo sube sola a Drive; (5) prenderlo una vez y mirar que esté lo que ella jugó; (6) recién ahí, sacar su copia, con su sí.
- **2026-12-26 18:40: la PC cuida que conejito quede prendido** (`tienda/siempre.py`, el segundo bloque de `ESTADO_ACTUAL.md`); desde las 20:16 está apagado por el programa y no se levanta solo.
  Falta medir en la PC de verdad la caída, la copia del día en Drive y el reinicio; correr `probar_relevo.py` entero; y escribir el requisito (que un mundo quede prendido sin una persona) en la v0.7: hoy no lo tiene.
- **2026-12-26 17:45:** conejito tiene cinco cartas nuevas de conejos y ternura (el primer bloque de `ESTADO_ACTUAL.md`); la notebook de Male se actualizó sola y quedó al día. Falta que Fran diga si alguna sobra.
- **Falta, y es de la sesión:** armar un mundo con el cable de internet sacado (L1-33); el paquete en una compu nueva (L1-32).
- **Para qué requisito hay prueba y para cuál no:** `python matriz-verificacion.py ver minecraft-amigos`. Se anota ahí cada vez que se mide uno: el 25/12 el HANDOFF decía «falta poco» y había seis sin fabricar.
- **Se pueden borrar, con el sí de Fran:** los dos mundos de prueba `prueba-de-la-app` y `prueba-dos` (`tienda\apartados` y `respaldos`).

## 2026-12-25 00:30: LA APP NUEVA, ENTERA Y EN USO. FALTA POCO

- **Entrar:** `.\cascada.ps1 minecraft-amigos -Necesidad diseno`; `docs/30-reparto-app.md`. NO leer enteros `Lanzador.cs`, `relevo.py` ni `fichas.py`. Un solo hilo.
- **Publicado:** `EE2596447B`, versión 202612250256, código `eb99e6dd`. Lo de después (Mods, el mapa, los textos) son páginas y Casa: no pidió otro programa. Volver atrás el programa: compilar de nuevo el código de `a5b26ca3` (probado, U7).
- **Falta, en orden:** (1) El sí de Fran a los requisitos v0.7 (`docs/10`, borrador: 0 VIOLA), y decidir L1-43, la perilla de dificultad de cuatro escalones, que nunca se fabricó. (2) Que la Casa de la PC tome el código nuevo: lo hace sola cuando conejito se apague ahí; el
  cuidador arreglado vale desde su próximo arranque. (3) Mirar el primer dibujo del mapa en la Casa de verdad: arranca solo con todo server apagado, el juego cerrado y la note enchufada. (4) `celu.html` desde un celular de verdad (mirada en el navegador a ese tamaño: anda; la dirección está en Máquinas, «Dónde se abre»), la app en la notebook de Male y en la PC. (5) Los textos de shaders y texturas (`docs/31`).
- **De Fran y Male:** la prueba que cierra la fase (`docs/30` §8). El clic de administrador en la PC (`herramientas/pc-siempre-prendida.ps1 -Aplicar`).
- **Quedaron apartados** dos mundos de prueba míos, `prueba-de-la-app` y `prueba-dos`, en `MinecraftServer\tienda\apartados` y `respaldos`: se pueden borrar.

## 2026-12-24 22:15: FALTA PUBLICAR LA PRIMERA ETAPA (manda sobre los de abajo)

Manda `docs/30-reparto-app.md` (§7 es cómo se publica). Fran no contesta y no se le pregunta. Contratos de §3 y Máquinas (§4): **hechos y probados, sin publicar** (58594cb2, e00f86f8).
- **Abierta:** la sesión `mc-vida` (V). Navidad ya está subida (537136e7) y se ve en la ventana; sigue con el celular, qué hacemos hoy, notitas, semana, mes y mapa.
- **T (textos con fuente) no se abrió:** el control automático frenó esa sesión. No se insiste: la hace quien coordina, después de la primera etapa (§6).
- **Lo que falta para la primera etapa, en orden:** (1) `web/mods.html` provisoria: al dueño lo lleva a `index.html` con su `?mundo=…&quien=…&dentro=1` (que `nuevo` llegue), al otro le muestra la lista sin botones; `ajustes.html` lleva
  a `mundo.html`. (2) `index.html` manda `quien` en `/api/armar`; `operar.py` también; recién ahí `/api/armar` y `/api/mundos/<id>/volver`, `/reglas` y `/estilo` piden dueño (`app.exigir_duenio`), con su caso. (3) `datos/contrato.json` con los campos
  nuevos. (4) Textos viejos en las pruebas: `probar_semaforo.py` y `probar_previo.py` (caso D) buscan los de antes del semáforo, y `probar_jugar.py` busca «no prendio». (5) `probar_relevo.py` entera (34 min, en segundo plano). (6) Vuelta atrás probada, publicar, reiniciar la Casa de la note, mirar el instalado.
- **Toda prueba va por `python tienda/turno.py python tienda/…`**. `probar_maquinas.py` incluye la ventana nueva contra la Casa vieja de la PC: anda. En la copia de prueba, «Falta Java 21» es de la copia.

## 2026-12-24 22:05: LA APP NUEVA SE REPARTE EN SESIONES (manda sobre los de abajo)

**Manda [`docs/30-reparto-app.md`](docs/30-reparto-app.md)**: el orden, los dueños de cada archivo, el diseño de lo que falta y las ideas que se hacen sin preguntar. La especificación, `docs/28`.
Fran, hoy: «no me consultes solo hace e informame asi no andamos frenando, despues vemos si sacamos o agregamos algo o cambiamos».

- **Miradas las tres pestañas en la ventana de verdad** (21:49, fran y male; retoques puestos): se ven bien. Las fotos le llegaron a Fran. Lo que se vio para corregir, en `docs/30` §3.
- **conejito sigue PRENDIDO EN LA PC**, sin nadie adentro a las 21:45. La Casa de la note se reinició a las 19:22 y ya corre el código nuevo; la de la PC, el de `a5b26ca3`.
- **Primero:** los contratos de `docs/30` §3 (podar `ESTADO_ACTUAL.md` es el primero). Después se abren las demás sesiones.

## 2026-12-24 18:00: RETOME DE LA APP NUEVA, SEGUNDO TRAMO

Cortado porque Fran salió («cuando llego al lugar que voy mas tarde lo retomamos»). **La app de Fran y Male es la de hoy: la nueva no está publicada.** Manda `docs/28`.

**conejito quedó PRENDIDO EN LA PC para que juegue Male** (pedido de Fran). Antes de publicar, reiniciar una Casa o apagar un server: `http://10.147.20.3:8765/api/mundos` (y
`127.0.0.1:8765`), que no haya nadie. **No reiniciar `mc-casa-pc` con el server prendido.**

**18:05, pendiente en la PC:** `herramientas/pc-siempre-prendida.ps1 -Aplicar` (que no se reinicie sola por Windows Update): Fran tiene que aceptar la ventana de
administrador. Sin argumentos mide; tiene que dar VERDE. Y su decisión: si el cuidador deja de apagar conejito a los 20 min vacío.

**Primer comando:** `python tienda/probar_app.py --servir` (en segundo plano: Casa de juguete en :8791) y, al lado,
`python -X utf8 tienda/capturar.py <salida.png> estilo`. `aplicar.py` YA se corrió: no se repite (`herramientas/app-nueva/` se puede borrar).

| Pieza | Cómo está |
|---|---|
| Aplicada en `tienda/` | sí. `opciones.py` verde, `probar_app.py` 26 de 26 ya en su lugar |
| `probar_relevo.py` con el `mundos.py` nuevo | **sin terminar**: lo corté yo al salir Fran. Los casos que llegaron a correr, todos bien; falta el azar con más semillas y toda la parte de Drive. Repetirla entera |
| Jugar, Mundo y Estilo | **miradas**: en el navegador (Mundo entera salvo Álbum) y en la ventana de verdad (Jugar, Estilo). Se ven bien |
| Retoques después de mirar | botones redondeados y desplegables del color del mundo en la ventana; «al prender el server» cuando está apagado; el globito ya no se mete abajo de la barra de la derecha; textos de Guía, Diario y Jugar. **Compilan; sin volver a mirarlos** |
| Foto a Fran | sin mandar: mandarla con los retoques puestos |
| Textos con fuente, Mods, Máquinas, los que no son dueños, publicar | sin empezar |

**`capturar.py` es nuevo:** la clase `Ventana` abre una copia del programa contra la Casa de juguete, con datos propios, y le da órdenes a la página (`v.ir("mundo")`, `v.js("...")`,
`v.seccion("shader")`, `v.foto(...)`). Con eso se prueba que cada cosa se hace **desde la ventana**. No toca la ventana de Fran.

**Lo que ya se vio y falta:**
- Los textos del semáforo (`Semaforo()` en `Lanzador.cs`) no tienen acentos y dicen «la Casa»: en Jugar se ven («falta el Java 21 de Prism: abri…»). Reescribirlos con su botón es
  Máquinas (L1-75); `probar_semaforo.py` y `probar_previo.py` buscan esos textos: cambian juntos.
- «Pasarlo ahora» y «Que esta PC también abra los mundos»: el código viejo está en `git show 009cfef5:proyectos/ingenieria/minecraft-amigos/tienda/lanzador/Lanzador.cs` (`Pasar`,
  `InstalarCasaPC`); Conectar Drive, en `paquete/conectar-drive-pc.ps1`.
- El orden que queda: mirar los retoques → foto → relevo entera → textos con fuente → Mods → Máquinas → no dueños → cierre (el detalle, en el bloque de abajo).

## 2026-12-24 17:25: RETOME DE LA APP NUEVA (pieza B)

Cortado por contexto (67 %). Manda `docs/28` (corregida a las 17 por `docs/29`). **Nada de esto está puesto: la app de Fran es la de hoy, intacta.**

**Primer comando** (ya se puede tocar `tienda/`; con la Casa desocupada): `python herramientas/app-nueva/aplicar.py`, después
`python tienda/opciones.py --textos` y `python tienda/probar_app.py`. `aplicar.py` pone todo de una vez en `tienda/` y corta sin escribir si algo cambió en el medio; no
publica ni reinicia la Casa. Los puertos de prueba están todos libres. **`aplicar.py` cambia `mundos.py`: después hay que repetir `probar_relevo.py`** (larga), nunca mientras se publica un mundo: con la
máquina cargada, rclone pasa los 90 s y da un rojo falso. Cuando ande, `herramientas/app-nueva/` se borra (sus archivos ya viven en `tienda/`).

| Pieza | Cómo está |
|---|---|
| `docs/29`, y la especificación corregida | hecho |
| Caras (6 mundos) e íconos (10 tipos), `web/caras.js` | vistos en foto y mandados a Fran; falta su opinión |
| Textos: `web/opciones.json` (43 opciones, 57 botones) y `web/juego_es.json` | `opciones.py` en verde: ninguno sin «Qué hace» ni «Tené en cuenta». **Que lo que afirman del juego sea cierto está sin medir**: escritos de memoria, salvo los oficiales |
| `web/casa.css`, `casa.js`, `mundo.html`, `estilo.html`, `jugar.html` | escritos, sin error de sintaxis. **Nunca abiertos en una ventana** |
| `app.py`, `reglas_mas.py`, cambios en `mundos.py`, `tienda.py`, `reglas.py` | **probados sobre una copia (17:26): `probar_app.py` 26 de 26, las 4 roturas en rojo por su motivo, `probar_reglas.py` en verde.** Con un server de mentira; con uno de verdad, sin medir. Usa :8791 y :25594 |
| La ventana (`ventana.py` sobre `Lanzador.cs`) | compila sobre una copia. **Nunca abierta** |
| `mods.html`, `maquinas.html` | sin empezar |

**Orden:** aplicar → `probar_app.py` una vez, ya en su lugar → `probar_app.py --servir` para mirar las páginas → foto de la ventana con `capturar.py` (acepta la pestaña; hay que
darle `/api/app/` al Casa de mentira) → commit de Mundo, Estilo y Jugar con foto a Fran → Mods → Máquinas → requisitos v0.7 → pruebas de cierre → publicar.

**Lo que hay que saber:**
- `ventana.py` saca de `Lanzador.cs` lo de «Avanzado». «Pasar el mundo» y «Que esta PC también abra los mundos» **se quedan sin botón hasta que exista `maquinas.html`**: su código
  está en git (`Pasar`, `InstalarCasaPC`) y vuelve como pedidos de `Atender`. No publicar antes.
- Mods: lo que se trae va a un archivo aparte (`datos/traidas.json`, sumado en `armar.cargar`), porque `curado.json` está escrito a mano. De los 49 candidatos, los de
  CurseForge necesitan la clave de `MinecraftServer\tienda\curseforge-clave.txt`. Las barras en vivo ya están (`contarBarras` en `casa.js`); falta la prueba que las compara con `aspectos.py`.
- **La Casa todavía no niega por las rutas viejas** (`/api/armar`, `/api/mundos/<id>/volver` y `/reglas`): las usa la app de hoy. Al publicar tienen que pedir dueño, y
  `operar.py` mandar `quien`. Sin eso, el 403 se saltea.
- `duenios` va en `casa.json` de la note y de la PC (sin él, vale «fran»). `datos/contrato.json` necesita los campos nuevos que lee el programa.
- **Sin construir:** volver de «la notebook o la PC» a «sólo la notebook» (el botón queda apagado y lo dice); quitar el testigo toca Drive y la otra Casa.
- `ayudas` es ahora sólo Waystones; `vetas`, `brujula-biomas` y `dormir` son cartas propias. Mapa, minimapa, luz en la mano y tumba no tienen carta y también cuentan en «Lo hace
  más fácil»: `app.comoes` ya los suma por el núcleo.
- La Casa de la PC corre `a5b26ca3`. Después de publicar la app, reiniciar su tarea `mc-casa-pc`: sin eso no tiene las pestañas nuevas. `aplicar.py` ya suma a `codigo()` todo
  `web/` y `datos/aspectos.json`; falta ver en la PC de verdad que alcance.
- Novedades sale de comparar las listas de los respaldos: no hay nota aparte que se desactualice.

## 2026-12-24 16:30: EN CURSO 

- **Hecho:** conejito en la PC de verdad con la note apagada (1513 de 1513 iguales); la copia vieja de Drive, borrada con el sí de Fran.
- **Hecho:** programa publicado, mods que facilitaban afuera, shaders y texturas para todos, hueco de Drive arreglado (detalle en `ESTADO_ACTUAL.md`, 17:15).
- **En curso:** la app nueva (pieza B de `docs/28`), en la sesión «Minecraft: la app nueva, linda y clara». Manda `docs/28`; lo investigado, en `docs/29`.
- **Falta de Fran y Male:** que Male abra el programa en su notebook y vea que se actualiza solo; y la prueba que cierra la fase: crear un mundo, sumarle un mod y entrar los dos
  con un doble clic, sin la sesión.
- **Suelto:** reiniciar la Casa de la PC (tarea `mc-casa-pc`) para que tome `nube.py` nuevo; la PC de juguete en `MinecraftServer\tienda\prueba-casa-pc`, para mover a `apartados`;
  tres renglones para el índice del `CLAUDE.md` del proyecto (`docs/27`, `docs/28`, `tienda/llave.py`), que el modo automático frenó.

## 2026-12-24 15:55: RETOME. La llave propia anda y la PC ya entró a Drive; falta publicar y las pestañas

Cortado por el límite de 5 horas del plan (96 %), con el sí de Fran: «lo que reste en otro momento lo retomamos».
- **Hecho:** proyecto «Minecraft Casa» en Google Cloud, app «En producción» (el permiso no vence a los 7 días), llave de escritorio y permiso
  `drive.file`, con el sí de Fran a cada condición. Todo en `~/.config/rclone/minecraft-casa*` (fuera del repo); se maneja con `tienda/llave.py`.
  Carpeta nueva «Mundos (llave propia)» **adentro** de `Minecraft/Mundos compartidos`, medida sólo de Fran antes de subir. La Casa de la note ya
  la usa y corre el código último. En la PC, Fran entró con «Conectar Drive» a las 15:45 y ve a conejito. Volver atrás: `casa.json.antes-llave-propia`.
- **Sin hacer:** conejito prendido en la PC de verdad con la Casa de la note apagada, y su SHA-1. Es lo primero.
- **Pruebas:** `probar_relevo.py` venía todo en BIEN al cortar (ver el commit); `--sabotaje` y las demás, sin repetir. **El programa nuevo sigue
  sin publicar:** se juega con el de antes.
- **Pestañas, empezado sin conectar:** `aspectos.py` y `datos/aspectos.json` con barras nuevas (tierno, variado) y los avisos «ojo» (conejito:
  difícil 5,8, tierno 8,1; antes decía difícil 0 con tres mods de jefes adentro); `web/casa.css`, el estilo común. Plan: `web/casa.js`, `mundo.html`,
  `estilo.html`, `maquinas.html`; la lista de pestañas la manda la Casa; sumarlas a `codigo()` de `tienda.py`. Falta en requisitos: tierno y variado en L1-39.
- **Pedirle a Fran:** el sí para borrar la carpeta vieja (`Mundos compartidos/conejito`, 2,2 GB; quedan ~2,4 GB libres en Drive).

## 2026-12-24 15:35: RETOME. Drive anda, la PC está lista, falta la llave de Google, publicar y las pestañas

**Leer y nada más:** este bloque, `docs/25` §5, `docs/26` entero, y el código que se toque. Fran está presente y contesta rápido.

**Andando y probado de verdad**
- conejito vive en Drive cuando nadie lo usa, y se abrió desde ahí con la otra máquina apagada, en los dos sentidos (la «PC» fue de
  juguete en la note; 162 MB bajados, 101 s hasta escuchar). Está apagado y guardado.
- La Casa de la PC (`C:\Games\MinecraftCasa`, tarea `mc-casa-pc` como Fran, dos reglas de firewall, con el sí de Fran): se la ve desde la
  note, vuelve sola si se cae (41 s) y arrancó sola en un reinicio, antes del inicio de sesión. **conejito nunca se prendió ahí todavía.**
- La app y los mods se actualizan solos al abrir y con la ventana abierta: `probar_actualizar.py` 6 de 6, con el programa viejo de Male
  compilado de su fuente.

**Sin publicar:** el `Minecraft.exe` nuevo (Drive, Ajustes, actualización sola). **La Casa de la note corre código de las 15:13:** reiniciar la
tarea `mc-casa` (nadie adentro) para que tome lo último de `relevo.py` y `mundos.py`.

**Lo que sigue, en orden**
1. **La llave propia de Google** (Fran: «Sí, armala»). La PC no pudo entrar: «límite de frecuencia de inicio de sesión», error 403 de la llave
   compartida de `rclone`. En el navegador del panel Fran ya entró con su cuenta (la que termina en `t1vl`, dueña del Drive) y **aceptó las
   condiciones** en `console.cloud.google.com/projectcreate`. Seguir: proyecto «Minecraft Casa» → activar Google Drive API → pantalla de
   consentimiento (Externo) → cliente OAuth «Desktop app» → **publicar** la app (si no, el permiso vence a los 7 días); si el botón está gris,
   pide página de inicio y de privacidad en Branding. Pasos: rclone.org/drive, «Making your own client_id». No tocar «Comenzar gratis» (pide
   tarjeta). La contraseña y los «Permitir» son de Fran. El secreto de la llave **no va al repo ni al chat**.
2. **Pasar a esa llave.** Con permiso `drive.file` cada llave ve sólo lo que subió ella: lo que hay en Drive subido con la compartida no lo va a
   ver la PC. Remote nuevo en la note y en la PC con la misma llave; carpeta nueva creada por esa llave; en la note: apagar la Casa, traer
   conejito (`relevo.traer`), cambiar `nube` en `casa.json` (remoto, `carpeta_id`, `config`), prender la Casa: sube todo sola. Recién después de
   verlo por SHA-1, sacar la carpeta vieja (con el sí de Fran). En la PC, `paquete/conectar-drive-pc.ps1` ya está con su ícono «Conectar Drive»
   en el Escritorio: le falta recibir la llave y la carpeta nueva.
3. **Permiso (L1-62): listo.** La carpeta `Minecraft` estaba compartida con tres personas; a pedido de Fran se les saco el acceso y se midio: los 1197
   objetos quedaron solo del duenio. Con la carpeta nueva, medirlo **antes** de subir el mundo.
4. **Pruebas y publicar:** `probar_relevo.py` y `--sabotaje` (de a una, comparten puertos; no correr nada en 8781, 8782, 8783 a la vez),
   `probar_reglas.py`, `probar_ajustes.py`, `probar_jugar.py` (conejito prendido), `probar_previo.py`, `probar_contrato.py`,
   `probar_actualizar.py`. Compilar en `tienda/lanzador/` es publicar; al final el instalado con `--semaforo`. Después, el programa viejo real
   (`MinecraftServer\lanzador\Minecraft.exe.antes-20261224`) abierto en una carpeta aparte.
5. **conejito en la PC de verdad:** pide 8 GB libres (había 8,9). Prender ahí, entrar por el puerto desde la note, apagar, comparar SHA-1.
6. **Las pestañas** (`docs/26`): Jugar, Mundo, Mods, Estilo, Máquinas; barras; «ojo con este mod»; buscar en Modrinth; perfiles de gráficos por
   máquina; dibujos, animaciones y desplegables. A Fran le gustó «Ajustes» («si me gusta»). Los 49 candidatos: `docs/27-mods-candidatos.md` y
   `tienda/datos/candidatos.json`. `tienda/capturar.py` saca la foto para mostrarle.

**Suelto:** la PC de juguete quedó en `MinecraftServer\tienda\prueba-casa-pc` (apagada; mover a `apartados`). Volver atrás Drive:
`casa.json.antes-nube`.

## 2026-12-24: el server desde el programa y un mundo en dos máquinas (detalle en `ESTADO_ACTUAL.md`, diseño en `docs/25-un-mundo-dos-casas.md`)

**Lo primero, cuando la PC esté prendida:** abrir Minecraft ahí (se actualiza solo), Avanzado → «Que esta PC tambien abra los
mundos», aceptar el permiso de Windows. Desde la note se mide con `python tienda/relevo.py` (la vecina contesta) y en la PC con
`instalar-casa-pc.ps1 -Medir`. Después, un pase real: «Donde corre el server» = la PC, Prender. **La Casa de la PC se iguala sola
al código de la note**: no se le copia nada a mano. Ojo: el server en la PC va con 6 GB (`ram_max_gb` de su `casa.json`).

**Lo que sigue, encargado a una sesión nueva (2026-12-24 13:30):** (1) Drive como tercero, con el sí de Fran (L1-58): diseño en
`docs/25-un-mundo-dos-casas.md` §5; (2) que todo Minecraft se configure desde el programa: `docs/26-todo-en-el-programa.md`. Hasta
que (1) ande, antes de apagar la note: «Pasar el mundo ahi».

**Reglas nuevas:** el testigo no se edita a mano; un script que toque el mundo llama antes a `relevo.exigir(<id>)`; para compartir
otro mundo, `python tienda/relevo.py activar <id>` en la note, una vez. Antes de publicar un exe: `probar_jugar.py`,
`probar_relevo.py`, `probar_previo.py` y volver a correr el instalado con `--semaforo`.

**Queda de lo pedido antes:** los combos con concepto (Full Minecrafty, Difícil, Tranqui para Male, Mega pack; `docs/13` §7).

## 2026-12-23: skins en conejito (detalle en `ESTADO_ACTUAL.md`)

**Lo primero:** el wifi de la note salta de antena (38 veces en 2 h) y es la causa probable del corte de Male; con el sí de Fran, bajar la
«Agresividad de itinerancia» a 1 con nadie jugando, y contar los eventos 7003 en 2 h de juego. (La lista de Multijugador
ya la arma `Minecraft.exe`, 2026-12-24.) Falta que Fran y Male digan si se ven la skin uno al otro. Para sacarlo: `python tienda/operar.py publicar conejito --sacar skins`.

## 2026-12-23: la notebook de Male (detalle en `ESTADO_ACTUAL.md`)

Instalada y al día para conejito; se entra por SSH (memoria `notebook-de-male`). Male entró a conejito a las 13:51 por ZeroTier. Falta: que diga
cómo le anda (FPS, sin medir; el pico de ~1 s de su wifi). Fran dijo «olvidate» del puerto
de Agus (2026-12-23), no reabrirlo sin que lo pida: en la notebook de Agus, apagar la regla «OpenSSH SSH Server Preview (sshd)» (por puerto, como hace ahora `conectar-remoto.ps1`).
Ojo: `probar_semaforo.py` apaga y prende la Casa, y con ella **se cae el server que esté prendido** (pasó con conejito, sin nadie adentro).
`probar_contrato.py` da 2 de 4 desde antes de hoy: faltan `lista` y `solo_estilo` en `tienda/datos/contrato.json` (entraron en `03d5744d`).

## 2026-12-17: conejito sin trabas, y la prioridad baja de la Casa (detalle en `ESTADO_ACTUAL.md`)

Conejito prendido en :25570, mapa generado. **Próximo paso barato para Vegeta:** volver a medir la entrada y el juego ahora que los servers
corren con prioridad normal, ANTES de sacar ningún mod (doc 24): parte del atraso pudo ser esto. Antes de medir cualquier server:
`herramientas/diagnostico/prioridad.ps1 8765,<puerto>`. Banco de punta a punta: `diagnostico/ensayo_dos.py`. Defecto visto y sin arreglar:
`mundos.consola` llamado desde fuera de la Casa contesta True y el comando no llega (el server lee de un caño): para dar órdenes, por la Casa.

## 2026-12-16 01:08: mundo vuelto al de antes de esta noche (detalle en `ESTADO_ACTUAL.md`)

Para volver al de esta noche: apagar por la Casa y poner `tienda/respaldos/vegeta/20261216-0106-antes-de-volver/world`.

## 2026-12-16 01:00: Vegeta ya reiniciado; Fran pidió parar (detalle en `ESTADO_ACTUAL.md`)

No abrir clientes sin su aviso, y de a uno: primero el de la note, y los otros cuando el server esté quieto. Próximo paso: probar en la copia
sacar WilderWild + FrozenLib (doc 24, fila 1: se pierden sus bloques) contra la fila 3. Lo de abajo ya se corrió.

## 2026-12-16 00:40: el reinicio de Vegeta (corrido a las 00:50)

Con su sí: `herramientas/vegeta-reinicio-2026-12-16.ps1` (apaga por la Casa, respalda, cambia, prende). Después, ver el efecto: Glares
en 0, un comando que ande y nadie expulsado. Ante la próxima traba: `jcmd <pid> JFR.dump name=caja filename=...` y `jfr_traba.py` sobre
esa hora. Recién con eso se elige qué estructuras sacar (`docs/24-vegeta-sospechosos.md`, fila 3).

## 2026-12-15 noche: kit con Prism 9.4 para Agus (detalle en `ESTADO_ACTUAL.md`)

Servido en el puerto 8790 de la note: por la red donde esté (`red_casa` de `/api/programa`) y por ZeroTier (sirve para Kevin). Se apaga
matando el python que escucha en 8790 (quedó apagado). Agus entró y su notebook quedó liviana; se maneja por SSH (usuario y dirección: fuera
del repo). **Pendiente de Fran:** cuando avise, abrir Vegeta en las tres máquinas (`prismlauncher -l "Nuevo 1.21.4" -s <server>`). En la PC,
sólo con su aviso: hay que cerrar el juego abierto, entrar con el usuario Fran y que él cree la cuenta de Kevin (R-01).

## 2026-12-15 19:45: Vegeta, el atraso al explorar (detalle en `ESTADO_ACTUAL.md`)

C2ME sólo en el server y visión 12. Si vuelve un atraso: `medir_reloj.py` (qué hacía el server en cada traba) y `medir_generacion.py`
(pedazos por segundo), los dos sobre `MinecraftServer\diagnostico\vegeta-copia`. Si C2ME diera un problema: sacar su jar del server;
respaldo en `tienda\respaldos\vegeta\20261215-antes-c2me`. Próximo paso barato: pregenerar 4000 bloques con Chunky, sin nadie (~1 h con C2ME).

**Si hay que serruchar mods:** `docs/24-vegeta-sospechosos.md` (el orden, qué se pierde y cómo). El Vegeta real abrió (71 s) y cerró
(12 s) por la Casa con C2ME.

## 2026-12-06 17:05: enemigos nuevos en Apretundo y Conejito (detalle en `ESTADO_ACTUAL.md`)

Cartas `bosses-rise`, `born-in-chaos` y `mitologia` publicadas en los dos mundos, 0 trabas medidas en cada uno. Falta que
Fran juegue y diga si cumplen su criterio; si alguna no le gusta: `python tienda/operar.py publicar <mundo> --sacar <carta>`.
Vegeta no se tocó (es de la sesión «Vegeta: combate, jefes y terror bien hecho»). Todo cerrado salvo la Casa.

## 2026-12-06 15:20: los tres mundos sin trabas (Vegeta y Conejito, en `ESTADO_ACTUAL.md`)

Lo que queda: la pregeneración de Apretundo (17 %, sólo para explorar lejos) y que Fran juegue y diga. Si vuelve un
atraso: `herramientas/diagnostico/LEEME.md`, y `medir_mundo.py` para medirlo sin poner en riesgo a nadie.

## El atraso de los servers (2026-12-06 13:45): Apretundo ARREGLADO, Vegeta medido y SIN arreglar

Pedido de Fran: «en apretundo yo estaba como mas de 10 segundos atrasado ... investiga bien la causa». Detalle y
números en `ESTADO_ACTUAL.md` (bloque 13:45). Para retomar Vegeta:
- **Con Fran tranquilo** («la proxima, hace tranquilo ahora»): no se abre nada hasta que él diga.
- **Las pruebas con jugadores van en pacífico** (`difficulty peaceful` antes, la de antes después) y con una cuenta de
  prueba. El 2026-12-06 murió el caballo de Agus en Vegeta por dejar sus personajes parados durante la prueba.
  ¿Se puede devolver? `tienda\respaldos\` no tiene Vegeta: buscar otro respaldo y preguntarle a Fran antes de tocar el mundo.
- **Cómo se midió:** `jcmd <pid del java> JFR.start name=x settings=profile duration=180s filename=...`. Todo el kit
  (reparto por mod, antes/después en pacífico) está en `herramientas/diagnostico/LEEME.md`; lo de afuera, en
  `docs/23-kit-arma-y-repara.md`.
- **Vegeta:** 96 % del hilo del server en «otro» (fuera de entidades y chunks). Lo próximo es mirar esas muestras con
  `jfr_metodo.py`, sin jugadores reales.
- **Hecho en Vegeta:** distancia de visión del server 32 → 16 (respaldo `server.properties.antes-2026-12-06`).
  `sihywtcamd` sólo estaba en el server y ya salió. CorgiLib estable ya estaba en todos lados.
- **Apretundo:** la pregeneración (Chunky, radio 2000) quedó al 17 %. Retoma con `operar.py pregenerar apretundo --radio
  2000` con nadie adentro. Sirve al explorar lejos, no para el atraso quieto.
- **Para aliviar más** (sin aplicar): AI Improvements y ServerCore tienen versión para NeoForge 1.21.1. Para
  diagnosticar: Observable.
- **Ojo con TaskStop sobre `operar.py pregenerar`:** mata el java sin guardar. Para cortar, apagar el server por la Casa.

## Kit para la notebook de Agus (2026-12-05 23:10): ARMADO y servido; sin probar en su máquina

Fran: «cuando venga agus ... pueda poner el mismo exe y transferir todo lo de minecraft así juega mi hermano tmb con
nosotros ya sea en vegeta o apretundo» y «habrá que darle una red de zero, transferirle todos los archivos y yo crear
los usuarios allí». Agus juega en su notebook y Joaqui en la PC.
- `paquete\armar-kit-casa.ps1 [-Servir]` (en la note) arma `MinecraftServer\kit-casa\Minecraft-casa\` y su zip (581 MB):
  el Minecraft.exe publicado (`39F8637BFF`), `casa-red.txt` (de `red_casa`), el Java 21 de Prism, la instancia de
  Vegeta sin mundos de un jugador, mapas, capturas, logs ni caches (149 de 149 mods), `invitado-red.ps1` y
  `red-zerotier.txt` (R-02: ignorado por git; sale de `C:\ProgramData\ZeroTier\One\networks.d`). Con `-Servir`, python
  lo sirve en `http://192.168.1.2:8790/Minecraft-casa.zip` hasta que se reinicie la note (se apaga matando el python
  que escucha en 8790). Si cambian los mods de Vegeta, se rearma el kit: el exe no pone mods a un congelado.
- En la notebook de Agus: bajar el zip, descomprimir, doble clic en `INSTALAR.bat` (`instalar-casa.ps1`): Prism por
  winget si falta, el Java, Vegeta (la que hubiera queda `.antes-<fecha>`) con el JavaPath de esa máquina, Prism con
  Java automático (Apretundo lo crea el exe al JUGAR, sin Java propio), el exe en `%LOCALAPPDATA%\MinecraftCasa` con el
  acceso «Minecraft Casa», y al final ZeroTier (pide administrador; Fran autoriza el dispositivo en my.zerotier.com).
- Lo de Fran: las cuentas sin conexión en esa Prism (R-01). En Vegeta, Agus es deadshot1234; Joaqui, en la PC, con
  otra cuenta.
- Probado: el instalador sobre una carpeta de juguete, dos corridas (la segunda aparta la instancia vieja): 149 mods,
  JavaPath local, Java, casa-red, el exe y el acceso. La bajada contesta en la note por la IP de casa (HEAD 200, 581 MB)
  y python 3.11 tiene regla de entrada en Público; **desde otra máquina, sin medir**: la PC no contestó por SSH
  (apagada, probable). Falta ver a Agus adentro en la lista de jugadores.

## Pedido de mods de Vegeta: EN PAUSA (Fran, 2026-12-05 23:00: «no da el límite»)

Textual: «fijate si podes encontrar mods de apretundo para aplicarlo a vegeta, y saca esos mods de terror que agregaste
porque son horribles, sustos que no dan miedo y un bicho que te instamata ... como 3 veces a través de paredes»; «me
interesan combates realistas, que yo sepa que hay un bicho super fuerte que de matarlo obtendré algo razonable y que
pueda elegir yo entrar en combate o que tenga la posibilidad de escapar si me encuentra»; «saco eso de hamsters de
apretundo y de conejito tmb»; «si hay alguno de slenderman o algún bicho que de miedo pero que esté bien hecho el mod
que no sea infantil en concepto, aplicalo en vegeta y apretundo»; «prioriza dejar vegeta con lo que quiero».

Nada hecho. El plan: candidatos de combate, jefes opcionales con botín, criaturas que se pueden esquivar y terror adulto
(de Apretundo y de Modrinth para Fabric 1.21.4) → `pack/agregar.txt` + `armar_pack.py`; CorgiLib estable en el mismo
cambio (sí de Fran, respaldo antes); preguntar si juegan, apagar por la Casa, respaldar, server y clientes (note, PC y
rearmar el kit de Agus), prender y ver «Done». Después, sacar los hámsters y el terror del 2026-12-05 de Apretundo y
Conejito por la tienda. Toca R-05 (Vegeta congelado): va como v0.5 de `docs/10-requisitos.md`, con el pedido de Fran.

## Abrir, cerrar y apagar: PROBADO en vivo (2026-12-05 22:12, `97842da`)

Respuestas de Fran (22:00):
- **Un mundo a la vez.** Prender uno apaga el otro, guardando, si está vacío. Con gente adentro, frena y dice quién está.
- **Si al apagar el server se traba guardando, fuerza y cierra**, y avisa: respaldo `forzado-<fecha>`, agente SaveAgent en modo auto, taskkill.
- **Sí a cambiar CorgiLib en Vegeta**, con respaldo antes. Es la causa del cuelgue del 29/11. Todavía no se hizo.
- Agus juega en la PC como **deadshot1234**: su inventario de Vegeta va con ese nombre.

Probado por la API, con la Casa nueva (reiniciada 22:08 por la tarea `mc-casa`):
- **Prender Apretundo** apagó Vegeta, que estaba vacío y lo había prendido la Casa anterior. El stop no llegó, a los 15 s salió el Ctrl+C, y cerró en 19 s con su level.dat escrito. Apretundo prendió en 133 s.
- **Prender Vegeta** apagó Apretundo por el stop normal en 12 s, con su level.dat escrito. Vegeta prendió en 73 s.
- **Sin probar: el forzado.** No hubo un server trabado; el agente compila en `MinecraftServer\tienda\jvm\agente.jar`.

El exe publicado `15466846E4` dice lo que pasó al apagar. La PC tiene ahora en Vegeta («Nuevo 1.21.4») los 6 shaders de
la note y Faithful 32x, copiados por SSH. Cada uno elige shader y texturas en las Opciones del juego.

## Lo que sigue, en orden (Fran, 2026-12-05)

1. **HECHO y probado en la PC (2026-12-05 22:40): shaders y packs de texturas de Vegeta en el exe.**
   - `python tienda\mundos.py --estilo vegeta` publica los 14 de la instancia de la note.
   - El exe, al JUGAR un congelado con lista, baja solo `shaderpacks/` y `resourcepacks/` (`solo_estilo`).
   - Probado en la PC: sacados Bliss y Faithful, el exe los volvió a bajar y mods/ quedó igual (150 y 150).
   - Si Fran suma shaders o texturas a Vegeta en la note, se vuelve a correr `--estilo vegeta`.

   Lo que se había pedido: Fran, «quiero que el exe tenga lo de los shader y texture packs».
   - Que el exe ponga en cada máquina los shaders y las texturas de cada mundo, también de los congelados.
   - Hoy `PonerAlDia` corta en `if (S(m, "estado") != "vivo") return null;`.
   - Lo barato: para un congelado, sólo `shaderpacks/` y `resourcepacks/`, nunca `mods/`. La lista la publica la Casa desde la instancia de la note.
   - Elegir el shader queda en el juego («Mi estilo sin código», docs/21).
2. CorgiLib estable en Vegeta (server y clientes), con respaldo antes.
3. El lag de Apretundo (pregenerar), cuando Fran diga. Fran: «dejá Apretundo para otro momento».
4. Al final, lo de otra casa: AutoModpack, en pausa detrás de dos banderas.

La sesión mc-replanteo quedó quieta esperando y no se le contesta: tiene el contexto al 85 %, así que lo que sigue va en
una sesión nueva. La auditoría de esta sesión no se corrió, por costo (Fran: abaratar).

## Orden de Fran (2026-12-05 22:45): primero abrir/cerrar/apagar (hecho por la otra sesión, `97842da`), después el lag de Apretundo, AL FINAL lo de otra casa

El lag: `python tienda\operar.py pregenerar apretundo --radio 2000` en segundo plano, con Vegeta apagado y nadie
jugando (un mundo a la vez). AutoModpack quedó en pausa detrás de dos banderas (`ec431cc`): `"amp"` en el mundo y la Casa
con `CASA_AMP=1`.

## Camino b, en frío (2026-12-05 22:30)

Elegido el camino b (AutoModpack). Diseño y estado de cada pieza: `docs/22-camino-b.md`. Hecho en frío y commiteado
(`1711563` y el de este HANDOFF): AutoModpack del lado server, la semilla `Casa.mrpack`, `operar.py
pregenerar|semilla|amp`, `simulation-distance` 6, apagar con Ctrl+C de respaldo, `paquete/invitado.ps1`. **Nada vivo
tocado**: Fran y Agus jugaban Vegeta (:25566); la Casa que corre es la vieja. Lo que sigue son las pruebas 1-6 de
`docs/22-camino-b.md` §«Las pruebas», recién cuando Fran diga que Vegeta quedó libre. El exe no cambia hasta la prueba 2.

**Retome (sesión nueva, Opus, esfuerzo medio, sin hijas):** `.\cascada.ps1 minecraft-amigos -Necesidad ninguna` y leer
lo que pida; además sólo `docs/22-camino-b.md` (no releer la historia ni el plan v2). Preguntarle a Fran si Vegeta
quedó libre; con su sí: reiniciar la Casa (toma el `operar.py` y el `tienda.py` nuevos), `python tienda\operar.py amp
conejito`, `python tienda\operar.py semilla`, prender conejito por la Casa y mirar en su log que AutoModpack publica ~98
archivos (prueba 1). Después la prueba 2 la hace Fran (importar `Casa.mrpack` en Prism y entrar). Ojo: la Casa vieja
prendida hoy no tiene el Ctrl+C de respaldo; si un server no apaga, `herramientas\ctrl-c.ps1 -Proceso <pid del java>`.

## Lluvia de ideas del 2026-12-05 noche (ya respondida: camino b)

Fran pidió terminar barato y sin tanta verificación. Replanteo: `docs/21-lluvia-de-ideas-2026-12-05.md`. **Espera la
respuesta de Fran** a tres preguntas: camino a (congelar y cerrar lag + huecos), b (a + AutoModpack) o c (modpack
curado para un mundo nuevo); si «terminado» incluye amigos de afuera; y si achica la lectura de entrada (clase D,
DA-161). Primero en cualquier camino: el lag de Apretundo (respaldo → `simulation-distance` 6 → Chunky 1.4.23 pregenera
con nadie adentro → Fran juega y dice). No fabricar nada del plan v2 hasta su respuesta.

## Estado real al pasarle el exe a la sesión nueva de Opus (2026-12-05, 18:20)

Fran: el exe (E0 en adelante) lo diseña y lo construye **una sesión NUEVA en Opus**. La sesión que ejecutaba el plan cortó
acá, sin tocar más `tienda/` ni el exe. **Medido a las 18:20:**

- **Prendido:** la Casa (`tienda.py`, :8765, pythonw PID 28812) y **Apretundo** (:25568, java PID 33084, prendido por la
  Casa a las 18:11, sin nadie adentro). Conejito apagado. Ningún server de prueba vivo.
- **Prism abierto** en la note (PID 21900) y en la PC, sin juego corriendo en ninguna (cero `javaw`).
- **E1 HECHA (760b598):** la cuenta de Male es **`malitabonnita`** en las dos (el server rechaza espacio y «:»);
  `malitabonnita joined the game` 18:14:24 desde la PC, abierta con `python tienda\abrir_en_pc.py --cuenta malitabonnita`.
- **E0 NO empezó:** `tienda/operar.py` no existe; el diseño sigue en `docs/20-plan-hasta-terminar.md` («E0 va primero»).
  Lo que la sesión nueva tiene que saber al escribirlo, medido hoy: el server que prende un proceso queda atado a la
  entrada de ESE proceso (`mundos._procesos`); si ese proceso muere, ni la Casa ni la consola le hacen llegar el `stop` y hay
  que matarlo por PID. Por eso, prender y apagar desde la línea de comandos conviene pedírselo a la Casa
  (`POST /api/server/<id>/prender|apagar`, que bloquea hasta que escucha, hasta 5 min), no llamar a `mundos.prender` en otro
  proceso. Apretundo tiene `enable-rcon=false` (el aviso por RCON de E0 pide prenderlo o avisar por otro lado).
- **Nada a medias.** Todo commiteado y en el remoto.
- **Respaldos:** los de cada mundo en `C:\Users\frans\MinecraftServer\tienda\respaldos\<mundo>\<fecha>\` (Apretundo: el
  último `20261205-170317`, antes de la segunda tanda de terror); el mundo de prueba del banco, apartado en
  `...\tienda\apartados\banco-noche-20261205-180905`; el exe viejo de la note, en
  `C:\Users\frans\MinecraftServer\lanzador\Minecraft.exe.old-20261205-174748` (el instalado es el publicado, SHA-1 `AF0C98FD…`).

## 2026-12-05 noche: el exe terminado, A MEDIAS (cortado por el tope semanal de Fran, 87 %)

**Manda sobre lo de abajo.** Diseño: `docs/20-plan-hasta-terminar.md`, «El exe terminado» (commit `808a352`). Hecho y
commiteado, compila y `import` anda (`mundos.estado()` y `tienda.catalogo()` corren); **nada probado en vivo**:
- `armar.py`: `pruebas()` aparte, `antes_de_publicar`, `reglas_de_choque()` (lee `datos/incompatibles.json` si existe).
- `mundos.py`: `consola()` (say/save-all por la entrada o la ventana), respaldo `diario-<fecha>` (quedan 7, fuera de
  «volver al de ayer»), `ultimo_respaldo` en `/api/mundos`, `icono` en mundos nuevos.
- `operar.py` NUEVO: `publicar` (barreras, sin prueba si el pack no cambió, una prueba, culpable, aviso+apagar,
  prender, PC por SSH), `crear`, `cuidar` (apagado a los 20 min vacío + diario), CLI `publicar|abrir|estado`.
- `tienda.py`: `/api/armar` corre `operar`; hilo cuidador; `/api/catalogo` con `receta` por combo y `choca`/`no_va` por carta.

**OJO:** la Casa que corre ahora es la vieja (en memoria). Si se reinicia, toma este código sin probar. Si algo falla
al publicar desde la página, el arreglo rápido es `git revert` de este commit.

**Falta (en orden):** 1) la página (`web/index.html`: cartas que chocan deshabilitadas con motivo, «Confirmar y
publicar»; el parche por heredoc falló en PowerShell: usar Write/Edit); 2) el exe: «Mi estilo», «Mundo nuevo» con
receta e ícono, último respaldo en el semáforo (`Lanzador.cs`, `contrato.json`), compilar y publicar; 3) combos con
`concepto` en `curado.json` (Mega pack, Full Minecrafty, Difícil, Tranqui para Male, de §7 del concepto); 4)
`compat.py` (Modrinth en lote por SHA-1, CurseForge por huella, jars, clásicos) -> `datos/incompatibles.json` y
`docs/21-compatibilidad.md`; 5) aviso a Fran con qué abrir.

**Medido al cortar:** Apretundo PRENDIDO en :25568, último respaldo 2026-12-05 17:03, la Casa contesta; Vegeta
congelado y apagado, con `start.bat`, `world\level.dat` e instancia «Nuevo 1.21.4»: JUGAR lo prende.

## Plan hasta terminar: el incremento 1 está HECHO (2026-12-05, 17:30; L1-03, L1-04, L1-26, L1-50)

El plan es `docs/20-plan-hasta-terminar.md` (lo diseñó Opus; la sesión de Sonnet lo ejecuta tal cual). **Incremento 1: el exe
es el único dueño de la puesta al día.** `Minecraft.exe` suma tres modos sin ventana: `--previo <mundo> <.minecraft>` (lo
corre Prism antes de abrir; sin Casa sale 0 sin tocar `mods/`; deja `previo.txt` al lado del exe), `--linea-previo <mundo>`
(la ÚNICA fuente de la línea `PreLaunchCommand=`; la deja en `linea-previo.txt`) y `--preparar <mundo>` (la instancia, la
memoria y la línea; con Prism cerrado; deja `preparar.txt`). `PrepararInstancia` ya no borra la línea: la deja canónica, y el
semáforo la cura sola con una copia `instance.cfg.antes-*` (AVISO que nombra la instancia). `crear-instancia.ps1 -Mundo`,
`comando-previo.ps1 -Mundo`, `preparar-prism.ps1` e `instalar-tienda.ps1` llaman al exe; `verificar-instancia.ps1 -Mundo`
compara contra `--linea-previo` (ROJO por línea vieja). **Medido:** `python tienda\probar_previo.py` 8 de 8 (la línea se
parte como la parte Prism, un jar sacado vuelve, la línea vieja da rojo, la de otro mundo no trae el jar, sin Casa sale 0 en
1,7 s, el programa cura una instancia real); Prism REAL corrió el comando previo en la note (0,2 s) y en la PC (0,1 s), y
la PC entró (`APRETIN1 joined the game` 17:28:03) con la línea canónica. El doble paso cuesta 0,1-0,2 s (menos de 5 s):
no hace falta la variable de entorno. La rama `-Version 1.21.4` de `crear-instancia.ps1` (otra Casa en :8766, dormida) sigue
con el sincronizador. Exe publicado en la Casa (SHA-1 `AF0C98FD…`) y copiado a la PC. **Sigue: incremento 2, el banco
final sin FPS.** `banco_noche.py` y `banco_pc.ps1` todavía prueban la instancia por `sincronizar.ps1` (clase B de la tabla del
plan): revisar en el 2 que prueben el camino real, el exe.

**Banco sin FPS: corrido una vez y CORTADO por orden de Fran (18:00); el banco entero vuelve recién en E7.** `banco_noche.py`
ganó `--sin-fps` (los FPS son de Fran: quedan «sin medir»). La primera vuelta dio 32 verde, 2 rojo, 3 sin medir; los dos rojos
se entendieron y se arreglaron: el exe instalado en la note era viejo (se cambió por el publicado) y la cuenta de Male: el server
rechaza espacio y «:», así que Fran la registró como **`malitabonnita`** en las dos (`CUENTA_PC` del banco). Cómo se corre en E7:
Apretundo apagado, `python tienda\banco_noche.py --sin-fps` desde `tienda\`, y prender Apretundo de nuevo (el pedido bloquea más
de 30 s). **Trampa medida al cortarlo:** si se mata el proceso del banco, su server de prueba (:25571) queda con la entrada
huérfana y ni la Casa ni la consola le hacen llegar el `stop`: se cierra por su PID (`taskkill /F`; es el mundo de prueba) y
recién ahí se aparta y la Casa deja prender Apretundo (antes da 409 por memoria). Apretundo prendido otra vez a las 18:11.
**Lo que sigue es el plan rehecho: `docs/20-plan-hasta-terminar.md`, «El exe terminado» (E1-E7).**

## Joaqui: mods de terror en Apretundo (2026-12-05, 16:35) — publicado, la PC al día y **Joaqui ADENTRO**

**SEGUNDA TANDA DE TERROR — PUBLICADA Y PROBADA (2026-12-05, 17:03-17:11; L1-05, L1-38, L1-49):** `terror-zombis`
(rottencreatures), `terror-obsessed`, `terror-flores` (flower-mimics, sólo server), dentro del combo `todo`; tabla y
descartados (weeping-angels te manda a una dimensión al azar: no) en `docs/19-terror-apretundo.md`. Medido: las 3 cartas
solas arrancan (29 s, tick 0,8 ms); Apretundo entero, 251 mods: server 148 s (tick 2,1 ms, 95 % 13,2 ms) y cliente 132 s sin
`Caught exception`; publicado con respaldo `respaldos\apretundo\20261205-170317`; PC al día (211 a 214 mods) y
`APRETIN1 joined the game` 17:10:48 desde la PC (juego cerrado después; las compus quedan libres hasta terminar el proyecto).
Dos cosas que morder: (a) el pedido «prender» de la Casa bloquea más de 30 s mientras el server arranca: no darlo por caído;
(b) `abrir_en_pc.py` no abre otro si ya hay un `javaw`, y un juego que quedó en «conexión perdida» cuenta como abierto: cerrar
`javaw` y `prismlauncher` antes (lo hizo el script `cadena2.py` del scratchpad; falta llevarlo al repo si se repite).

**FPS medidos con Joaqui jugando (16:32, PresentMon pasivo sobre javaw, 60 s, 6933 cuadros, Apretundo 247 mods + terror):
mediana 118,4 FPS (8,45 ms), 1 % peor 67,8 FPS (14,75 ms). Predicción escrita antes: >= 60 y >= 30: CUMPLE el piso de la PC
(§5.2). Es un punto de la partida (recién entrado), no el peor caso; la note (piso 45) sigue sin medir.**

**CERRADO 16:30:** tras reabrir la 3.ª vez (PC libre: el banco no vio nada dibujando), el log del server tiene
`APRETIN1 joined the game` (16:30:33) y hay una conexión establecida en :25568. Lo de abajo es cómo se llegó.

**Estado al cortar el primer intento (medido):** el server de Apretundo está PRENDIDO en la note (:25568, 247 mods) y la instancia de la
PC está al día (211 mods, `instance.cfg` arreglada). El juego se abrió dos veces en la PC: la 1.ª (16:15) lo rechazó el
server por el comando previo viejo (abajo, arreglado); la 2.ª (16:21) **se cerró sola a los 150 ms de empezar a cargar
(`Stopping!` a las 16:23:07, sin excepción ni crash report: alguien cerró la ventana, probable: Joaqui, que juega al Isaac).
No lo reabrí una 3.ª vez para no pelear con él. Para entrar: doble clic en `Minecraft` (Escritorio\Juegos\Minecraft) ->
Apretundo -> APRETIN1 -> JUGAR (el programa prende el server si está apagado y pone al día; ya está todo listo).
Si se quiere reabrir en segundo plano: `scratchpad\pcfix.py` (sólo el paso 4) o la tarea interactiva de `banco_pc.ps1 abrir`.

- **Publicado** (`armar.py --mundo apretundo --combo todo`, 224 s): Apretundo con **247 mods**, los 8 de terror adentro
  (server-side-horror + Deimos, haunted-sounds [jar `misplacedambience`], midnight-nightmares, spooky-doors, the-knocker,
  whispering-spirits, face-of-horror, the-boiled-one-reimagined). Pruebas: cartas solas ARRANCÓ (32 s), `combo:todo`
  ARRANCÓ (155 s, tick 2,0 ms), cliente cargó en 139 s sin `Caught exception`. Respaldos del mundo:
  `MinecraftServer\tienda\respaldos\apretundo\20261205-151823` y `...152815`. Búsqueda, tabla y descartados: `docs/19-terror-apretundo.md`.
- **Punto 2 (la PC abre el server de la note)**: ya estaba hecho — `Jugar()` pide a la Casa `POST /api/server/<id>/prender`
  (L1-49..52); no hizo falta código. Medido: la Casa lo prendió en 124 s sin que nadie jugara en la note.
- **La PC** (`C:\Games\_scripts\Minecraft.exe` se actualizó solo a 9596B64536 al primer `--al-dia`: en la primera pasada
  sólo se actualiza y sale; hacen falta dos). Instancia «Tienda 1.21.1»: 211 mods, cuenta APRETIN1, abierta en segundo
  plano por una tarea interactiva de una vez (`Prism --launch ... --server <ZeroTier de la note>:25568`), sin ventana encima.
- **Defecto hallado (nivel: flujo)**: la instancia de la PC conservaba el `PreLaunchCommand` viejo
  (`sincronizar.ps1 -Pack .../pack/lista.json`, el pack genérico): al abrir con Prism directo borró los 8 jars de terror
  (volvió a 203 mods) y el server rechazó a Joaqui con «channel missing on the client side» (the_knocker, face_of_horror).
  Arreglo: la `instance.cfg` quedó como la deja `PrepararInstancia` (sin comando previo, `OverrideCommands=false`;
  respaldo `instance.cfg.bak-joaqui-20261205`). Quien abra Prism directo (banco, scripts) sobre una instancia vieja
  repite esto: **el banco_pc y los `mc-abrir-*` tienen que pasar por la misma preparación que el programa**. Pendiente de registrar en `defectos.py`.
  **La note tenía el mismo comando previo** en «Tienda 1.21.1» (17:00, medido): quien abriera Prism directo ahí perdía los
  mods de terror. Quedó arreglada igual (respaldo `instance.cfg.bak-comando-previo-20261205`). Falta: que
  `crear-instancia.ps1` deje de poner ese comando (hoy lo vuelve a poner en una instancia nueva).
  **Decisión de Fran (2026-12-05): «olvidate de pruebas de rendimiento»** — V3 (FPS, shaders por máquina, TPS) y las
  mediciones de FPS quedan afuera; no se retoma sin que él lo pida.
- **Sin medir**: FPS de la PC con los mods de terror (meta 60+; los dos más pesados pesan <5 MB), y que Joaqui no note nada.
  El banco de la noche lo mide cuando la PC esté libre.

## Retome final de V2 (2026-12-05): lo de Fran, el banco, y despues V3

```
Paso 0: .\cascada.ps1 minecraft-amigos -Necesidad diseno (SOLA; leer lo que pida). Antes de tocar la PC o un server:
.\cascada.ps1 -Sistema juegos-pc (prediccion y respaldo).
Fase 3 (NASA Phase C/D). V2 = anda siempre. Cierra V2: python tienda\banco_noche.py verde en las dos maquinas,
los sabotajes en rojo, Male entra desde la PC con un doble clic (captura de Fran).
HECHO Y PROBADO (no rehacer; cada uno con su script en tienda\LEEME.md): rojos a-e de V1 (probar_opciones, probar_nombre
'malita:3', tarea mc-casa, firewall-privado.ps1 fabricado); la red (docs/18 §5: ZeroTier -> MSI -> la ultima IP de casa
en casa-red.txt); kit del invitado (paquete\invitado-red.ps1); semaforo (probar_semaforo 6/6); Doctor del server
(GET /api/doctor) y del cliente (POST /api/doctor + el vigia de 10 min en Minecraft.exe: probar_doctor 6/6,
probar_vigia 4/4 con mutante en rojo); puesta al dia (probar_aldia 3/3); 200 al azar (probar_azar); contrato
(probar_contrato 4/4); dos programas abiertos (probar_unico 3/3); juego abierto al poner al dia (por inspeccion: Jugar()
pregunta y cierra javaw y Prism). SIN MEDIR: ZeroTier caido en la PC (entra por casa-red.txt): pide bajar ZeroTier alla.
Programa publicado 9596B64536 (la Casa en :8765 por la tarea mc-casa, con el codigo de doctor.py nuevo).
LO DE FRAN (no frena a la sesion; sin esto el banco no da verde):
 1. C:\Users\frans\Desktop\claude-acceso\proyectos\ingenieria\minecraft-amigos\tienda\firewall-privado.ps1 -Arreglar
    (decir que si al aviso de Windows). Se mide con: firewall-privado.ps1 sin argumentos -> verde.
 2. En el Prism de la PC, la cuenta sin conexion 'malita:3' en lugar de 'Malita :3'.
 3. Male: doble clic en Minecraft de la PC y entrar a un mundo; captura. Despues se mide por SSH: el SHA-1 de
    C:\Games\_scripts\Minecraft.exe = /api/programa, y casa-red.txt al lado con 192.168.1.x.
EL BANCO FINAL (despues de 1-3): python tienda\banco_noche.py (las dos maquinas a la vez); tiene que dar verde entero,
incluido 'options.txt legible'. Un rojo -> su causa, se arregla con su prueba, y se vuelve a correr. Con el banco verde
y la captura de Male, V2 cierra: ESTADO, HANDOFF, PDP (fila de V2), commit y push.
Motor: Opus, esfuerzo alto, sin fan-out. Tope de Fran: semanal 45 % (hoy 41 %).
BRIEF DE V3 (NO empezar hasta que V2 cierre; docs/16 §6 y §5.2): 'rendimiento y shaders por maquina'. Fabrica: perfiles
de calidad desde lo medido (cada maquina el suyo), cada shader curado probado en cada maquina (carga sin error de Iris
en el log y llega al piso de FPS; lo que no pasa no se ofrece en esa maquina), TPS con dos jugadores. Cierra con: los
pisos del §5.2 medidos y cumplidos (PC >= 60 FPS y note >= 45 FPS de mediana, decision de Fran 'fluido primero'), o el
piso corregido con el si de Fran; L1-14 verificado. Arranca midiendo (el banco ya mide FPS: docs/17-banco-v1.md), no
diseñando: prediccion escrita, medicion, y recien ahi los perfiles.
Maquinas: la Casa reiniciada una vez en este tramo (por la tarea mc-casa, sin servers prendidos); en la PC nada tocado.
AUDITORIA (.claude\auditorias\2026-12-05-2774b222.md): P7 ROJO en ad40698 y 5d566f2 (el Doctor del cliente): trazan a
docs/16 §5.5, no a un L1, porque el Doctor y el semaforo NO tienen requisito en 10-requisitos.md v0.4. No se reescribe
lo pusheado: la sesion que pase docs/16 §7 a la v0.5 (con los libros y el si de Fran, antes de S7) tiene que sumar los L1
del Doctor (nombrar el mod del server y del cliente) y del semaforo (tope 5 s), y desde ahi cada commit los cita.
P11 ROJO por archivos ajenos sin commitear (apunte-iise, black): no son de este proyecto.
```

## Lo último (2026-12-05): V2 tramo 2 — rojos a) y b) cerrados; c), d), e) siguen

La puerta con `-Necesidad diseno` costó **40 % de la ventana** antes del primer cambio (con `investigar`, 45 %: DA-160).
Hecho: a) `sincronizar.ps1` ya no rompe `options.txt` (`tienda\probar_opciones.py` 3 de 3). b) «malita:3» anda
(`tienda\probar_nombre.py malita:3`: joined en un NeoForge descartable; `op` sin comillas, `tp` sólo con comillas;
controles «Malita :3» rechazado y «malita_3» adentro). **Pendiente de Fran o Male (R-01), no frena:** en el Prism de la
PC, cuenta sin conexión «malita:3» en lugar de «Malita :3». Retome (reemplaza al de abajo; lo de abajo sigue valiendo
salvo a y b):

```
Paso 0: .\cascada.ps1 minecraft-amigos -Necesidad diseno (SOLA; leer lo que pida: ~40 % de la ventana, no hay atajo).
NO declarar investigar. Antes de tocar la PC o un server: .\cascada.ps1 -Sistema juegos-pc (prediccion y respaldo).
Fase 3 (NASA Phase C). V2 = anda siempre. Hecho y NO rehacer: la red (docs/18-red-v2.md), el rojo a)
(probar_opciones.py) y el b) (probar_nombre.py: 'malita:3' entra; los comandos a un jugador van con el nombre entre
comillas). El Doctor valida nombres contra la regla del server: <=16 caracteres, ninguno <=32 ni >=127.
Y el c): tarea 'mc-casa' al iniciar sesion (tienda\casa-al-iniciar.ps1 -Instalar/-Desinstalar/-Probar/-Sabotaje;
probado: la Casa a los 3 s; sabotaje rojo). La Casa queda prendida.
d) no lleva codigo: el programa de la PC se iguala al abrirse (L1-36) y estaba atras porque la Casa estaba apagada;
se verifica con el primer doble clic de Male (SHA-1 del exe de la PC = /api/programa despues). e) fabricado:
tienda\firewall-privado.ps1 (mide ROJO hoy; -Sabotaje BIEN en sus dos mitades); falta que Fran corra -Arreglar (UAC).
Pendiente de Fran, no frena: C:\Users\frans\Desktop\claude-acceso\proyectos\ingenieria\minecraft-amigos\tienda\firewall-privado.ps1 -Arreglar
(decir que si al aviso de Windows), la cuenta 'malita:3' en el Prism de la PC, la captura de Male.
RED (medido en este tramo, docs/18 §5): 'MSI' resuelve desde la PC SOLO a la IP de ZeroTier (mDNS/LLMNR/NetBIOS por
ZeroTier; el DNS del router no lo conoce): no sirve de respaldo de la red de casa. Rediseno: la Casa publica sus IPv4
de casa en /api/programa y Minecraft.exe (CASAS en Lanzador.cs, hoy {"10.147.20.2","192.168.1.2"}) recuerda la ultima
en casa-red.txt; orden ZeroTier -> MSI -> ultima IP de casa. HECHO y publicado (programa 7F64A23E8C; tienda.py
publica red_casa). SIN MEDIR: tras el primer doble clic en la PC, casa-red.txt al lado de C:\Games\_scripts\Minecraft.exe
con 192.168.1.x y el SHA-1 del exe = /api/programa (eso cierra tambien d)); con ZeroTier caido, que entre por esa IP.
KIT DEL INVITADO hecho: paquete\invitado-red.ps1 (winget ZeroTier + join con permiso + espera la autorizacion de Fran;
-Medir sin permisos: rojo sin red-zerotier.txt, verde con el). red-zerotier.txt ignorado en .gitignore (R-02). Sin
probar en una maquina invitada (no hay una a mano): eso cierra la fase 3, no V2.
SEMAFORO (decidido en este tramo): un modo sin ventana 'Minecraft.exe --semaforo' que escribe semaforo.txt al lado
del exe y sale con codigo (0 verde, 1 rojo), para que el banco y el SSH a la PC lo corran sin abrir ventanas; el mismo
chequeo corre arriba de JUGAR y muestra la primera linea roja. Chequeos (16 §5.4, tope 5 s): Casa y por que red,
programa al dia, Prism y Java, nombre de la cuenta con la regla del server (<=16, ninguno <=32 ni >=127: el caso
'Malita :3'), memoria libre, puerto del mundo elegido. HECHO y publicado (EB640E6ADF): probar_semaforo.py 4 de 4
(note control/nombre/Casa apagada; PC por SSH sin ventanas: ZeroTier y casa-red.txt aprendido). /api/mundos de 5,1 s a
1,1 s (mundos.escucha: 0,2 s en local). DOCTOR v1 HECHO (tienda\doctor.py, GET /api/doctor/<mundo>, el programa lo
muestra si el server no prende; probar_doctor.py 3 de 3; publicado E656C7AE62). Falta: el cliente que revienta (el
programa no vigila el juego despues de abrirlo). Sigue: los casos 16 §5.5 que faltan, cada uno con su saboteador.
Orden (red, kit, semaforo y Doctor HECHOS; lo que queda de V2):
 1. Casos 16 §5.5 que faltan, cada uno con su saboteador (cubiertos: Casa apagada, nombre con espacio, server que no
    arranca, IP de casa aprendida, y con probar_aldia.py --al-dia: en frio, jar a medias, en caliente 0,3 s; programa
    publicado 67C6CEF900): ZeroTier caido -> entra por casa-red.txt; juego abierto al poner al dia; lanzador.ini roto o con un mundo que no existe; Prism o
    Java ausentes y disco lleno; dos programas abiertos; nombres con enie y tildes (la regla ya esta en el semaforo);
    (HECHO: 200 al azar sin excepcion, probar_azar.py); (HECHO: el contrato, probar_contrato.py 4 de 4). Lo mas barato primero; lo
    del programa se prueba con 'Minecraft.exe --semaforo' compilado aparte (probar_semaforo.py), sin ventanas.
    Lo que queda de los casos, con su diseno decidido: (a) lanzador.ini roto o con un mundo que no existe: sumar S3/S4
    a probar_semaforo.py (el semaforo ya da AVISO 'ya no esta'; S4 con basura binaria: escribe semaforo.txt sin
    reventar); (b) disco lleno: chequeo nuevo en Semaforo() del disco de prismDir (>= 3 GB libres, si no ROJO), por
    inspeccion; (c) dos programas abiertos: Mutex con nombre en Main (solo GUI) y el segundo trae al frente al primero;
    prueba con el primero minimizado desde una copia compilada aparte (parpadea una ventana en la note ~2 s); (d) juego
    abierto al poner al dia: ya lo hace Jugar() (pregunta y cierra javaw y Prism antes de tocar la instancia): por
    inspeccion; (e) ZeroTier caido: pide bajar ZeroTier en la PC, queda sin medir y dicho.
 2. El Doctor para el cliente que revienta, decidido: POST /api/doctor/<mundo> con el texto (cola de debug.log +
    el crash report nuevo) -> doctor.diagnosticar(texto, jars del cache que estan en /pack/mundo-<id>.json) (adaptar
    _jars_con para recibir una lista de rutas); en Lanzador.cs, despues de Process.Start(Prism...), un hilo vigila la
    instancia 10 min: crash-reports nuevo o 'Caught exception during event' nuevo en debug.log -> POST y Msg con el mod.
    Prueba: el POST con el tramo real de Cosmicore (como D2 de probar_doctor.py) cruzando HTTP; el hilo, por inspeccion.
 3. El banco: python tienda\banco_noche.py en las dos maquinas, despues de lo de Fran (firewall -Arreglar, la cuenta
    'malita:3', el doble clic de Male); el chequeo del programa de la PC da verde recien despues de ese doble clic.
Cierra V2: python tienda\banco_noche.py verde en las dos maquinas (incluye 'options.txt legible' con el arreglo de a)),
sabotajes en rojo, Male entra desde la PC con un doble clic (captura de Fran).
Motor: Opus, esfuerzo alto, sin fan-out. Tope de Fran: semanal <= 45 % (hoy 32 %): cortar SOLO por eso (la
coordinadora, 2026-12-05: no cortar al 50 % de contexto; la compactacion salta al 93 %). Antes de cada cosa larga, el
repo asegurado: cada arreglo cerrado con commit y push, y este retome al dia.
El hilo sigue solo (Fran, 2026-12-05): no pedirle un clic ni esperarlo. Lo que necesite a Fran (la captura de Male,
la cuenta 'malita:3' en el Prism de la PC) se anota aca y no frena: seguir con lo proximo. Al cortar: retome entero en
este HANDOFF, commit por ruta, push y terminar el turno.
Si V2 cierra entera, este mismo retome lleva el brief de V3 (rendimiento y shaders, docs/16-producto-v2.md §6).
Maquinas: nada tocado en esta sesion (ni la PC ni servers); la Casa como estaba.
```

## V2 tramo 1 — la red investigada; V2 sin cerrar

La primera sesión de V2 gastó el 45 % del contexto en las lecturas que exige la puerta y cortó al llegar al ~50 %.
Hizo el paso 1: `docs/18-red-v2.md` (ZeroTier se queda; red de casa por el nombre `MSI`; kit de invitado de ZeroTier;
Tailscale como plan B con disparador). Nada fabricado todavía. Retome de V2, tramo 2 (reemplaza al de V1, abajo):

```
Paso 0: .\cascada.ps1 minecraft-amigos -Necesidad diseno (SOLA, primera llamada; leer lo que pida). OJO contexto: las
lecturas de la puerta con 'investigar' cuestan ~45 % de la ventana; la investigacion ya esta hecha, no declararla.
Antes de tocar la PC o un server: .\cascada.ps1 -Sistema juegos-pc ... (prediccion y respaldo), como en V1.
Leer: ESTADO_ACTUAL.md arriba, docs/18-red-v2.md §3 (lo decidido), docs/16-producto-v2.md §5.4-5.5, docs/17-banco-v1.md.
Fase: 3 (NASA Phase C). V2 = anda siempre. NO rehacer la investigacion de la red.
 1. Rojos de V1, cada uno con su saboteador en rojo por su motivo (lista en ESTADO, tabla de V1):
    a) sincronizar.ps1 rompe options.txt (resourcePacks como {value,Count}): armar el JSON con [string] planos
       (leccion del proyecto 'PowerShell 5.1 ... ConvertTo-Json'); saboteador: instancia nueva + pack de texturas,
       el juego no dice 'Failed to load options'.
    b) cuenta 'Malita :3' rechazada: el programa/Doctor avisa ANTES de jugar si el nombre no cumple [A-Za-z0-9_]{3,16};
       Fran ya eligio el de Male: 'malita:3' (2026-12-05). Probable, sin medir: el server (>=1.20.2) rechaza solo
       caracteres <=32 o no ASCII y mas de 16, asi que el ':' pasaria (cayo el espacio). MEDIR por el efecto, los tres:
       (1) el server de prueba lo deja entrar ('malita:3 joined'); (2) Prism acepta la cuenta offline con ese nombre;
       (3) los comandos lo encuentran: /op malita:3 y /tp "malita:3" (el ':' corta un nombre sin comillas en los
       selectores: probable que /tp pida comillas). Si alguna falla, NO cambiarlo: frenar y proponerle a Fran
       'malita_3' en el cierre. El Doctor valida contra la regla del server, no contra [A-Za-z0-9_].
    c) la Casa arranca sola con la note (tarea al iniciar sesion, desinstalable con un comando).
    d) la PC al dia (se iguala sola con la Casa prendida: medir SHA-1 del exe contra /api/programa).
    e) firewall de java y python tambien en perfil Privado (o por puerto/programa en todos los perfiles).
 2. Red (docs/18 §3): el programa y el semaforo prueban ZeroTier primero y despues 'MSI' por la red de casa, nunca una
    IP fija; medir desde la PC que resuelve MSI y llega a :8765. Kit paquete/invitado-red.ps1 (winget ZeroTier + join;
    el id de la red desde un archivo al lado, fuera del repo, R-02).
 3. El semaforo (16 §5.4), el Doctor v1 y los casos del §5.5; E4: sin la note, la PC avisa y juega solo con la ultima lista.
Cierra V2: python tienda\banco_noche.py en verde en las dos maquinas + los sabotajes del §5.5 en rojo + Male entra
desde la PC con un doble clic (captura de Fran).
Motor: Opus, esfuerzo alto, sin fan-out (Fran: sin agentes). Lo largo en segundo plano.
TOPE DE FRAN: semanal <= 45 % (hoy 29 %); mirar get_usage antes de cada tramo caro. Contexto: cortar al ~50 %.
Maquinas: la Casa apagada; ZeroTier 1.16.1 en la note (red privada OK, 10.147.20.2), la PC directo por la red de casa.
Lo publicado de Fran: mundo-apretundo.json A8870D8AF7..., mundo-conejito.json 1645E500F1... (SHA-1 antes y despues).
```

## Antes (2026-12-05): V1 — el retome original de V2 (los pasos 2 y 3 siguen valiendo; el 1 ya está hecho)

## Lo último (2026-12-05): V1 hecha — el banco de la noche y la lista de rojos; sigue V2

`tienda/banco_noche.py` (lado PC: `tienda/banco_pc.ps1`) mide en frío una noche de juego y no arregla nada; cinco
corridas y los cinco saboteadores (informes en `C:\Users\frans\MinecraftServer\tienda\banco\`). Los rojos son la lista
de V2 y están en `ESTADO_ACTUAL.md` arriba. Lo publicado de Fran quedó igual por SHA-1 en todas.

Retome de V2:

```
Paso 0: .\cascada.ps1 minecraft-amigos -Necesidad investigar,diseno; leer lo que pida. Antes de tocar la PC o un
server: .\cascada.ps1 -Sistema juegos-pc ... (prediccion y respaldo), como en V1.
Leer: ESTADO_ACTUAL.md arriba (los rojos de V1), docs/16-producto-v2.md §5.5, §6 (fila V2) y §8 (decisiones de Fran),
docs/17-banco-v1.md (el instrumento y los dos spikes) y el ultimo informe del banco (MinecraftServer\tienda\banco\).
Fase: 3 (NASA Phase C). V2 = anda siempre.
 1. PRIMERO, investigar la red (Fran, §8): ZeroTier contra Tailscale, NetBird, Radmin VPN, playit.gg, e4mc y otras para
    ESTE uso: server en modo sin conexion (cuentas offline), Kevin desde su casa, invitados sin instalar casi nada,
    latencia. Linea de base medida en V1 (note<->PC): ZeroTier ping 2 ms, TCP al server 3,3 ms de mediana; red de casa
    ping 2 ms, TCP 2,5 ms; 0 perdidos. Busqueda a fondo con fuente por fila (memoria investigar-a-fondo), tabla,
    recomendacion escrita; despues instalar la elegida en note y PC y dejar lista la de los invitados. Sin la note se
    juega solo: no hay espejo de la Casa en la PC. Hasta entonces, ZeroTier; la red de casa de respaldo.
 2. Arreglar los rojos de V1, cada uno con su saboteador en rojo (lista en ESTADO): sincronizar.ps1 rompe options.txt
    al sumar un pack de texturas; nombre de cuenta invalido ('Malita :3' rechazado por el server); la Casa que arranca
    sola; el programa de la PC al dia; el firewall de java y python solo en perfil Publico.
 3. El semaforo, el Doctor v1 (que avise el nombre invalido ANTES de jugar) y los casos del §5.5.
Cierra V2: python tienda\banco_noche.py en verde en las dos maquinas + los sabotajes del §5.5 en rojo + Male entra
desde la PC con un doble clic (captura de Fran).
Motor: Opus, esfuerzo alto, sin fan-out (Fran: sin agentes, la investigacion tambien inline). Lo largo en segundo plano.
TOPE DE FRAN: semanal <= 45 % (pidio no pasar del 50 %); mirar get_usage antes de cada tramo caro.
Maquinas: la Casa apagada (como estaba); PresentMon 2.6.1 (winget) en note y PC; las instancias de prueba 'Banco noche'
fuera de Prism en MinecraftServer\banco-instancia\ de cada maquina; los mundos de prueba en tienda\apartados\banco-noche-*.
No rehacer: el banco (--sin-clientes, --forzar-pc, --sabotaje todos), el spike de FPS (17 §4), el de options.txt (17 §3b).
Sin medir en V1, para V3: FPS de la PC (PresentMon por SSH no vio cuadros de javaw.exe con el juego abierto; el control
con Isaac si anduvo), FPS de la note (falta el grupo de rendimiento: cosa de Fran) y TPS con DOS jugadores (pide una
cuenta valida en la PC).
```

## Antes (2026-12-05): el producto cuestionado y el plan de verificación — V1 hecha arriba

Fran: «lo más importante es que yo no tenga problemas y pierda tiempo en fallas a la hora de jugar … conexión, IPs, mods,
shaders, mal rendimiento … verificá y validá con planes y ejecutá … organizate en sesiones». Medido: la Casa (:8765)
estaba **apagada** y el exe de la PC una versión atrás (`3EBEE386…` contra `CE7D87AF…` publicado): la PC no podía jugar ni
actualizarse. El plan entero (tres capas Mundo · Mi estilo · Máquina, banco de la noche, semáforo, Doctor, base amplia
medida en Modrinth, sesiones V1 → V2 → V3 → S4b → S7 → S8 → S9 → S5 → S6): `docs/16-producto-v2.md`. Nada fabricado.

Retome de V1 (ya hecho; queda como historia):

```
Paso 0: .\cascada.ps1 minecraft-amigos -Necesidad diseno,investigar; leer lo que pida. Y antes de tocar la PC o un
server: .\cascada.ps1 -Sistema juegos-pc -SinBusqueda "<motivo>" -Prediccion "<que>" -Respaldo "<copia | no-cambia>".
Leer: docs/16-producto-v2.md entero (§5.3 es el banco), docs/14-mapa.md §1-§3, tienda/cliente.py y armar.py probar()
(la prueba de cliente y el tick con spark que el banco reusa), tienda/mundos.py (prender/apagar), y el proyecto
pc-casa-control (SSH ~\.ssh\pc-cable a Fran@10.147.20.3; teclas, capturas).
Fase: 3 (NASA Phase C). V1 = el banco de la noche, MEDIR ANTES DE ARREGLAR (caracterizar en frio):
 1. Spike de FPS (10 min): PresentMon por ETW en la PC y en la note (pide admin?) o un mod de cliente que registre FPS.
    Prediccion escrita antes. Si ninguno anda: "sin medir" con motivo.
 2. tienda/banco_noche.py segun §5.3: precondicion propia (prende la Casa; SHA-1 de lo publicado de Fran antes y despues),
    red desde la PC (Casa y cada puerto vivo por red de casa y por ZeroTier; regla de firewall del java de cada server),
    programa (SHA-1 del exe de cada maquina contra /api/programa; Prism, Java, cuenta), mundo de PRUEBA (copia, nunca
    los de Fran) con los dos clientes a la vez (note y PC), TPS/tick con spark 2 min con los dos adentro, FPS, errores de
    Iris y "Caught exception" en cada debug.log; informe en MinecraftServer\tienda\banco\<fecha>.md/.json con verde,
    rojo con causa, o sin medir con motivo.
 3. Saboteadores (rojo por su motivo, estado devuelto): Casa apagada, puerto sin regla de firewall (en el de prueba),
    jar corrupto en la instancia de prueba, shader que pide otro cargador, cuenta faltante.
 4. Primera corrida en frio sobre lo de hoy SIN ARREGLAR NADA; los rojos son la lista de V2. Anotar en ESTADO.
Cierra V1: el informe corrido en note y PC a la vez + saboteadores en rojo + lo publicado de Fran igual por SHA-1.
Motor: Opus, esfuerzo alto, sin fan-out (cada paso decide el siguiente). Lo largo en segundo plano.
TOPE DE FRAN: semanal <= 80 % (hoy 8 %). Contexto: cortar y dejar retome de V2 al ~50 %.
Ojo: la Casa estaba apagada el 2026-12-05; el exe de la PC se iguala solo cuando la Casa responde.
```

## Antes (2026-11-30, noche): S4a hecha — S4b queda para después de V1-V3

Ventana del Minecraft.exe sin cortes (captura mirada), mundo nuevo que entra solo al server (82 s), autoactualización
que ya no deja el programa viejo abierto, y el motor de los indicadores (`tienda/aspectos.py` + `datos/aspectos.json`,
verificar VERDE, sabotaje ROJO). Detalle: `ESTADO_ACTUAL.md` arriba. Cortada en 77 % semanal (tope de Fran: 80 %).
Hechos de la lista de S3b: (c) options.txt y la auditoría de S3b no se corrió (se corre la de esta sesión).

**Después, en la misma sesión (pedido de Fran):** la tienda pasó a ser **por mundo** y la abre Minecraft.exe («Mods de
este mundo», ventana propia); el canal único de Prism (`lista.json`) quedó cerrado (400); `reemplazar` para sacar
cartas del combo, probado de punta a punta. Lo que todavía nombra el método viejo y es de **S6**: la instancia «Tienda
1.21.1» y «Tienda 1.21.4» en el Prism de las dos máquinas, `crear-instancia.ps1`/`verificar-instancia.ps1` con su
nombre por defecto, la tienda 1.21.4 (`:8766`) y la fila 1.21.4 de `tienda/LEEME.md`: apartarlos con el sí de Fran.
Ojo: la página tarda ~5 s en mostrar los mundos (`/api/mundos` pregunta a cada server); acelerarlo en S4b.

Retome de S4b:

```
Paso 0: .\cascada.ps1 minecraft-amigos -Necesidad diseno; leer lo que pida.
Leer: docs/13-concepto-sistema.md §6b y §7, docs/10-requisitos.md L1-08, L1-28, L1-29, L1-39 a L1-48, tienda/aspectos.py y
tienda/datos/aspectos.json (el motor, ya en verde: python tienda/aspectos.py --verificar), tienda/web/ (la pagina).
Fase: 3 (NASA Phase C). S4b:
 1. Los cuatro combos de entrada en datos/curado.json con su concepto (contenido, exclusiones, balance: L1-28): Tranqui
    para Male, Dificil, Full Minecrafty, Mega pack. OJO L1-08 (4 a 8 combos): hoy hay 7; los viejos (aventura,
    dimensiones-jefes, mecanismos, espacial, liviana, granja-bichos) se apartan o se dejan fuera de la vista; decidirlo
    contra L1-08 y decirselo a Fran en una linea.
 2. aspectos.py --calibrar: L1-45..48 (Tranqui dificultad <= 3, Dificil >= 7, Full Minecrafty minecraftidad >= 8, Mega
    aventura >= 8), con sabotaje (un combo fuera de rango da rojo). Si un combo no cae, se corrige el combo o la tabla.
 3. La pagina SEGUN EL DISENO de docs/15-indicadores-diseno.md (pedido de Fran: «didacticos» y que «se vea copado»;
    maqueta docs/maqueta-indicadores.html, generada por tienda/maqueta_indicadores.py): barras 0-10 en vivo al tildar (L1-39, L1-40 <= 1 s), los tres que mas aportan (L1-42), perilla de
    dificultad de cuatro escalones (L1-43), perfil de cada combo (L1-44); un endpoint /api/aspectos que use puntajes().
 4. Probar y publicar los cuatro combos (server + cliente, L1-02) y L1-29 (/locate biome de seis biomas en Full Minecrafty).
Antes de cerrar: si Fran no mando la captura de S3 (Male desde la PC), recordarlo en el cuadro.
Motor: Opus, esfuerzo alto, sin fan-out; lo largo en segundo plano. TOPE DE FRAN: semanal <= 80 %; antes de pasarlo,
commit + push + retome aca y cortar. Lo publicado de Fran (Apretundo, Mundo conejito) queda igual: SHA-1 antes y despues.
```

## Antes (2026-11-30, noche): S3b hecha — sigue S4

Logos en el programa, en Prism y en los accesos; `Escritorio\Juegos\Minecraft` con un solo acceso en las dos; lo
sobrante en cuarentena (detalle y evidencia: `ESTADO_ACTUAL.md` arriba). Cortada por el tope semanal de Fran (74 %).

**Falta:** (a) Fran abre «Minecraft» y mira los tres logos (el programa no se abrió); (b) la captura de S3 (Male desde
la PC); (c) el arreglo de `options.txt` para mundos nuevos (abajo, no se hizo en la S3b); (d) la auditoría de la S3b
(`auditar-sesion.py`) no se corrió; (e) temporales míos en la PC: `C:\Games\_indice\s3b-paquete`. S6 ya no tiene
que apartar accesos ni tareas. Retomar: el bloque «Retome de S4», con presupuesto semanal disponible.

## Lo último (2026-11-30, noche): S3 fabricada — falta la captura de Fran; sigue S4

Minecraft.exe nuevo (`tienda/lanzador/Lanzador.cs`): los mundos salen de `/api/mundos`; la vista principal es mundo,
quién juega, memoria (Liviano/Normal/A fondo) y JUGAR; Avanzado cerrado (crear mundo, volver al de ayer, apagar,
tienda, carpeta, Prism). JUGAR prende el server por la Casa (también desde la PC) y en paralelo pone al día la
instancia contra `/pack/mundo-<id>.json` adentro del programa, crea la instancia si el mundo es nuevo, y abre Prism al
server. Se actualiza solo (`/api/programa`). Instalado en las dos con **un** acceso `Escritorio\Minecraft.lnk`; `legado`
vacío. Evidencia en `ESTADO_ACTUAL.md` arriba; dónde está todo, `docs/14-mapa.md`.

**Lo que cierra S3 (de Fran):** Male, en la PC, doble clic en «Minecraft» del Escritorio → elige «Malita :3» → JUGAR,
y una captura con ella adentro. Si la note está apagada o sin la Casa, el programa lo dice: en la note se abre
Minecraft primero (prende la Casa sola).

**Pendiente de S3 que va primero en la próxima que toque el programa:** un mundo NUEVO baja sus mods en frío (45 en 3 s)
y abre el juego, pero no entró solo al server (probable: la pantalla de la primera vez de una instancia recién creada;
hipótesis, no medida). Arreglo propuesto: al crear la instancia, el programa escribe `options.txt` con
`onboardAccessibility:false`, y se repite la prueba con un mundo nuevo (crear por la API, JUGAR, «joined» en su log,
apartarlo). Los mundos de hoy (Apretundo, conejito, Vegeta) no tienen este problema: sus instancias ya existen.

Pendientes que deja S3: en la PC siguen las tareas `mc-abrir-*` y los accesos que arma el índice de juegos-casa en
`Escritorio\Juegos\Minecraft` (Prism, Tienda, Servidores, Otros launchers): se apartan en S6 desde
`juegos-casa/scripts/catalogo.json` (entrada `minecraft`), su dueño. `jugar.ps1`, `preparar-prism.ps1` y
`sincronizar.ps1` quedan sin uso desde el programa (S6 los aparta). Lo que ya no escribe nadie: `lista.json` y
`combo-*.json` (congelados).

**(Hecha) Antes de S4 iba S3b** (pedido de Fran del 2026-11-30, fila S3b de `docs/14-mapa.md`: logos de cada mundo y la carpeta
de Minecraft sin accesos inútiles). Retome de S3b:

```
Paso 0: .\cascada.ps1 minecraft-amigos -Necesidad diseno -Sistema juegos-pc, y .\cascada.ps1 juegos-casa (su catalogo es
el dueño de Escritorio\Juegos\Minecraft); leer lo que pidan.
Leer: docs/14-mapa.md fila S3b y §1 (el programa), tienda/lanzador/Lanzador.cs (el combo de mundos y el icono),
juegos-casa/scripts/catalogo.json entrada minecraft e indice.py (plan/generar/verificar).
Hacer: tres logos dibujados con codigo (Pillow): Vegeta estilizado propio (pelo en punta, armadura azul y blanca, sin copiar
una imagen oficial), dos conejitos abrazados (Mundo conejito), gatito atigrado (Apretundo); al programa (al lado de cada
mundo) y a la instancia de Prism (iconKey). La entrada minecraft del catalogo queda con un solo lanzador: el programa;
lo demas de Escritorio\Juegos\Minecraft (Prism, Tienda, Servidores, Otros launchers, Biblioteca) a cuarentena, no se borra;
en la PC tambien las tareas mc-abrir-*. Nada se saca antes de probar que el programa anda en esa maquina.
Cierra con: capturas de las dos carpetas y del programa con los tres logos; indice.py verificar en verde en las dos.
Motor: Opus, esfuerzo medio, sin fan-out. TOPE DE FRAN: semanal <= 80 %; al 75 % commit + push + retome y cortar.
```

Retome de S4:

```
Paso 0: .\cascada.ps1 minecraft-amigos -Necesidad diseno; leer lo que pida.
Leer: docs/14-mapa.md (fila S4 y §1), docs/13-concepto-sistema.md §6b (indicadores) y §7 (los combos de entrada),
docs/10-requisitos.md L1-28, L1-29, L1-39 a L1-48 con su rationale, tienda/web/ (la pagina) y tienda/datos/curado.json
(cartas y combos). NO releer Lanzador.cs, mundos.py ni armar.py: estan en verde.
Fase: 3 (NASA Phase C). S4 -- indicadores y combos: tienda/datos/aspectos.json (aporte -3..+3 por aspecto con motivo,
L1-41), puntajes 0-10 en vivo al tildar (L1-39, L1-40 <= 1 s), los tres mods de mayor aporte (L1-42), perilla de
dificultad de cuatro escalones (L1-43), perfil de cada combo (L1-44), texturas y shaders en el armado, y los cuatro
combos de entrada con su concepto (L1-28; Tranqui para Male, Dificil, Full Minecrafty, Mega pack).
Cierra con: la calibracion L1-45..48 en verde (script) y L1-29 (/locate biome de seis biomas en Full Minecrafty).
Antes de cerrar S4, mirar si Fran mando la captura de S3 (Male adentro desde la PC): si no, recordarlo en el cuadro.
Motor: Opus, esfuerzo alto, sin fan-out; lo largo (pruebas de server/cliente) en segundo plano. TOPE DE FRAN: semanal
<= 80 %; al 75 %, commit + push + retome aca y cortar; al 50 % de contexto, igual. Lo publicado de Fran (Apretundo,
Mundo conejito) queda igual: SHA-1 antes y despues.
```

## Antes (2026-11-30, noche): S2 cerrada en verde — sigue S3

S2 (mundos y servers) terminada: `probar_tienda.py --mundos` 12 de 12 (crear por la API y entrar, cambiar uno sin
tocar los otros, respaldo y volver, aviso de memoria); evidencia en `ESTADO_ACTUAL.md` arriba. Lo publicado de Fran
quedó igual (SHA-1). Piezas nuevas (todas en `docs/14-mapa.md`): `tienda/mundos.py`, `MinecraftServer\tienda\mundos.json`,
`publicado\mundo-<id>.json`, `respaldos\`, `apartados\`; en `armar.py`: `armar(mundo=, nuevo=)`, `publicar(mundo=)`,
`sincronizar_server(mundo=)`, `--mundo`/`--nuevo`; en `tienda.py`: `/api/mundos`, `POST /api/server/<id>/prender|apagar`,
`POST /api/mundos/<id>/volver`; en `cliente.py`: `probar(server=, entro=)` (entrar a un server).

Retome de S3:

```
Paso 0: .\cascada.ps1 minecraft-amigos -Necesidad diseno -Sistema juegos-pc (S3 toca las dos maquinas); leer lo que pida.
Leer: docs/14-mapa.md entero (§2 es el contrato que usa el programa: mundos.json, /api/mundos, /pack/mundo-<id>.json,
prender/apagar, volver, /api/armar), docs/13-concepto-sistema.md §1-§2 y §6 idea 6 (RAM en tres opciones),
docs/10-requisitos.md L1-26, L1-27, L1-30, L1-31, L1-35, L1-36 con su rationale, tienda/lanzador/Lanzador.cs entero y
tienda/sincronizar.ps1. NO releer mundos.py/armar.py: estan en verde (python tienda/probar_tienda.py --mundos).
Fase: 3 (NASA Phase C). S3 -- Minecraft.exe FUNCIONAL (la estetica despues, en otra sesion):
 1. Jugar: la lista de mundos sale de GET /api/mundos (no mas mundos fijos en Lanzador.cs); quien juega y RAM en tres
    opciones (Liviano/Normal/A fondo); Jugar = POST /api/server/<id>/prender (si responde 409, mostrar el aviso de
    memoria) + poner al dia la instancia del mundo contra /pack/mundo-<id>.json (lo de sincronizar.ps1, adentro del
    programa) + abrir Prism directo al server. L1-26 (15 s sin cambios), L1-50 (solo los mods de ese mundo).
 2. Avanzado plegado (L1-31): crear mundo (POST /api/armar {nuevo}), volver al de ayer, apagar servers.
 3. Autoactualizacion (L1-36): /api/programa y /programa/Minecraft.exe en tienda.py.
 4. Un acceso por maquina (L1-35) en note y PC; recien ahi se vacia 'legado' de mundos.json (Apretundo y conejito) y
    las instancias pasan a leer mundo-<id>.json (comando-previo.ps1 -Pack .../mundo-<id>.json).
 5. Instancia de un mundo nuevo: hoy 'instancia' es null para los creados; el programa la crea (crear-instancia.ps1).
Cierra con: Male entra desde la PC con un doble clic (captura de Fran) -- fila S3 del mapa.
Motor: Opus, esfuerzo alto, sin fan-out. TOPE DE FRAN: semanal <= 80 %; al 75 %, commit + push + retome aca y cortar;
al 50 % de contexto, retome y cortar. Lo publicado de Fran (Apretundo, Mundo conejito) queda igual: SHA-1 antes y despues.
```

Pendientes que deja S2 (no bloquean S3): los respaldos no se podan (crecen con cada cambio; los mundos de hoy pesan
13-17 MB); el respaldo con el server prendido se hace «en caliente» (marcado en `respaldo.json`); `/pack/archivos/` sirve
sólo los jars que no están en Modrinth (la biblioteca entera es S5).

## Antes (2026-11-30, noche): S1 cerrada en verde — sigue S2

S1 (el motor) terminada: `probar_tienda.py --barreras` 8 de 8; Apretundo publicado con las dos pruebas en 227 s;
catálogo en 12,5 s. Evidencia en `ESTADO_ACTUAL.md` arriba. Lo publicado de Fran quedó igual (SHA-1 antes y después).
Piezas nuevas (todas en `docs/14-mapa.md` §1): `tienda/red.py`, `tienda/jars.py`, `tienda/cliente.py`,
`tienda/datos/choques.json`; en `armar.py`: `al_cache_todos`, `choques_de`, `barrera_jars`, `probar(tick, datapack)`,
`armar(cliente, tick, hasta="jars", saltear_*)` (los `saltear_*`, `sin_*` y `datapack` son sólo para sabotajes).

Retome de S2:

```
Paso 0: .\cascada.ps1 minecraft-amigos -Necesidad diseno -Sistema juegos-pc (S2 toca servers); leer lo que pida.
Leer: docs/14-mapa.md entero (§2 es el contrato que S2 fija: mundos.json y la API), docs/13-concepto-sistema.md §6c
(mundos sin limite), docs/10-requisitos.md L1-38, L1-49 a L1-52 con su rationale, tienda/armar.py (PROPIOS,
sincronizar_server, publicar, activar) y tienda/tienda.py. NO releer jars.py/cliente.py: estan en verde.
Fase: 3 (NASA Phase C). S2 -- mundos y servers:
 1. MinecraftServer\tienda\mundos.json (la Casa es duena): migrar lo que hoy es PROPIOS de armar.py (conejito :25570)
    y el server de la tienda (Apretundo, combo todo, :25568); Vegeta, juntada y bmc5 como 'congelado'. tienda/mundos.py.
 2. Un server por mundo: publicar(mundo) escribe pack/mundo-<id>.json (formato de lista.json) y deja lista.json
    como hoy hasta que S3 cambie el programa (no romper Minecraft.exe ni las instancias de las dos maquinas).
 3. Crear mundo (L1-51): combo + nombre -> carpeta, puerto libre, server propio; respaldo antes de cada cambio y
    'volver al de ayer' (L1-38); cambiar un mundo no re-prueba los otros (L1-49); traer solo los mods del mundo
    elegido (L1-50); avisar memoria (L1-52: libre < server + 2 GB).
 4. La API del mapa §2 en tienda.py (/api/mundos, /pack/mundo-<id>.json, prender/apagar, POST /api/armar, /api/estado).
 5. Sabotajes en probar_tienda.py: un mundo cambiado no toca el SHA-1 de los otros; prender sin memoria avisa;
    volver al de ayer deja la lista igual a la del respaldo. Control: crear un mundo de prueba por la API, entrar
    (prueba de cliente con --server) y borrarlo (apartarlo, no borrar).
Cierra con: crear un mundo nuevo por la API y entrar; cambiar uno sin re-probar los otros (fila S2 del mapa).
Motor: Opus, esfuerzo alto, sin fan-out (contrato entre piezas). TOPE DE FRAN: semanal <= 80 %; al 75 %, commit +
push + retome aca y cortar; al 50 % de contexto, retome y cortar. La suite --barreras tarda ~15 min.
Lo publicado de Fran (Apretundo, Mundo conejito) queda igual al terminar: comparar SHA-1 antes y despues.
```

Pendientes que deja S1 (no bloquean S2): cronometrar una publicación con el cache frío (descargas en paralelo); el
rango de versión de las dependencias es aviso, no bloqueo (12 falsos en el Todo).

## Antes (2026-11-30, noche): S1 a medias — retome (ya hecho)

```
Fase: 3 (NASA Phase C). Sigue S1 -- lo que falta:
 1. tienda/cliente.py (L1-24): instancia de prueba "Prueba cliente 1.21.1" en %APPDATA%\PrismLauncher\instances
    (mmc-pack como crear-instancia.ps1, SIN PreLaunchCommand ni JoinServer), mods = los de lado != server de la
    seleccion por hardlink desde el cache; prismlauncher --launch "<inst>" --profile fran (NO matar Prism: jugar.ps1 lo
    mata, aca no); esperar "Game took" en logs/latest.log (tope ~280 s), +10 s, buscar "Caught exception during event"
    en logs/debug.log (leccion: no en latest.log); cerrar el java cuyo comando nombra la carpeta de la instancia.
 2. En armar(): server de prueba y cliente en dos hilos; publicar solo si los dos dan verde (L1-02: <= 360 s).
 3. L1-37: spark (esta en el catalogo) SOLO en prueba/mods; tras Done esperar 60 s y mandar "spark tps"; parsear
    "Tick durations ... 1m" (spark da min/mediana/95%/max, no promedio: usar la mediana y decirlo); > 30 ms rechaza.
    Sabotaje Deeper Dark: el freno vive en pack/datapacks/vegeta-optimizacion (1.21.4); para 1.21.1 hace falta un
    datapack de prueba con una funcion de tick que recorra miles de entidades (como Deeper Dark sin el freno).
 4. probar_tienda.py: sumar S5 choque Cosmicore+Galosphere, S6 dep no declarada (hechizos, sin_curado_deps,
    sin_proveedor=irons_lib), S7 incompatible (Reese's+API, saltear_choques), S8 cliente Cosmicore+Galosphere
    (saltear_choques, rojo por "Caught exception"), S9 tick Deeper Dark; controles: combo todo y granja-bichos
    publican en verde; la suite ya guarda y devuelve publicado\ (hash al final). El script de prueba rapida de
    las barreras 1-2 esta en el scratchpad de esta sesion (barreras12.py): pasarlo a la suite.
 5. Cronometrar la publicacion de Apretundo (combo todo) con las dos pruebas: <= 360 s; con cache frio, medir
    las descargas en paralelo.
Motor: Opus, esfuerzo alto, sin fan-out (diseno de pruebas con sabotaje). Plan Pro: mirar get_usage antes de
cada tramo caro (servers, prueba de cliente, catalogo, la suite ~25 min). TOPE DE FRAN (2026-11-30): el uso
SEMANAL no pasa del 80 % («como mucho podemos llegar al 80 por ciento de uso semanal, mientras avanza
tranquilo»); al 75 % semanal: commit + push, retome aca, y cortar. Al cortar S1 el semanal estaba en 61 %.
Despues de S1 en verde: ESTADO + HANDOFF con el retome de S2 (fila S2 del mapa) + auditar-sesion.py.
```

## Antes (2026-11-30, noche): concepto aprobado, fase 3 abierta, fabricación en sesiones

Fran: «me gusta el concepto, mandale y hacelo, organizate todo para saber dónde buscar cada cosa […] me importa lo
funcional del .exe, después ajustamos la estética»; «dedicaremos más sesiones, que salga bien». Requisitos v0.4 en
línea base; `PDP.md` fase 3 abierta; el índice y el orden de las seis sesiones (S1 a S6) están en `docs/14-mapa.md`.
**Sigue S1 — el motor** (ver la fila S1 del mapa).

## Antes (2026-11-30, tarde): el sistema repensado — esperando el sí de Fran

- Concepto y arquitectura en `docs/13-concepto-sistema.md`; investigación con fuente en `docs/12-investigacion-sistema.md`;
  requisitos v0.4 (borrador) en `docs/10-requisitos.md`. Nada se fabricó: el concepto pide el sí de Fran (y su
  respuesta sobre los indicadores por aspecto). **Mundos sin límite** (Fran, 2026-11-30: R-06, L1-49 a L1-52,
  `13-concepto-sistema.md` §6c): la propuesta de «tres vivos» quedó descartada.
- Indicadores por aspecto (pedido de Fran traído por la sesión «Vegeta world loading issue»): N-18, L0-20, L1-39 a
  L1-48 y `13-concepto-sistema.md` §6b. La página para aprobar todavía no los muestra.
- Con el sí, el orden es `13-concepto-sistema.md` §11: (1) catálogo en lote + descargas en paralelo + lectura de jars +
  `choques.json` (spikes 2 y 3 del §10), (2) registro de mundos, (3) Minecraft.exe nuevo, (4) instalador y `.mrpack`
  después del spike de AutoModpack, (5) combos de entrada.
- Medido: `POST /v2/version_files/update` resuelve los 376 SHA-1 en 2,0 s (de a uno: 14,2 s por mod).
- AutoModpack (lo leído, sin medir): una instancia guarda los packs de varios servers; 1 reinicio la primera vez; los
  mods extra del jugador siguen cargando; sin internet y 200+ mods: no documentado → spike.

## Antes (2026-11-30, 15:46): Apretundo andando en las dos, Mundo conejito, .exe por versión

Registro mínimo a pedido de Fran (sin tokens): **falta** pasar esto a ESTADO, lecciones y auditoría.

- Arreglos (L1-02, L1-03, L1-06): `sin_dep` para `sodium-options-api` (pedía Reese's); `lado_por_jar` manda al cliente
  los mods con sonidos o bichos propios (Luminous Monsters: «registries with unknown keys»); Celestria fuera
  (crasheaba al entrar). Medido: note y PC adentro de Apretundo > 100 s sin crash.
- **Mundo conejito** = combo `granja-bichos`, nivel `mundo-granja-bichos`; la note entró (89/89 mods).
- `armar.py --activar <combo>` cambia de mundo sin re-probar (usa `publicado/combo-<id>.json`; tras tocar
  `curado.json`, rearmar con `--combo`). `sincronizar.ps1` recupera los mods apartados; la copia de cada instancia
  (note y PC) está actualizada. Minecraft.exe nuevo en las dos.
- Sin verificar: Vegeta en esta sesión, el .exe abierto en la PC, y que el server de prueba no detecta fallos que
  aparecen recién del lado del cliente (los tres de hoy).

**16:00 — Mundo conejito con espacio y server propio** (puerto 25570, `tienda\server-conejito`, instancia «Conejito
1.21.1» en note y PC, pack `combo-granja-bichos.json`; ya no comparte con Apretundo). La note entró (L1-02, L1-03).
Tras tocar la combinación: `armar.py --combo granja-bichos` y después `--activar todo`. Falta entrar desde la PC.

## Lo anterior (2026-11-29, 23:30): todo cerrado; Vegeta arreglado, Apretundo arreglado, Minecraft.exe

- **Vegeta:** CorgiLib 6.0.0.3 en el server, en «Nuevo 1.21.4» de la note (por `armar_pack.py` con la fija) y de
  la PC (mismo SHA-1). Medido: server arriba con 6.0.0.3, Chunky generó 2601 chunks alrededor de (-380, 3250) con
  **0** `NoSuchMethodError`, y el `stop` ahora termina en 3 s. El apagado de las 22:30 se había colgado (el chunk
  roto): se guardó desde adentro con `herramientas/jvm/SaveAgent` («Saving chunks» en las 4 dimensiones) y recién
  ahí se cerró. Respaldo previo: `MinecraftServer\respaldos\agus-world-2026-11-29-antes-corgilib`.
- **Apretundo:** la causa del cuelgue en Mojang era Galosphere tirando `ClassCastException` contra el caballo
  traslúcido de **Cosmicore** al final de la carga (`debug.log`); el juego quedaba con `gameLoadFinished=false`.
  Confirmado: sin Cosmicore llega al menú. Sacado de la carta «Más para el espacio» en `curado.json` y
  republicado el combo Todo (`armar.py --combo todo`, log en `MinecraftServer\tienda\publicar-todo-sin-cosmicore.log`).
- **Minecraft.exe** (`tienda/lanzador/`, se compila con `compilar.ps1`): elegir mundo y quién juega (las cuentas sin
  conexión de Prism de esa máquina), estado del server con quién está adentro, prender/apagar (note), respaldar el
  mundo, tienda, carpeta del juego. Instalado en `MinecraftServer\lanzador\` (note) y `C:\Games\_scripts\` (PC),
  acceso «Minecraft (elegir quien juega)» en `Escritorio\Juegos\Minecraft` de las dos. En la PC, por defecto
  **deadshot1234** (Agus); también en `jugar.ps1` y en las tareas `mc-abrir-*`.

## Antes (2026-11-29, 22:30): en Vegeta los chunks dejaron de cargar — arreglo listo, falta reiniciar el server

Causa (**probable**): a las 21:35 un hilo de generación del server reventó con `NoSuchMethodError
RandomTickScheduler.scheduleRandomTick` (Oh The Biomes We've Gone 3.2.5 generando un lago grande). **Confirmado**
con javap: CorgiLib 1.21.4-6.0.0.5-SNAPSHOT lo renombró a `corgilib$scheduleRandomTick`; la 6.0.0.3 tiene el que
BWG llama. Sólo BWG depende de CorgiLib (pide ≥6.0.0.0). Con el server ocioso (0,8 núcleos) y los jugadores
esperando chunks, la generación quedó trabada alrededor de ese chunk. Listo: el jar 6.0.0.3 (SHA-1 50a9ec83…) en
`MinecraftServer\agus-1.21.4\pendiente-reinicio\` con su LEEME; `agregar.txt` lo fija (`corgilib==…`) y
`armar_pack.py` ahora acepta `slug==version`. **Falta, con el server apagado:** el cambio de jar y arrancar; con los
clientes cerrados, `armar_pack.py` sobre «Nuevo 1.21.4» de la note y la PC (el cliente no genera mundo: no apura).
El efecto a ver: que la zona (z≈3000-3500) cargue y que el log no repita el `NoSuchMethodError`.

## Antes (2026-11-29, ~18 h): Vegeta jugándose; Apretundo cuelga al cargar

Fran y su hermano entraron a **Vegeta** (server `agus-1.21.4` prendido en la note, 148 mods). Detalle en
`ESTADO_ACTUAL.md`, bloque «a la tarde». El server de la tienda (Apretundo) quedó apagado.

**Primero, al volver: Apretundo se cuelga en la pantalla de Mojang** (barra llena, sin error) en las dos máquinas.
1. En la note, con Prism cerrado: sacar de `options.txt` de `Tienda 1.21.1\.minecraft` las texturas sumadas hoy
   (copia en `options.txt` sin `.antes`: no había antes) y abrir sin `--server`. Si llega al menú, es una textura.
2. Si no: por mitades de mods (en una copia de la instancia, NO en el pack publicado), 3 min por vuelta.
3. Después de arreglar: `armar.py --combo todo` para que lo publicado salga de `curado.json` (hoy `publicado/lista.json`
   está editado a mano: copia en `lista.json.antes-20261129-arreglo-cliente`) y **una prueba de cliente** antes de
   decir «probado» (el server arrancando no prueba al cliente).
4. Tareas de la PC creadas: `mc-abrir-apretundo` y `mc-abrir-vegeta` (abren el juego directo al server).

## Antes (2026-11-29, ~02:30 h): el combo «Todo (Apretundo)» publicado — HECHO

Publicado y probado el Todo (242 mods, shaders incluidos); las instancias de la note y la PC iguales al pack (203/203).
Detalle en `ESTADO_ACTUAL.md`, bloque del 2026-11-29. La note quedó apagada (server de la tienda con `stop`).
Para jugar: en la note `tienda\iniciar-server-tienda.bat` y después `tienda\preparar-prism.ps1` (abre Apretundo con
«fran»); en la PC Prism > Apretundo 1.21.1 > Jugar (cuenta APRETIN1). Pendiente, en orden:
1. Bro 1.21.1 (Kevin y amigos): un segundo canal publicado (`publicado/bro/lista.json`) y su server; el paquete de
   Kevin hoy apunta al canal principal.
2. En la PC: renombrar «Nuevo 1.21.4» a «Vegeta 1.21.4» y apartar Better MC 5, Tienda 1.21.4 y Vegeta 26.2 (con
   Prism cerrado y sin Joaqui jugando).
3. `biblioteca.py`: copiar también los zip de shaders y texturas (390/396).
4. Ver por qué se paró el server de la tienda a las 02:22 durante `probar_tienda.py` (hipótesis).

## Antes (2026-11-27, ~03 h): la tienda para las dos versiones — HECHO

La tienda arma 1.21.1 NeoForge (`:8765`) y 1.21.4 Fabric (`:8766`, `TIENDA_VERSION=1.21.4`) con el mismo código;
requisitos v0.3 (N-09, L0-09, L1-20). Lo medido está en `ESTADO_ACTUAL.md`, bloque «la tienda en dos versiones»; el
cuadro de las dos versiones, en `tienda/LEEME.md`. Las dos máquinas quedaron **apagadas** a pedido de Fran, con el
server del mundo con Agus cerrado con `stop` (mundo guardado). Lo que sigue es de Fran:
1. Probar la página 1.21.4: `tienda/abrir-tienda-1.21.4.bat`, elegir una combinación y confirmar; después
   `iniciar-server-tienda-1.21.4.bat` y Prism > «Tienda 1.21.4» > Jugar (en la note y en la PC ya está creada).
2. El mundo con Agus **no** es de la tienda: se sigue con `pack/agregar.txt` + `armar_pack.py` (instancia
   «Nuevo 1.21.4», server `agus-1.21.4`, puerto 25566). Sin RCON: se apaga con `stop` en su ventana o con
   `herramientas/escribir-en-consola.ps1 -Proceso <pid del java>`.
3. Si un mod nuevo de la 1.21.4 no arranca: leer el motivo (`Immediate reason` de Fabric, ya sale en la página);
   si pide un cargador más nuevo, se sube `cargador_version` en `tienda/perfil.py` (y `-FabricLoader` de
   `crear-instancia.ps1`) y se corre `python armar.py --preparar-fabric`; si pide en el server un mod que Modrinth
   marca de cliente, va a `lado_forzado` de `datos-1.21.4/curado.json`.

## Lo de antes (2026-11-27, madrugada): el mundo 1.21.4 con Agus, en la notebook — HECHO

Fran y Agus jugaron en `C:\Users\frans\MinecraftServer\agus-1.21.4` (puerto 25566) con la instancia «Nuevo 1.21.4»
(100 jars) — ver `ESTADO_ACTUAL.md`, bloque del 27 a la madrugada.

## Lo de antes (2026-11-26): los 52 nuevos arrancan — HECHO

Los pasos 1-3 del bloque de abajo están hechos y medidos (`ESTADO_ACTUAL.md`, bloque «2026-11-26»). Lo que sigue
es de Fran: el punto 2 de «Arrancá por acá (mediodía)», abajo (cuentas sin conexión en Prism, elegir una
combinación en la tienda, jugar con Kevin). La deuda del punto 4 (formato de `curado.json`) sigue abierta.
Un mod nuevo que no arranca por «requires X»: mirar si X está en `prueba/mods`; si falta, va a `deps_faltan`
de `curado.json`.

## Lo de antes (2026-11-25, 18:20, desde la sesión de juegos-casa; Fran: «termina ahora y deja para despues»)

La tienda creció a 86 cartas con subsectores, conejos y fotos desplegables (ver `ESTADO_ACTUAL.md`, bloque «a la
tarde»); la página nueva ya está sirviendo (tienda reiniciada minimizada). **Primero, al volver:**

1. Arreglar las dos dependencias que frenan el arranque: sumar `{"slug": "irons-lib"}` a `extras` de
   `tienda/datos/curado.json` (o la versión que pida `irons_spellbooks`: ≥ 1.21.1-2, < 1.21.1-3) y llevar Patchouli
   a ≥ 1.21.1-93 (está fijada por Better MC 5: `python catalogar.py --ultimas` la sube, o sacar «hamsters»).
2. Repetir la prueba de los 52 nuevos juntos SIN publicar, desde `tienda/`:
   `python probar_sin_publicar.py nuevas datos\cartas-antes-2026-11-25.json` (también `combo:<id>` o
   `cartas:a,b`). Resuelve, baja al cache y corre `armar.probar` sin `publicar`, y mide que `publicado/lista.json`
   no cambie. Si no arranca, partir en mitades hasta dar con el mod.
3. `python tienda/verificar_cartas.py --sabotaje` (verde y rojo) y `python tienda/biblioteca.py` (L1-11: los jars
   nuevos a la PC, por familia).
4. Deuda: `curado.json` se reescribió con `json.dump` y perdió su formato compacto (una carta por bloque): se
   lee igual, pero el diff es grande. Si molesta al editar a mano, volver al formato con un volcador propio.

### Si hay que abrir un chat nuevo (2026-11-25, 18:20)

```
Proyecto minecraft-amigos (claude-acceso), fase 2 (Fase C/D: la tienda de mods). Tarea: que los 52 mods nuevos
de la tienda arranquen.
0. En la PC el perfil se carga solo; en otra maquina: bash .claude/nube/traer-perfil.sh y leer lo que lista.
1. .\cascada.ps1 minecraft-amigos -Necesidad ninguna  y leer lo que pida; despues HANDOFF.md (bloque "Lo ultimo")
   y tienda/LEEME.md. No leer docs/fase-2-tienda.md entero.
2. La fase 2 la cierra Fran jugando con Kevin (PDP §4); esta tarea es una pieza: los 52 nuevos arrancan juntos.
3. Sonnet, esfuerzo medio, sin agentes: es arreglar dependencias y probar.
4. Maquina: tienda.py corriendo minimizada en :8765 (notebook) con la pagina nueva; cache y server de prueba en
   C:\Users\frans\MinecraftServer\tienda\; publicado: Aventura minecraftera (no se toco).
5. Resuelto: 86 cartas, 25 subsectores, fotos (verificar_cartas.py VERDE, sabotaje ROJO), catalogo 353 proyectos.
6. Primer comando (desde tienda/): python probar_sin_publicar.py nuevas datos\cartas-antes-2026-11-25.json
7. Efecto esperado hoy: "NO ARRANCO: ... irons_lib ... patchouli ..."; despues del arreglo: "ARRANCO; publicado igual".
```

## Arrancá por acá (2026-11-25, mediodía)

1. Lo hecho y medido está en `ESTADO_ACTUAL.md` (bloques «La tienda» y «Lo nuevo del 2026-11-25 al mediodía»);
   el índice de archivos, `tienda/LEEME.md`. L1-11, L1-12 y L1-13 quedaron verificados hoy.
2. Lo que falta es de Fran (la fase la cierra él): (a) en Prism de cada máquina, Cuentas > Agregar sin
   conexión (note: la suya; PC: «Kheven»); (b) «Tienda de mods» en la note, elegir y confirmar; (c) «Server de
   la tienda» (prende server y pack); (d) Prism > «Tienda 1.21.1» > Jugar en la note y en la PC: después,
   `tienda/verificar-instancia.ps1` en cada una tiene que salir 0; (e) Kevin con `paquete-kevin.zip`.
   Con el juego abierto, la sesión mide L1-14 (spark, `/spark tps`) y L1-15 (menú con 8 GB).
3. Ideas pensadas y no hechas (shaders por combinación, packs de cielo, «Espacio B» con Stellaris): en
   `docs/mc-tienda-hallazgos.md` (ya en el repo y nombrado en el contrato).

## Lo de antes (2026-11-24, fase 2 sin construir)

Son las sesiones 4 y 5 del plan de `proyectos/ingenieria/juegos-casa/HANDOFF.md` (Sonnet, esfuerzo
medio, sin agentes). Leer `docs/10-requisitos.md` y `docs/fase-2-tienda.md` enteros. Antes: que la
notebook tenga lugar (la sesión 2 de juegos-casa pasa las ISOs de PS2 a la PC).

- **Sesión 4 — la tienda**: packwiz (no tiene releases: se compila con Go, `winget` está autorizado) y
  `packwiz-installer-bootstrap.jar` (releases de GitHub); el catálogo de mods de 1.21.1 NeoForge desde la
  API de Modrinth, filtrando por versión y cargador (`?loaders=["neoforge"]&game_versions=["1.21.1"]`),
  con descripción en criollo y familia; las combinaciones de `fase-2-tienda.md` §4; la página local; el
  server de prueba y los dos sabotajes (Tough As Nails bloqueado; un mod de otro cargador que no publica).
- **Sesión 5 — el server y las instancias**: server NeoForge 1.21.1 en la notebook sincronizado por
  packwiz (lado server); instancia en la notebook y en la PC con el comando previo de packwiz-installer;
  el paquete de Kevin preparado (su notebook no está a mano).

Lo que no se toca: el server 1.21.4 (`C:\Users\frans\MinecraftServer\juntada`) y sus mundos.

## Lo de la fase 1 (historia: la juntada 1.21.4)

Medir si el server está vivo antes de creerle a este archivo:
`python proyectos\ingenieria\minecraft-amigos\herramientas\rcon.py list`
(si no conecta, el server está apagado: `C:\Users\frans\MinecraftServer\juntada\iniciar-server.bat`).

## Lo que quedó a medias

- El server quedó corriendo **oculto** (sin ventana), lanzado por la sesión,
  con Chunky pregenerando radio 1200. Para apagarlo: `rcon.py stop`. Para el
  uso normal, Fran lo abre con `iniciar-server.bat` (con ventana; se cierra
  escribiendo `stop`). No abrir el .bat con el oculto corriendo: el puerto choca.
- Nadie se conectó todavía desde otra PC: la fase no está cerrada.
- **En la PC de Fran (usuario `Fran`, donde juega Agus)** quedó hecho el runbook
  `docs/actualizar-instancia-pc.md` pasos 1-4 y 6. Falta el **paso 5**: entrar al
  juego. Dos cosas a mirar antes:
  - Había un cliente de Minecraft corriendo desde 02:59 con el set de mods
    **viejo**. Hay que cerrarlo y relanzar, o va a dar mismatch contra el server.
  - El server quedó **arrancado con ventana** (`start.bat`, con `pause`): se apaga
    escribiendo `stop` en esa ventana. `enable-rcon=false` en este server, así que
    `rcon.py` **no** sirve acá (sí en el de la notebook).

## Lo que NO hay que volver a intentar

- Los mods de la tabla "Callejones" de `ESTADO_ACTUAL.md`: no existen para Fabric 1.21.4.

## Datos que no se pueden aproximar

- MC 1.21.4, Fabric loader 0.19.3, installer 1.1.2. Java: `%APPDATA%\PrismLauncher\java\java-runtime-delta` (21.0.7).
- Server: `C:\Users\frans\MinecraftServer\juntada`, puerto 25565, RCON 25575 (clave en `rcon-password.txt` ahí, no en el repo).
- IP ZeroTier del host: 10.147.20.2. Red: "Red de franquiito".
- Paquete: `C:\Users\frans\MinecraftServer\paquete-amigos` (zip 191 MB) = Drive privado `Mi unidad/Minecraft/La Juntada`.
- Op: `Fran`.
- **La PC (usuario `Fran`, no `frans`)**: instancia
  `%APPDATA%\PrismLauncher\instances\Nuevo 1.21.4` (79 jars) y server
  `C:\Users\Fran\MinecraftServer_1.21.4` (62 mods), **puerto 25566**, RCON 25576
  pero `enable-rcon=false`. Java del server: `C:\Program Files\Java\jdk-21`.
  `C:\Users\Fran\MinecraftServer` (puerto 25565, 1 mod, mundo sin tocar desde
  julio) **no** es este server: es el viejo, no confundirlos.
  Los 2 jars que la PC tenía de más y el pack no (`entity_model_features`,
  `entity_texture_features`) quedaron en
  `instances\Nuevo 1.21.4\mods_fuera_de_pack\` — no se borraron.

## Si hay que abrir un chat nuevo

Proyecto minecraft-amigos, fase 1. Leer `ESTADO_ACTUAL.md` y este archivo;
primer comando: `rcon.py list`. Sonnet, esfuerzo bajo: es operación, no diseño.

## 2026-11-29 ~18:30: Jugar Vegeta.bat y Jugar Apretundo.bat

En el Escritorio de la note y de la PC (llaman a `tienda/jugar.ps1`; en la PC, copia en `C:\Games\_scripts`). En la note prenden el server si esta apagado y abren el juego directo al mundo; en la PC esperan el server de la note. A Apretundo se le apagaron las texturas sumadas hoy (queda Fresh Animations): primer sospechoso del cuelgue. Lo prueba Fran; si sigue colgado, lo siguiente es por mitades de mods.


Los lanzadores son `Jugar Vegeta.vbs` y `Jugar Apretundo.vbs` (sin consola), en `Escritorio\Juegos\Minecraft` de las dos maquinas. No los arma el indice de juegos-casa: si `indice.py generar` los mueve o los marca, sumarlos al catalogo (entrada minecraft) y no rehacerlos a mano.


Apretundo sin las texturas nuevas SIGUE colgado en Mojang con la musica sonando (o sea, llego al menu y la pantalla de carga no se va). Se apagaron los shaders (enableShaders=false en iris.properties de las dos). Si sigue: por mitades de mods, en una copia de la instancia.



## 2026-11-30 ~00:20: Vegeta en la base

El server de Vegeta se atrasa 10-14 s cada medio minuto con los dos adentro; con jstack, la mitad del tiempo del server son funciones de datapack que corren cada tick con selectores @e y lecturas de NBT (sin identificar cual: buscar tick.json en los jars del server). En la base hay 72 entidades a 48 bloques. Fran pidio solo calidad grafica: en la note se sumo Faithful 32x (1.21.4, SHA-1 afd81fdd..., Modrinth) abajo de Fresh Animations, Better Leaves y Fancy Crops; options.txt con copia en options.txt.antes-faithful.


## 2026-11-30 ~00:40: Vegeta destrabado y con enemigos

Causa del lag en la base: Deeper Dark recorria las 2434 entidades ~69 veces por tick. Arreglo sin tocar el jar: datapack del mundo pack/datapacks/vegeta-optimizacion (copiado en world/datapacks): su main corre entero si alguien esta en su dimension y si no cada 10 ticks; los chequeos de inventario solo con un fragmento de eco en la mano. El atraso bajo de 21 s a 2 s y el stop tarda 2 s. Ojo: el tick.json del datapack reemplaza la lista (battle_towers, true_ending, vegeta_opt): si se suma un mod con funcion de tick, agregarla ahi. Config de Photon, radar de Xaero y EMF por herramientas/vegeta-config.py en note y PC (copias .antes-vegeta-config). Mods: Ender Zoology (server y las dos instancias) y SIHYWTCAMD (solo server), bajados con SHA-1 a mano porque armar_pack tardaba demasiado: falta correr armar_pack para que el manifiesto los registre.

Adenda 2026-12-05 (V2): hechos (a) y (b): probar_semaforo.py 6 de 6 (ini con mundo inexistente y con basura: AVISO sin reventar; disco libre en el semaforo; la note tiene 13 GB libres). Programa publicado FDBF6F083B. Quedan (c) dos programas, (d) por inspeccion, (e) sin medir, y el Doctor del cliente.

Adenda 2 (2026-12-05, manda sobre el bloque de arriba): (c) HECHO: Mutex 'MinecraftCasa-Lanzador' en Main; el segundo trae al frente al primero y sale; tras ponerse al dia el nuevo arranca con --actualizado y espera el Mutex hasta 10 s. tienda\probar_unico.py 3 de 3 (U1, U2 control, U3 el Mutex tomado por otro proceso). Publicado 2A19CF437E. (d) por inspeccion: Jugar() pregunta y cierra javaw y Prism antes de tocar la instancia. (e) ZeroTier caido: sin medir (pide bajar ZeroTier en la PC); se mide con el doble clic de Male. Queda de V2 sin Fran: el Doctor del cliente (punto 2 del retome). Despues, lo de Fran y el banco (punto 3).
