"""Arma Zombie Trailer Park «Difícil ×1,5» a partir de una COPIA del original (nunca el de localflash).

Uso: python -I parchear.py <original.swf> <salida.swf> [--interno <juego-interno.swf>]

Qué cambia (bb_Zomba.bbResetGame, decisión de Fran 2026-12-02: «Difícil ×1,5»):
  - vida y daño de los zombis por nivel: 1 / 1,25 / 1,5 / 1,75  ->  1,5 / 1,875 / 2,25 / 2,625
  - ritmo de aparición: 1000 - 200 × nivel  ->  700 - 140 × nivel (un 30 % más seguido)
Cómo: ninguna instrucción cambia de largo (los saltos no se corren); los decimales nuevos se agregan al final de
la tabla de decimales del ABC. Después se vuelve a comprimir, a cifrar con la misma clave de MochiCrypt y a meter
en la misma envoltura. Cada byte que se pisa se compara antes con el original: si no coincide, se corta.
"""
import sys, zlib, struct, hashlib

ORIG_MD5 = '07e210d0b30adcf5e64c9e0276351ebf'
METODO = 4351179  # offset en el swf interno del código de bb_Zomba.bbResetGame (desensamblar.py)


def rc4(data, key, n):
    s = list(range(256)); j = 0
    for i in range(256):
        j = (j + s[i] + key[i & 31]) & 255
        s[i], s[j] = s[j], s[i]
    i = j = 0
    for x in range(min(len(data), n)):
        i = (i + 1) & 255; j = (j + s[i]) & 255
        s[i], s[j] = s[j], s[i]
        data[x] ^= s[(s[i] + s[j]) & 255]


def tags(body):
    p = (5 + 4 * (body[0] >> 3) + 7) // 8 + 4
    while p < len(body):
        h = p
        cl = struct.unpack('<H', body[p:p + 2])[0]; p += 2
        code, ln = cl >> 6, cl & 0x3F
        largo = ln == 0x3F
        if largo:
            ln = struct.unpack('<I', body[p:p + 4])[0]; p += 4
        yield code, h, p, ln, largo
        p += ln
        if code == 0:
            return


def u30_enc(v):
    out = bytearray()
    while True:
        b = v & 0x7F; v >>= 7
        out.append(b | (0x80 if v else 0))
        if not v:
            return bytes(out)


def pisar(buf, off, viejo, nuevo, que):
    if bytes(buf[off:off + len(viejo)]) != viejo:
        raise SystemExit(f'CORTE: {que} no tiene los bytes esperados en {off}: {bytes(buf[off:off+len(viejo)]).hex()}')
    assert len(viejo) == len(nuevo)
    buf[off:off + len(nuevo)] = nuevo


def main():
    src, dst = sys.argv[1], sys.argv[2]
    interno_out = sys.argv[sys.argv.index('--interno') + 1] if '--interno' in sys.argv else None
    raw = open(src, 'rb').read()
    if hashlib.md5(raw).hexdigest() != ORIG_MD5:
        raise SystemExit('CORTE: el original no es la 1.041 medida (MD5 distinto)')
    if raw[:3] != b'CWS':
        raise SystemExit('CORTE: la envoltura no es CWS')
    outer = bytearray(zlib.decompress(raw[8:]))
    t7 = [t for t in tags(outer) if t[0] == 87 and struct.unpack('<H', outer[t[2]:t[2] + 2])[0] == 7][0]
    _, h7, p7, ln7, largo7 = t7
    blob = bytearray(outer[p7 + 6:p7 + ln7])
    key = bytes(blob[-32:]); enc = blob[:-32]
    rc4(enc, key, 131072)
    juego = bytearray(zlib.decompress(bytes(enc)))

    # 1) el código: mismos largos
    m = METODO
    # ritmo: pushshort 1000, pushshort 200 -> 700, 140
    pisar(juego, m + 764, b'\x25' + u30_enc(1000) + b'\x25' + u30_enc(200),
          b'\x25' + u30_enc(700) + b'\x25' + u30_enc(140), 'ritmo de aparición')

    # tabla de decimales: ubicarla
    doabc = [t for t in tags(juego[8:]) if t[0] == 82][0]
    _, ha, pa, lna, largoa = doabc
    pa += 8; ha += 8
    q = juego.index(b'\0', pa + 4) + 1  # despues de flags y nombre
    A = juego
    i = q + 4

    def r30():
        nonlocal i
        r = s = 0
        while True:
            x = A[i]; i += 1; r |= (x & 0x7F) << s; s += 7
            if not x & 0x80 or s >= 35:
                return r
    for _ in range(2):  # ints, uints
        c = r30()
        for _ in range(max(c - 1, 0)):
            r30()
    cnt_off = i; c = r30(); cnt_len = i - cnt_off
    dbls = [struct.unpack('<d', A[i + 8 * k:i + 8 * k + 8])[0] for k in range(c - 1)]
    fin_pool = i + 8 * (c - 1)
    idx = {v: dbls.index(v) + 1 for v in (1.25, 1.5, 1.75)}
    nuevos = [1.875, 2.25, 2.625]
    for k, v in enumerate(nuevos):
        idx[v] = c + k
    if max(idx.values()) > 127:
        raise SystemExit('CORTE: los índices nuevos no entran en un byte; habría que correr el código')

    def pd(v):
        return b'\x2F' + bytes([idx[v]])
    # nivel 1: pushbyte 1 (x2) -> pushdouble 1.5
    for o in (858, 864):
        pisar(juego, m + o, b'\x24\x01', pd(1.5), f'nivel 1 en {o}')
    for o in (894, 900):
        pisar(juego, m + o, pd(1.25), pd(1.875), f'nivel 2 en {o}')
    for o in (930, 936):
        pisar(juego, m + o, pd(1.5), pd(2.25), f'nivel 3 en {o}')
    for o in (966, 972):
        pisar(juego, m + o, pd(1.75), pd(2.625), f'nivel 4 en {o}')

    # 2) agregar los decimales al final de la tabla (todo lo de atrás se corre, nada guarda offsets absolutos)
    extra = b''.join(struct.pack('<d', v) for v in nuevos)
    nuevo_cnt = u30_enc(c + len(nuevos))
    juego[fin_pool:fin_pool] = extra
    juego[cnt_off:cnt_off + cnt_len] = nuevo_cnt
    delta = len(extra) + len(nuevo_cnt) - cnt_len
    if not largoa:
        raise SystemExit('CORTE: el DoABC tiene cabecera corta')
    struct.pack_into('<I', juego, ha + 2, lna + delta)
    struct.pack_into('<I', juego, 4, len(juego))
    if interno_out:
        open(interno_out, 'wb').write(juego)

    # 3) volver a envolver igual
    comp = bytearray(zlib.compress(bytes(juego), 9))
    rc4(comp, key, 131072)
    nblob = bytes(outer[p7:p7 + 6]) + bytes(comp) + key
    if not largo7:
        raise SystemExit('CORTE: el binario tiene cabecera corta')
    outer[h7 + 2:h7 + 6] = struct.pack('<I', len(nblob))
    outer[p7:p7 + ln7] = nblob
    salida = raw[:4] + struct.pack('<I', len(outer) + 8) + zlib.compress(bytes(outer), 9)
    open(dst, 'wb').write(salida)
    print('ok', dst, len(salida), 'md5', hashlib.md5(salida).hexdigest(), 'indices', idx)


main()
