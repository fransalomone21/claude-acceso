"""Lector de SWF (FWS o CWS): tags, simbolos y textos de cada bloque ABC. Solo lectura."""
import sys, zlib, struct, json, hashlib
sys.stdout.reconfigure(encoding='utf-8')
src, out = sys.argv[1], sys.argv[2]
raw = open(src, 'rb').read()
print('sha256', hashlib.sha256(raw).hexdigest(), 'firma', raw[:3], 'version', raw[3])
body = zlib.decompress(raw[8:]) if raw[:3] == b'CWS' else raw[8:]
p = (5 + 4 * (body[0] >> 3) + 7) // 8 + 4
tags, abcs, simbolos = {}, [], []
while p < len(body):
    cl = struct.unpack('<H', body[p:p + 2])[0]; p += 2
    code, ln = cl >> 6, cl & 0x3F
    if ln == 0x3F:
        ln = struct.unpack('<I', body[p:p + 4])[0]; p += 4
    data = body[p:p + ln]; p += ln
    tags[code] = tags.get(code, 0) + 1
    if code == 82:
        q = data.index(b'\0', 4) + 1; abcs.append((data[4:q - 1].decode('utf-8', 'replace'), data[q:]))
    elif code == 72:
        abcs.append(('', data))
    elif code == 76:
        k = struct.unpack('<H', data[:2])[0]; q = 2
        for _ in range(k):
            q += 2; e = data.index(b'\0', q); simbolos.append(data[q:e].decode('utf-8', 'replace')); q = e + 1
    if code == 0:
        break
print('tags', dict(sorted(tags.items())))


def u30(b, i):
    r = s = 0
    while True:
        x = b[i]; i += 1; r |= (x & 0x7F) << s; s += 7
        if not x & 0x80 or s >= 35:
            return r, i


res = {'simbolos': simbolos, 'abc': []}
for nom, a in abcs:
    i = 4; ints, uints, dbls, strs = [], [], [], []
    c, i = u30(a, i)
    for _ in range(max(c - 1, 0)):
        v, i = u30(a, i); ints.append(v - (1 << 32) if v & (1 << 31) else v)
    c, i = u30(a, i)
    for _ in range(max(c - 1, 0)):
        v, i = u30(a, i); uints.append(v)
    c, i = u30(a, i)
    for _ in range(max(c - 1, 0)):
        dbls.append(struct.unpack('<d', a[i:i + 8])[0]); i += 8
    c, i = u30(a, i)
    for _ in range(max(c - 1, 0)):
        l, i = u30(a, i); strs.append(a[i:i + l].decode('utf-8', 'replace')); i += l
    res['abc'].append({'nombre': nom, 'tam': len(a), 'ints': ints, 'doubles': dbls, 'strings': strs})
    print('ABC', repr(nom), len(a), 'bytes; ints', len(ints), 'doubles', len(dbls), 'strings', len(strs))
print('simbolos', len(simbolos))
json.dump(res, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
