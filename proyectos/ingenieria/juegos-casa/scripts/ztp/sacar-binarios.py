"""Saca los DefineBinaryData (tag 87) de un SWF a archivos, y muestra su cabecera y los textos del ABC."""
import sys, zlib, struct, json, os
sys.stdout.reconfigure(encoding='utf-8')
src, d = sys.argv[1], sys.argv[2]
raw = open(src, 'rb').read()
body = zlib.decompress(raw[8:])
p = (5 + 4 * (body[0] >> 3) + 7) // 8 + 4
while p < len(body):
    cl = struct.unpack('<H', body[p:p + 2])[0]; p += 2
    code, ln = cl >> 6, cl & 0x3F
    if ln == 0x3F:
        ln = struct.unpack('<I', body[p:p + 4])[0]; p += 4
    data = body[p:p + ln]; p += ln
    if code == 87:
        tid = struct.unpack('<H', data[:2])[0]; blob = data[6:]
        f = os.path.join(d, f'bin-{tid}.dat'); open(f, 'wb').write(blob)
        print('binario', tid, len(blob), blob[:16].hex(' '), blob[:8])
    if code == 0:
        break
c = json.load(open(os.path.join(d, 'constantes.json'), encoding='utf-8'))
print('simbolos', c['simbolos'])
print('ints', c['abc'][0]['ints'], 'doubles', c['abc'][0]['doubles'])
print(' | '.join(s for s in c['abc'][0]['strings'] if s and len(s) > 2))
print('ABC2', c['abc'][1]['strings'])
