# Un mundo, dos Casas: prenderlo desde la note o la PC sin que se parta en dos

**2026-12-24.** Pedido de Fran: «investigá cómo hacer para que esta note o la PC puedan abrir el mismo server sin
divergencias, independientemente […] un mecanismo donde no haya divergencias y pueda prender o apagar el server en
cualquier dispositivo mío».

## 1. Lo que ya resolvieron otros (búsqueda externa, 2026-12-24)

| Qué | Cómo evita que el mundo se parta | ¿Sirve acá? | Fuente |
|---|---|---|---|
| **SharedWorld** (mod, 8 mil descargas, abierto) | el mundo vive en Drive o S3; hay un solo anfitrión por vez; cada turno lleva un **número que sólo sube** (`runtime_epoch`) y un permiso; si el anfitrión muere, avisa «cierre sucio» | **No**: exige cuenta de Mojang («offline or cracked launchers don't work») y es para mundos de un jugador, no para un server | [web](https://sharedworld.net/), [Modrinth](https://modrinth.com/mod/sharedworld), [código](https://github.com/pmarinroig/sharedworld) |
| **CraftSync** (programa de Windows) | candado mientras alguien juega; sube **sólo lo que cambió** (5 a 50 MB por media hora de juego) | No: exige el launcher de Modrinth y OneDrive. La cifra de lo que cambia sirve para estimar | [GitHub](https://github.com/Jackrispy/CraftSync) |
| **World Share** (mod, beta) | versión numerada en la nube: si la tuya es vieja, no te deja jugar; frena si alguien jugó y no subió | No: un jugador por turnos, sin server | [Modrinth](https://modrinth.com/project/yB4wqDdL) |
| **McDecentralize** (rclone) | nada: «Synchronization can delete your local changes, make sure that you are not ahead» | No: el orden queda en la memoria de las personas, que es lo que falla | [GitHub](https://github.com/PanJohnny/McDecentralize) |
| **Syncthing** sobre la carpeta | nada: si los dos escriben, deja archivos «conflict» | No: dos copias vivas de los `.mca` es la receta de un mundo roto | [foro](https://forum.syncthing.net/t/risk-of-minecraft-world-corruption-when-syncing-between-two-devices/26185) (leído por el buscador) |
| **Candado con número** (Kleppmann) | un candado solo no alcanza: el que se durmió con el candado en la mano despierta y escribe. Cada turno lleva un número creciente y el que quedó atrás se rechaza | **Sí, es la base** | [artículo](https://martin.kleppmann.com/2016/02/08/how-to-do-distributed-locking.html) |

`session.lock` de Minecraft no ayuda: sólo ve otro server **en la misma máquina**.

## Conclusion

Ninguno sirve tal cual (cuentas sin conexión, server dedicado con NeoForge, dos máquinas propias), pero los que andan
bien coinciden en tres cosas y eso se construye: **un solo anfitrión por vez, un número de versión que sólo sube, y el
que tiene una copia vieja no puede abrir**. Los que confían en que la gente se acuerde de sincronizar pierden mundos.
Con dos máquinas y sin un tercero que recuerde, **es imposible** abrir con la otra apagada y estar seguro de tener lo
último: hace falta un lugar siempre prendido (Drive) que guarde el testigo y la última copia.

## 2. El mecanismo: un testigo, como en la posta

Cada mundo tiene **un solo testigo**. Sólo la máquina que lo tiene puede prender el server. El testigo lleva un número de
**turno** que sube cada vez que el server se prende.

- **Pasar el testigo es pasar el mundo.** La máquina que lo pide baja de la otra los archivos que cambiaron, los verifica
  uno por uno (SHA-1), los pone en su lugar y recién entonces la otra se lo cede. Al ceder, la otra **deja de poder
  prender**. En el medio del pase puede no tenerlo nadie; nunca lo tienen dos.
- **Con el server prendido no se cede.** Si ya está prendido en la otra, no se prende otro: se entra a ese.
- **Si la otra no contesta y tiene el testigo, no se prende**, y se dice cuál lo tiene y desde cuándo.
- **Con Drive** (§5): al apagar el server, el mundo sube y el testigo queda en Drive; la próxima máquina, cualquiera, lo toma de
  ahí con la otra apagada.

### Lo que viaja

La carpeta del server entera (mundo, mods, configuración, permisos de jugadores, librerías) menos registros y candados.
Así los mods también son los mismos en las dos por construcción, y la PC no necesita el catálogo ni la tienda. Además, la
entrada del mundo en `mundos.json` y su lista de mods para los clientes (`publicado\mundo-<id>.json` y los jars que sirve
la Casa). **Los mods se siguen cambiando sólo en la note**: un dueño.

### Las piezas

| Pieza | Dónde | Qué hace |
|---|---|---|
| Testigo | `<raíz>\relevo\<mundo>.json` en cada máquina | `tengo`, `turno`, `abierto`, `cedido_a`, `fecha` |
| `tienda/relevo.py` | en las dos Casas | el testigo, el manifiesto con SHA-1, traer, ceder, mirar a la vecina |
| `casa.json` | `<raíz>\casa.json` | quién es esta Casa, quiénes son las vecinas y si es la que publica los mods |
| La Casa de la PC | la misma `tienda.py`, sin tienda de mods | prende, apaga, pasa y sirve la lista de mods a los clientes |
| `Minecraft.exe` | en todas | habla con la Casa que conteste, prende y apaga, y entra al server donde esté |

### Cuál máquina lo prende

1. Si ya está prendido, donde esté.
2. Si Fran eligió una en «Dónde corre», esa.
3. Automático: la note (tiene más memoria); si no contesta o no le entra en memoria, la PC.

## 3. Cómo puede fallar, y qué pasa

| Falla | Qué pasa |
|---|---|
| Se corta la red bajando el mundo | lo bajado queda en una carpeta aparte; el mundo de acá no se tocó; el testigo no se movió |
| Se corta justo al ceder | la que cedió ya no puede prender y recuerda a quién; al pedir de nuevo se completa solo |
| La note se apaga con el server prendido | el testigo queda en la note, «abierto»; la PC no prende y lo dice; la note puede volver a prender: tiene lo último |
| Alguien prende con el `.bat` de antes | `armar.sincronizar_server` mira el testigo y se niega |
| Las dos piden a la vez | cada Casa atiende de a un pedido por mundo; la que no tiene el testigo tiene que pedírselo a la otra |
| Se cambian los mods con el mundo en la PC | la note se trae el mundo antes; si la PC está apagada, no publica |

## 4. Verificación (hecha el 2026-12-24: resultados en `ESTADO_ACTUAL.md`)

`tienda/probar_relevo.py`: dos Casas de juguete en la note (puertos y carpetas propios) con un mundo chico y un server de
mentira. Se rompe cada fila de la tabla de arriba a propósito y se cuenta en cuántas máquinas quedó el testigo: **nunca más
de una**. Después, una vez, el pase real de conejito note → PC → note comparando SHA-1.

## 5. Drive como tercero (L1-58): construido el 2026-12-24

Fran lo autorizó dos veces ese día: «Sí, usá mi Drive» y, para esta herramienta, «Sí, escribí en mi Drive»: escribir y borrar
versiones viejas **sólo** adentro de `Mi unidad/Minecraft/Mundos compartidos/`, y que la Casa suba conejito sola al apagar el
server. Código: `tienda/nube.py` (hablar con Drive) y `tienda/relevo.py` (quién decide). Se prende con `python nube.py prender`,
que anota `nube` en `casa.json`; sin eso nada cambia.

**Cuando nadie usa un mundo, su testigo vive en Drive** (`para: "nube"`): la Casa lo sube sola al apagar el server y lo dice.

### Cómo se guarda

`<mundo>/objetos/<sha1>` (cada archivo una vez), `<mundo>/manifiestos/<pase>-<huella>.json` y `<mundo>/testigo/`, donde cada archivo
lleva en el nombre pase, dueño, turno y huella. Todo se compara contra el SHA-1 que calcula Drive. Quedan dos versiones; lo que
sobra se borra de verdad (la papelera ocupa cupo), y sólo lo de `objetos/` y `manifiestos/` de ese mundo. Si al Drive le fueran a
quedar menos de 1,5 GB, no sube y lo dice: un Drive lleno deja a Fran sin mails.

### Dejar y tomar

1. **Dejar.** Sube sin el candado (prender no espera: corta la subida); después, con el candado, mira que nada cambió, anota acá
   `pase+1 → nube` y recién ahí en Drive. Un corte en el medio lo deja sin dueña y se completa solo.
2. **Tomar.** Primero lo último acá (ya está, lo tiene la vecina prendida, o se baja de Drive), después el reclamo `pase+1 → yo`,
   4 s de espera y un listado: gana el que **Drive creó primero**.
3. **Sin internet, viéndose:** se arreglan entre las dos (`soltar`); son todas las que lo pueden reclamar.
4. **Sola y sin internet, con el mundo en Drive:** no abre. El programa pregunta si alguien lo abrió en la otra; con el sí de la
   persona abre «a ciegas», y al volver internet se comprueba. Si se partió, no se pisa nada: el programa pregunta con cuál seguir
   y la otra versión se guarda (en `respaldos\<mundo>\partido-*` o en `conservados/` de Drive).

### Lo que cambió del diseño al cuestionarlo

| El diseño decía | Quedó | Por qué |
|---|---|---|
| la carpeta por su nombre | por su **id**, y las de adentro las crea sólo quien tiene el testigo | **medido contra Drive:** si dos máquinas crean la carpeta a la vez, Drive hace dos con el mismo nombre, cada una reclama en la suya y ganan las dos. Una carpeta local no lo muestra |
| nada sobre scripts sueltos | un script que toca el mundo lo **retiene** (`relevo.exigir`) mientras viva; el candado vale entre procesos | ahora la Casa sube sola: podía llevarse el mundo en medio de un script |
| — | el `.bat` viejo de conejito se niega y manda a `Minecraft.exe` | entre que prepara y prende, la Casa podía subirlo |
| — | la note sin internet y sola no queda trabada | con el testigo siempre en Drive, jugar en casa sin internet dejaba de andar |

### Lo medido

- **Dos reclamos a la vez contra el Drive real: 10 carreras, un solo ganador en las 10** (separadas de 0 a 2 s).
- La llave compartida de `rclone` a veces se satura: anotar tarda 3 s, y 35 a 45 s cuando se satura (4 de 10 carreras). Prender
  espera, no falla.
- Pase real de conejito, pruebas y roturas: `ESTADO_ACTUAL.md`, 2026-12-24.

### Lo que falta, y es de Fran

1. **Una llave propia de Google para `rclone`** (`client_id`). La compartida se retira «durante 2026» sin fecha
   ([anuncio](https://forum.rclone.org/t/google-drive-and-google-photos-users-action-required/54005): al 19/9 Google seguía en
   silencio) y es la que se satura. Cuando se corte, el mundo no se pierde: queda abrir «a ciegas» en la que tenga lo último.
   Los pasos: [rclone.org](https://rclone.org/drive/#making-your-own-client-id).
2. **Que la PC entre a Drive**, con él delante: permiso `drive.file` (sólo ve lo que creó `rclone`), con **la misma** llave que la
   note: lo creado con otra no se ve (lo dice rclone.org; sin probar). Por eso (1) va antes. Hasta entonces la PC abre conejito
   sólo con la note prendida: se lo pide a ella, y anda.
