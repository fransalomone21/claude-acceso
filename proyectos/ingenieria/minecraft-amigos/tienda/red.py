"""IPv4 primero para todo lo que la tienda pide por internet (Modrinth, descargas).

Medido el 2026-11-30 en la notebook: api.modrinth.com resuelve primero a IPv6, la red de casa no lo saca, y urllib
espera a que falle antes de probar IPv4: 1 a 42 s por pedido (por eso «de a uno, 14 s por mod»). Por IPv4, 0,07 s.
Se ordena (no se excluye): si un dia solo hay IPv6, sigue andando.
"""
import socket

_original = socket.getaddrinfo


def _ipv4_primero(*args, **kwargs):
    r = _original(*args, **kwargs)
    return sorted(r, key=lambda x: x[0] != socket.AF_INET)


def activar():
    socket.getaddrinfo = _ipv4_primero


activar()
