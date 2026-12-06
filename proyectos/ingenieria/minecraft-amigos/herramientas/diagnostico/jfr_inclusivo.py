"""Marcos mas presentes (inclusivo) en el hilo del server de un .jfr: sirve cuando el reparto por fase no clasifica
(Fabric usa nombres intermediarios class_XXXX / method_XXXX).
Uso: python jfr_inclusivo.py <jfr.exe> <x.jfr> [filtro de paquete]"""
import collections, re, subprocess, sys
jfr, archivo = sys.argv[1], sys.argv[2]
filtro = sys.argv[3] if len(sys.argv) > 3 else ""
out = subprocess.run([jfr, "print", "--events", "jdk.ExecutionSample", "--stack-depth", "120", archivo],
                     capture_output=True, text=True, errors="replace").stdout
inc, total = collections.Counter(), 0
for e in out.split("jdk.ExecutionSample"):
    if "Server thread" not in e:
        continue
    marcos = re.findall(r"^\s+([\w.$/]+\.[\w$<>]+)\(", e, re.M)
    if not marcos:
        continue
    total += 1
    for m in set(marcos):
        if m.startswith(filtro):
            inc[m] += 1
print("muestras", total)
for k, v in inc.most_common(45):
    print(f"{100*v/total:5.1f} %  {k}")
