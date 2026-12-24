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
- **Con Drive** (pieza 2, apagada hasta el sí de Fran): al apagar el server, el mundo sube y el testigo queda en Drive;
  la próxima máquina, cualquiera, lo toma de ahí con la otra apagada.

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

## 5. Drive como tercero (L1-58): aprobado por Fran el 2026-12-24 («Sí, usá mi Drive»), sin construir

Diseño de la sesión que hizo el testigo; **es un diseño, nada de esto está probado**.

**Medido el 2026-12-24:** `rclone` 1.75.1 en la note, config en `C:\Users\frans\.config\rclone\rclone.conf` (pasar siempre
`--config`), remote `drive-personal` (la raíz de Mi unidad, privada; `drive-apuntes` es la PÚBLICA: nunca). Libres **6,9 GB** de
15; conejito pesa 2,4 GB. Hay una carpeta `Minecraft/` en la raíz: el mundo va adentro, en `Minecraft/Mundos compartidos/<id>/`.
`rclone` avisa que su `client_id` compartido deja de andar durante 2026: puede hacer falta uno propio (lo crea Fran).

**Cómo se guarda.** `objetos/<sha1>` (cada archivo una vez, el nombre es su huella: no se pisa nada y se retoma si se corta),
`manifiestos/<pase>.json` y `testigo/`, donde cada archivo dice en el nombre pase, dueño, turno y huella (un solo listado lo
cuenta todo). Se suben enlaces duros nombrados por SHA-1 y se comparan contra el SHA-1 que informa Drive. Se guardan pocas
versiones: el lugar es poco.

**Drive es un estacionamiento, no una máquina.** `para: "nube"` en el testigo:
1. *Dejar* (server apagado): subir lo que falta **sin tomar el candado** (prender no espera a la subida; el testigo sigue acá);
   después, con el candado, volver a mirar que el mundo no cambió, anotar acá `pase+1 → nube` y recién ahí escribirlo en Drive.
   En ese orden, un corte deja el testigo sin dueño y se completa solo; al revés quedarían dos.
2. *Tomar*: bajar lo que falta y verificarlo, escribir el reclamo `pase+1 → yo` y listar. Gana el reclamo **creado primero según
   Drive** (`--drive-use-created-date`), no el último que escribió. Hay que probar dos reclamos simultáneos contra el Drive real.
3. *Sin internet con las dos máquinas a la vista*: se ponen de acuerdo entre ellas (las dos son todas las que pueden reclamar).
4. *Sola y sin internet*: no se puede saber. Que el programa le pregunte a la persona («¿lo abrieron en la otra desde el …?») y
   lo anote; si igual se partió, al volver internet se detecta, no se pisa nada y se elige.

**Lo que ve Fran:** «Subiendo el mundo a Drive: no apagues esta máquina» y después «Guardado en Drive 13:20: ya la podés apagar».

**La PC necesita entrar a Drive.** No copiarle la llave de la note: abre TODO el Drive de Fran a quien use esa PC. Alternativa a
probar: un permiso `drive.file` (sólo ve lo que creó rclone), con un inicio de sesión de Fran en la PC, junto con el clic de «Que
esta PC tambien abra los mundos». Hipótesis: con el mismo `client_id` ve lo que subió la note. Hasta que él esté en la PC, todo
lo demás se prueba con una «PC» de juguete en la note (`instalar-casa-pc.ps1 -SinSistema`; el ensayo del 2026-12-24 lo hizo así).

**Pruebas:** sumarle a `probar_relevo.py` la nube con un remote local de rclone (una carpeta), los cortes en cada paso de dejar y
tomar, y el azar con «sin internet»; con sus roturas en rojo. Después, una vez, contra Drive.
