#!/usr/bin/env python3
"""Calcula y verifica huellas SHA-256 de los archivos de prueba.

Sirve para demostrar que un video o audio no fue editado después de registrarlo.

    python herramientas/huellas.py registrar carpeta/ > huellas.txt
    python herramientas/huellas.py comprobar carpeta/ < huellas.txt
"""
import hashlib
import sys
from pathlib import Path

EXT = {".mp4", ".mov", ".m4a", ".mp3", ".wav", ".jpg", ".jpeg", ".png"}


def sha(p):
    h = hashlib.sha256()
    with p.open("rb") as f:
        for bloque in iter(lambda: f.read(1 << 20), b""):
            h.update(bloque)
    return h.hexdigest()


def main():
    if len(sys.argv) < 3 or sys.argv[1] not in ("registrar", "comprobar"):
        print(__doc__)
        return 2
    modo, carpeta = sys.argv[1], Path(sys.argv[2])
    archivos = sorted(p for p in carpeta.rglob("*") if p.is_file() and p.suffix.lower() in EXT)
    if modo == "registrar":
        for p in archivos:
            print("%s  %s" % (sha(p), p.relative_to(carpeta).as_posix()))
        return 0
    esperado = {}
    for linea in sys.stdin:
        partes = linea.strip().split("  ", 1)
        if len(partes) == 2:
            esperado[partes[1]] = partes[0]
    fallos = 0
    for rel, h in sorted(esperado.items()):
        p = carpeta / rel
        if not p.exists():
            print("FALTA   " + rel); fallos += 1
        elif sha(p) != h:
            print("CAMBIÓ  " + rel); fallos += 1
        else:
            print("ok      " + rel)
    print("\n%d archivo(s) con problema." % fallos if fallos else "\nTodas las huellas coinciden.")
    return 1 if fallos else 0


if __name__ == "__main__":
    sys.exit(main())
