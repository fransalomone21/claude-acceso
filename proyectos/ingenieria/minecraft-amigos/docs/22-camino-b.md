# Camino b — el server le pasa los mods al cliente (AutoModpack)

Elegido el 2026-12-05 noche (la sesión madre, con el «decidí vos» de Fran) sobre `21-lluvia-de-ideas-2026-12-05.md`.
Fran: «una arquitectura madre portable y eficiente, que cree otras»; otra compu en otra casa se configura y se conecta
fácil; rigor sólo donde no hay vuelta atrás; una prueba corta por pieza y el banco entero una sola vez al final.

## La idea

**El server de cada mundo es la única fuente; el cliente es una semilla.** Una instancia de Prism con un solo mod
(AutoModpack 5) se conecta a un mundo, baja lo que ese mundo pide y la vez siguiente se pone al día sola. La misma
semilla sirve en la note, en la PC y en la compu de un amigo; y como AutoModpack 5 es un jar para todas las versiones y
cambia sola la versión de la instancia en Prism, puede servir también para Vegeta (1.21.4 Fabric) cuando se descongele.
Lo que hoy hace a mano el programa (bajar por SHA-1, el comando previo de Prism, una instancia por mundo) pasa a
AutoModpack, que lo hace probado por miles de servers. «Mi estilo» sale gratis: los cinco shaders viajan con el pack y
cada uno elige el suyo en las Opciones del juego.

## Las piezas

| Pieza | Dónde | Estado (2026-12-05 22:30) |
|---|---|---|
| El server sirve su pack: jar en `mods/`, `automodpack/host-modpack/main/` = mods de lado client y both + shaders + texturas (enlaces duros al cache: no ocupa disco), `server.toml` con `from-server = []` y `require-modpack = false` (conviven las instancias viejas) | `tienda/automodpack.py` `preparar()`, llamado por `armar.sincronizar_server` en los mundos con `"amp": true` | en frío: 98 de 98 en conejito, lo que sobra se saca, idempotente |
| La semilla `Casa.mrpack` (1.21.1 + NeoForge + AutoModpack + la lista de Multijugador ya armada) | `python operar.py semilla` → `publicado/Casa.mrpack`, servida en `http://10.147.20.2:8765/pack/Casa.mrpack` | en frío: `servers.dat` leído de vuelta |
| Prender AutoModpack en un mundo | `python operar.py amp <mundo> [--apagar]` (vale desde el próximo prender) | escrito |
| El kit del amigo: ZeroTier + Prism + la semilla | `paquete/invitado.ps1` (usa `invitado-red.ps1`) | escrito, parsea |
| El lag: `simulation-distance` 6 en todo mundo vivo | `armar.preparar_server` | escrito (vale al próximo prender) |
| El lag: el terreno pregenerado con Chunky | `python operar.py pregenerar <mundo> [--radio 2000]`, con nadie adentro, en segundo plano | escrito |
| Apagar un server que prendió otra Casa | `mundos.apagar`: a los 45 s sin apagarse, `herramientas/ctrl-c.ps1` (el gancho de apagado guarda) | Ctrl+C probado contra un proceso de juguete |
| El exe: JUGAR abre la instancia «Casa» con `--server` y deja de bajar mods | `tienda/lanzador/Lanzador.cs` | **después** de la prueba 2 (no se publica un exe sin probar el camino) |

## Las pruebas (una por pieza, 5 min o menos, mirando el efecto)

Cuando Vegeta quede libre (no antes: no se reinicia la Casa con gente jugando).

1. **Server**: reiniciar la Casa, `operar.py amp conejito`, `operar.py semilla`, prender conejito. Se ve: en su log,
   AutoModpack publica la generación con ~98 archivos y sin error de `server.toml`.
2. **Cliente (la valida Fran jugando)**: importar `Casa.mrpack` en Prism de la note, Jugar «Casa», Multijugador → Mundo
   conejito, aceptar el aviso, reiniciar, entrar. Se ve: «fran joined» en conejito y en `mods/` de la instancia sólo
   está AutoModpack.
3. **El amigo**: la PC hace de compu ajena con `invitado.ps1` (sin la red, que ya tiene). Se ve: entra a conejito.
4. **Apretundo**: `operar.py amp apretundo` y la misma prueba 2 con Joaqui. Recién ahí el exe cambia (prueba 5).
5. **El lag**: `operar.py pregenerar apretundo` una noche con nadie adentro; Fran juega y dice si hay tirones.
6. **Al final, una vez**: el banco de la noche entero.

## Rigor, y dónde no

- **Alto**: el mundo (respaldo antes de pregenerar o de publicar, ya está en el camino) y lo que se publica a un server
  con gente (la prueba de server y cliente de la tienda sigue igual).
- **En frío**: todo lo demás. Si AutoModpack falla, se apaga por mundo (`amp --apagar`) y el camino viejo sigue andando:
  nada de lo de hoy se borra hasta que Fran valide.

## Lo que se saca después (con el sí de Fran)

La bajada por SHA-1 del exe (`--al-dia`, `--previo`), el comando previo de Prism, `sincronizar.ps1`,
`verificar-instancia.ps1`, una instancia por mundo y sus pruebas (`probar_previo`, `probar_aldia`, `probar_opciones`).
