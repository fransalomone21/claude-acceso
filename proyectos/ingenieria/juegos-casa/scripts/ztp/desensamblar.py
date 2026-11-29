"""Desensamblador minimo de AVM2 (solo lectura). Uso: abc_dis.py juego.swf salida.txt [nombre_metodo ...]
Vuelca, por cada metodo con cuerpo, su nombre (por trait) y sus instrucciones con operandos resueltos."""
import sys, zlib, struct
sys.stdout.reconfigure(encoding='utf-8')
raw = open(sys.argv[1], 'rb').read()
body = zlib.decompress(raw[8:]) if raw[:3] == b'CWS' else raw[8:]
p = (5 + 4 * (body[0] >> 3) + 7) // 8 + 4
abc = None
while p < len(body):
    cl = struct.unpack('<H', body[p:p + 2])[0]; p += 2
    code, ln = cl >> 6, cl & 0x3F
    if ln == 0x3F:
        ln = struct.unpack('<I', body[p:p + 4])[0]; p += 4
    if code == 82:
        d = body[p:p + ln]; q = d.index(b'\0', 4) + 1; abc = d[q:]; abc_off = p + q + 8
    p += ln
A = abc; i = 4


def u30():
    global i
    r = s = 0
    while True:
        x = A[i]; i += 1; r |= (x & 0x7F) << s; s += 7
        if not x & 0x80 or s >= 35:
            return r


def u8():
    global i
    i += 1; return A[i - 1]


ints = [0] + [None] * 0; c = u30(); ints = [0]
for _ in range(max(c - 1, 0)):
    v = u30(); ints.append(v - (1 << 32) if v & (1 << 31) else v)
c = u30(); uints = [0] + [u30() for _ in range(max(c - 1, 0))]
c = u30(); dbls = [0.0]
for _ in range(max(c - 1, 0)):
    dbls.append(struct.unpack('<d', A[i:i + 8])[0]); i += 8
c = u30(); strs = ['']
for _ in range(max(c - 1, 0)):
    l = u30(); strs.append(A[i:i + l].decode('utf-8', 'replace')); i += l
c = u30(); nss = ['*']
for _ in range(max(c - 1, 0)):
    k = u8(); nss.append(strs[u30()])
c = u30(); nssets = [[]]
for _ in range(max(c - 1, 0)):
    nssets.append([u30() for _ in range(u30())])
c = u30(); mns = ['*']
for _ in range(max(c - 1, 0)):
    k = u8()
    if k in (7, 0x0D):
        u30(); mns.append(strs[u30()])
    elif k in (0x0F, 0x10):
        mns.append(strs[u30()])
    elif k in (0x11, 0x12):
        mns.append('[rtl]')
    elif k in (9, 0x0E):
        mns.append(strs[u30()]); u30()
    elif k in (0x1B, 0x1C):
        u30(); mns.append('[ml]')
    elif k == 0x1D:
        q = u30(); n = u30(); ps = [u30() for _ in range(n)]; mns.append(f'{q}<..>')
    else:
        raise SystemExit(f'multiname kind {k}')
nmeth = u30()
for _ in range(nmeth):
    pc = u30(); u30(); [u30() for _ in range(pc)]; u30(); fl = u8()
    if fl & 0x08:
        for _ in range(u30()):
            u30(); u8()
    if fl & 0x80:
        [u30() for _ in range(pc)]
for _ in range(u30()):
    u30(); n = u30(); [u30() for _ in range(2 * n)]
nombre_de = {}


def traits(owner):
    for _ in range(u30()):
        nm = mns[u30()]; kind = u8(); t = kind & 0x0F
        if t in (0, 6):
            u30(); u30(); v = u30()
            if v:
                u8()
        elif t in (1, 2, 3):
            u30(); m = u30(); nombre_de[m] = f'{owner}.{nm}'
        elif t in (4, 5):
            u30(); m = u30()
            if t == 5:
                nombre_de[m] = f'{owner}.{nm}'
        if kind & 0x40:
            [u30() for _ in range(u30())]


ncls = u30(); cnames = []
for _ in range(ncls):
    nm = mns[u30()]; u30(); fl = u8()
    if fl & 0x08:
        u30()
    [u30() for _ in range(u30())]
    m = u30(); nombre_de[m] = f'{nm}.<init>'; cnames.append(nm); traits(nm)
for k in range(ncls):
    m = u30(); nombre_de[m] = f'{cnames[k]}.<cinit>'; traits(cnames[k])
for k in range(u30()):
    m = u30(); nombre_de[m] = f'script{k}.<init>'; traits(f'script{k}')

