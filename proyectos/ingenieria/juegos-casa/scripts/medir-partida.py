import re, statistics as st, csv, glob, sys, datetime as dt
LOG = sys.argv[1] if len(sys.argv) > 1 else 'C:/Games/GTA VI - VODKA/logs/launcher.log'
L = open(LOG, encoding='utf8', errors='replace').read().splitlines()
ses = []; cur = None; t = None
for l in L:
    if '[launcher] Play' in l and 'finished' not in l:
        cur = {'b': l[-70:], 't': None, 'e': None, 'f': [], 'hit': [], 'l': []}; ses.append(cur)
    if cur is None: continue
    m = re.search(r'(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)', l)
    if m:
        t = dt.datetime.fromisoformat(m[1]) - dt.timedelta(hours=3)
        cur['t'] = cur['t'] or t; cur['e'] = t
    m = re.search(r'([\d.]+) fps, ([\d.]+) ms/frame.*?; ([\d.]+) ms on the GPU.*?, (\d+) draws/frame', l)
    if m: cur['f'].append((t, float(m[1]), float(m[3]), int(m[4])))
    if 'hitch:' in l:
        m = re.search(r'dt_ms=([\d.]+)', l)
        if m: cur['hit'].append((t, float(m[1])))
    if 'render=' in l or 'settings:' in l and 'unknown' not in l: cur['l'].append(l[:260])
C = []
for f in glob.glob('C:/Games/_registros/rendimiento-*.csv'):
    d = f[-14:-4]
    for r in csv.reader(open(f, encoding='utf8', errors='replace'), delimiter=';'):
        try:
            C.append((dt.datetime.fromisoformat(d + 'T' + r[0]), float(r[3]), float(r[9]), float(r[10]), float(r[11]), float(r[13].replace(',', '.')), float(r[8]), float(r[6])))
        except Exception:
            pass
for s in ses:
    if len(s['f']) < 30: continue
    print('==', s['t'], '->', s['e'], s['b'][-34:], len(s['f']))
    for lo, hi in ((3000, 6000), (6000, 8000), (8000, 99999), (3000, 99999)):
        x = [f for f in s['f'] if lo <= f[3] < hi]
        if len(x) < 5: continue
        v = sorted(f[1] for f in x)
        print(f'  dibujos {lo}-{hi}: n={len(x)} fps med {st.median(v):.1f} p10 {v[len(v)//10]:.1f} | gpu ms {st.median(f[2] for f in x):.1f} | dib med {st.median(f[3] for f in x):.0f}')
    h = [x[1] for x in s['hit']]
    print('  tirones >100ms', sum(x > 100 for x in h), '>500', sum(x > 500 for x in h))
    c = [r for r in C if s['t'] <= r[0] <= s['e']]
    if c:
        g = lambda i: st.median(r[i] for r in c)
        print('  placa %.0f%% cpu %.0f nucleo %.0f ramlibre %.0f (min %.0f) comprom max %.1f vram max %.0f temp %.0f' % (g(1), g(2), g(3), g(4), min(r[4] for r in c), max(r[5] for r in c), max(r[6] for r in c), g(7)))
print('\n'.join(ses[-1]['l'][:50]))
