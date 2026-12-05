# La red de Minecraft Casa (V2, paso 1) — investigación y recomendación

**2026-12-05, sesión V2.** Pedido de Fran (docs/16 §8): «siempre zero, o si hay alguna página mejor que ZeroTier,
investigalo y recomendámela e instalala y dejá todo preparado». Búsqueda externa registrada (DA-145): las fuentes van
por fila; lo que dice «medido» se midió en la note hoy.

## 1. Contra qué se compara (criterios escritos antes)

Mandatorios (filtran, no pesan):

1. **Las cuentas sin conexión no quedan expuestas a internet.** El server corre con `online-mode=false`: quien llegue
   al puerto entra con el nombre que escriba, incluido «fran» con su inventario. Una red que publica el puerto a
   cualquiera lo incumple.
2. **Sirve para un server dedicado** (un server por mundo, L1-51), no sólo para «Abrir en LAN» (que patea las cuentas
   sin conexión: medido en la fase 1).
3. **Kevin entra desde su casa** (E2) sin rehacer su notebook, que no está a mano (R-03).

Con peso (Fran: «fluido primero»): latencia (base medida en V1, note↔PC: ZeroTier 3,3 ms TCP, red de casa 2,5 ms);
qué instala un invitado; costo y tope del plan gratis; cuánto cambia lo que ya anda.

## 2. Las opciones