U30_1 = {0x04, 0x05, 0x06, 0x08, 0x2C, 0x2D, 0x2E, 0x2F, 0x31, 0x40, 0x41, 0x42, 0x53, 0x55, 0x56, 0x58, 0x59, 0x5A,
         0x5D, 0x5E, 0x5F, 0x60, 0x61, 0x62, 0x63, 0x66, 0x68, 0x6A, 0x6C, 0x6D, 0x6E, 0x6F, 0x80, 0x86, 0xB2, 0x92,
         0x94, 0xC2, 0xC3, 0xF0, 0xF1, 0x25}
U30_2 = {0x43, 0x44, 0x45, 0x46, 0x4A, 0x4C, 0x4E, 0x4F, 0x32}
MN = {0x04, 0x05, 0x59, 0x5D, 0x5E, 0x5F, 0x60, 0x61, 0x66, 0x68, 0x6A, 0x80, 0x86, 0xB2, 0x46, 0x4A, 0x4C, 0x4E, 0x4F, 0x45}
NOM = {0x24: 'pushbyte', 0x25: 'pushshort', 0x2C: 'pushstring', 0x2D: 'pushint', 0x2F: 'pushdouble', 0x26: 'pushtrue',
       0x27: 'pushfalse', 0x20: 'pushnull', 0x56: 'newarray', 0x61: 'setproperty', 0x68: 'initproperty', 0x66: 'getproperty',
       0x5D: 'findpropstrict', 0x5E: 'findproperty', 0x60: 'getlex', 0x46: 'callproperty', 0x4F: 'callpropvoid',
       0x4A: 'constructprop', 0xA2: 'multiply', 0xA0: 'add', 0xA1: 'subtract', 0xA3: 'divide', 0x62: 'getlocal',
       0x63: 'setlocal', 0x48: 'returnvalue', 0x47: 'returnvoid', 0x6D: 'setslot', 0x6C: 'getslot', 0x10: 'jump',
       0xD0: 'getlocal0', 0xD1: 'getlocal1', 0xD2: 'getlocal2', 0xD3: 'getlocal3', 0xD4: 'setlocal0', 0xD5: 'setlocal1',
       0xD6: 'setlocal2', 0xD7: 'setlocal3', 0x30: 'pushscope', 0x29: 'pop', 0x2A: 'dup', 0x73: 'convert_i', 0x75: 'convert_d',
       0x12: 'iffalse', 0x11: 'iftrue', 0x15: 'iflt', 0x0C: 'ifnlt', 0x13: 'ifeq', 0x14: 'ifne', 0x16: 'ifle', 0x17: 'ifgt',
       0x18: 'ifge', 0x19: 'ifstricteq', 0x1A: 'ifstrictne', 0x0D: 'ifnle', 0x0E: 'ifngt', 0x0F: 'ifnge', 0xAB: 'equals',
       0xAD: 'lessthan', 0xAF: 'greaterthan', 0xC0: 'increment_i', 0x91: 'increment', 0x93: 'decrement', 0x90: 'negate'}
out = open(sys.argv[2], 'w', encoding='utf-8')
filtro = sys.argv[3:]
for _ in range(u30()):
    m = u30(); u30(); u30(); u30(); u30(); n = u30(); code = A[i:i + n]; code_off = abc_off + i; i += n
    for _ in range(u30()):
        u30(); u30(); u30(); u30(); u30()
    traits(f'body{m}')
    nm = nombre_de.get(m, f'm{m}')
    if filtro and not any(f in nm for f in filtro):
        continue
    out.write(f'\n=== {nm} (metodo {m}, {n} bytes, offset en el swf {code_off})\n')
    j = 0
    while j < n:
        op = code[j]; o0 = j; j += 1; args = []

        def r30():
            global j
            r = s = 0
            while True:
                x = code[j]; j += 1; r |= (x & 0x7F) << s; s += 7
                if not x & 0x80 or s >= 35:
                    return r
        if op == 0x24:
            v = code[j]; j += 1; args = [v - 256 if v > 127 else v]
        elif op == 0x65:
            args = [code[j]]; j += 1
        elif 0x0C <= op <= 0x1A:
            v = int.from_bytes(code[j:j + 3], 'little', signed=True); j += 3; args = [o0 + 4 + v]
        elif op == 0x1B:
            j += 3; c2 = r30(); j += 3 * (c2 + 1)
        elif op == 0xEF:
            j += 1; r30(); j += 1; r30()
        elif op in U30_1:
            a = r30()
            if op in MN:
                a = mns[a]
            elif op == 0x2C:
                a = repr(strs[a])
            elif op == 0x2D:
                a = ints[a]
            elif op == 0x2F:
                a = dbls[a]
            args = [a]
        elif op in U30_2:
            a = r30(); b = r30(); args = [mns[a] if op in MN else a, b]
        out.write(f'{o0:5d} {NOM.get(op, hex(op))} {" ".join(map(str, args))}\n')
print('metodos con nombre', len(nombre_de))
