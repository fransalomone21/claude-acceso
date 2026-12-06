import glob, json, os, re, sys, zipfile
mods = sys.argv[1]
for j in sorted(glob.glob(os.path.join(mods, "*.jar"))):
    try:
        z = zipfile.ZipFile(j)
    except Exception:
        continue
    names = z.namelist()
    tags = [n for n in names if re.match(r"data/minecraft/tags/functions?/tick\.json$", n)]
    for t in tags:
        vals = json.loads(z.read(t).decode("utf-8", "replace")).get("values", [])
        for v in vals:
            fid = v if isinstance(v, str) else v.get("id")
            ns, path = fid.split(":", 1)
            f = next((n for n in names if re.match(rf"data/{ns}/functions?/{re.escape(path)}\.mcfunction$", n)), None)
            body = z.read(f).decode("utf-8", "replace") if f else ""
            sel = len(re.findall(r"@e\b", body))
            # funciones llamadas desde el tick
            calls = re.findall(r"function (\S+)", body)
            print(f"{os.path.basename(j)} | {fid} | @e directos: {sel} | llama: {calls[:6]}")
            for c in calls[:10]:
                cns, cp = c.split(":", 1)
                cf = next((n for n in names if re.match(rf"data/{cns}/functions?/{re.escape(cp)}\.mcfunction$", n)), None)
                if cf:
                    cb = z.read(cf).decode("utf-8", "replace")
                    print(f"    {c}: @e {len(re.findall(r'@e', cb))}, lineas {cb.count(chr(10))}")
