"""Descifra el Payload de MochiCrypt: RC4 (clave = ultimos 32 bytes) sobre los primeros 128 KB, el resto va en claro;
despues zlib. Solo lectura de datos: no ejecuta nada del juego."""
import sys, zlib, hashlib
src, dst = sys.argv[1], sys.argv[2]
b = bytearray(open(src, 'rb').read())
k = len(b) - 32
key = b[k:]
data = b[:k]
s = list(range(256)); j = 0
for i in range(256):
    j = (j + s[i] + key[i & 31]) & 255
    s[i], s[j] = s[j], s[i]
i = j = 0
for x in range(min(k, 131072)):
    i = (i + 1) & 255; j = (j + s[i]) & 255
    s[i], s[j] = s[j], s[i]
    data[x] ^= s[(s[i] + s[j]) & 255]
out = zlib.decompress(bytes(data))
open(dst, 'wb').write(out)
print('ok', len(out), out[:3], 'version', out[3], 'largo declarado', int.from_bytes(out[4:8], 'little'),
      'sha256', hashlib.sha256(out).hexdigest())