| Opción | Qué es | ¿Mandatorios? | Kevin | Invitado | Latencia | Gratis | Fuente |
|---|---|---|---|---|---|---|---|
| **ZeroTier** (hoy) | red privada virtual, directo entre máquinas o por relevo | 1 sí, 2 sí, 3 sí (ya está unido) | ya anda | instala ZeroTier, se une con el id de la red, Fran lo autoriza; se le da de baja al irse | **medido hoy:** la PC por la red de casa directo (`192.168.1.x`, sin relevo); V1: 3,3 ms TCP | **10 dispositivos, 1 red**; +USD 2 por dispositivo | [precios](https://www.zerotier.com/pricing), [docs](https://docs.zerotier.com/pricing) |
| Tailscale | red privada sobre WireGuard, con relevo propio si no hay directo | 1 sí, 2 sí, 3 **no** sin reinstalar a Kevin | rehacer su máquina | instala Tailscale, entra con su cuenta (Google) y acepta el **compartido** de una sola máquina: ve sólo la note, no la PC | directo como ZeroTier; relevo DERP si no | plan Personal gratis; compartir suma 2 dispositivos a cada cuenta; usuarios 3 o 6 según la fuente | [compartir](https://tailscale.com/kb/1084/), [server de juego](https://tailscale.com/docs/use-cases/personal-or-at-home-use/share-private-game-server), [amigos y familia](https://tailscale.com/blog/tailscale-sharing-friends-family) |
| NetBird | como Tailscale, código abierto | 1 sí, 2 sí, 3 no sin reinstalar | rehacer | instala y entra con cuenta | WireGuard, directo | 5 usuarios, 100 máquinas | [planes](https://docs.netbird.io/manage/settings/plans-and-billing) |
| Radmin VPN | LAN virtual, sólo Windows, cerrado | 1 sí, 2 sí, 3 no sin reinstalar | rehacer | instala y se une a la red por nombre y clave | directo; si no, relevo TCP (sin medición independiente) | gratis | [TechRadar](https://www.techradar.com/pro/software-services/radmin-vpn-review), [GearUP](https://www.gearupbooster.com/blog/gearup-lan-play-vs-radmin-vpn.html) |
| playit.gg | túnel: publica el puerto en una dirección pública | **1 NO**: el server sin conexión queda abierto a cualquiera | sin instalar | sin instalar nada | gratis = anycast global, «no siempre óptimo»; la región Sudamérica (São Paulo, Chile) es paga | gratis; región desde USD 3/mes | [inicio](https://playit.gg/), [ping](https://playit.gg/support/how-to-lower-ping/) |
| e4mc | mod que publica un mundo abierto en LAN | **2 NO**: es para «Abrir en LAN» desde el cliente; las versiones NeoForge nuevas dicen «Singleplayer only» | — | — | relevo | gratis | [Modrinth](https://modrinth.com/mod/e4mc/changelog) |

## 3. Recomendación

**Quedarse con ZeroTier.** Es la única que cumple los tres mandatorios sin tocar la notebook de Kevin, ya está
instalada en note y PC, y la ruta note↔PC va directa por la red de casa (medido hoy: el par de la PC sale por
`192.168.1.x`, sin relevo), así que en casa el costo es ~1 ms contra la red de casa sola. Ninguna alternativa mide
mejor para este uso; cambiar obliga a reinstalar a todos.

Lo que se cambia alrededor, que es lo que de verdad fallaba:

1. **La red de casa de respaldo va por nombre, no por IP.** La IP de la note es DHCP (cambió de .2 a .7); el nombre
   `MSI` no cambia. El programa y el semáforo prueban ZeroTier primero y después `MSI` por la red de casa (V2,
   paso 3). Sin tocar el router.
2. **El kit del invitado es de ZeroTier** (`paquete/invitado-red.ps1`, V2): instala ZeroTier con winget y se une a la
   red; el id de la red **no** va al repo (R-02): lo lee de un archivo al lado del script, en la copia que se le da al
   invitado. Fran lo autoriza en my.zerotier.com y le da de baja al irse (el tope es de 10 dispositivos).
   Un invitado **en la red de casa** (E3) no instala nada de red: entra por `MSI`.
3. **Plan B, con disparador observable:** si un invitado o Kevin quedan por relevo (`listpeers` sin ruta directa, ping
   alto) o la red llega a 10 dispositivos, se suma **Tailscale sólo en la note** y se comparte esa máquina al invitado
   (ve la note y nada más). No antes: sumar una segunda red sin un rojo es complejidad sin motivo.

Descartadas, con su motivo: playit.gg (publica un server sin conexión a internet: cualquiera entra como «fran»; la
región cercana es paga), e4mc (no es para servers dedicados), Radmin VPN y NetBird (sin ventaja medible que pague
reinstalar a todos), Hamachi (legado).

## 4. Medido hoy en la note (ZeroTier 1.16.1)

| Qué | Resultado |
|---|---|
| Red | una sola, privada, estado OK, la note en `10.147.20.2/24` |
| Pares | la PC directo por la red de casa (8 ms informado por ZeroTier); el controlador por IPv6; un tercer miembro sin ruta ni latencia (apagado: probable Kevin) |
| Nombre de la note | `MSI` |

Sin medir (para V2, paso 3): que la PC resuelva `MSI` y llegue a `:8765` por ese nombre; cuántos dispositivos tiene
autorizados la red (lo ve Fran en my.zerotier.com: el repo no guarda los miembros, R-02).

## 5. Medido en V2, tramo 2 (2026-12-05, desde la PC por SSH): `MSI` no sirve de respaldo

| Qué | Resultado |
|---|---|
| `MSI` y `MSI.local` | resuelven y llegan a `:8765` (236 ms y 64 ms), pero **a la dirección de ZeroTier** (`10.147.20.x`) |
| por camino | mDNS/LLMNR: ZeroTier (y un IPv6 de enlace); NetBIOS: ZeroTier; DNS del router: «el nombre no existe» |
| control | `NOEXISTE-CONTROL`: nada en 1,4 s |
| interfaces de la PC | ZeroTier y Ethernet `192.168.1.x` |

**Lo que cambia (confirmado para el estado de hoy):** el nombre llega por la misma red que se quiere respaldar. Si
ZeroTier se cae, nadie contesta `MSI` por la red de casa: el router no lo conoce, y la note no responde por el Wi-Fi.
Probable: el Wi-Fi de la note está en perfil Público, y Windows sólo habilita LLMNR y NetBIOS en Privado. Así, §3.1
no anda como estaba escrito. Respaldo que sigue sin IP fija y sin tocar el router: **la Casa publica sus IPv4 de
la red de casa** (en `/api/programa`) y **el programa recuerda la última** cada vez que la alcanza. Orden: ZeroTier →
`MSI` → la última IP de casa conocida. Un cambio de DHCP con ZeroTier caído queda sin cubrir: es el único hueco, y lo
avisa el semáforo. Alternativa que pide a Fran: marcar el Wi-Fi de casa como red Privada en la note (con el firewall
del rojo 5 ya arreglado). Así `MSI` contestaría por la red de casa (hipótesis, sin medir).
