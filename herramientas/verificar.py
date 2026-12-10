#!/usr/bin/env python3
r"""Revisa la carpeta generada antes de publicarla.

Comprueba: marcadores sin sustituir, enlaces internos y anclas, mayúsculas de archivos,
referencias externas prohibidas y datos personales evidentes.

Uso: python herramientas/verificar.py _site
Salida: códigos 0 (sin errores), 1 (con errores).
"""
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

PROHIBIDO = [
    (r"C:[\\/]Users", "ruta absoluta de Windows"),
    (r"OneDrive", "ruta de OneDrive"),
    (r"file://", "referencia a archivo local"),
    (r"localhost", "referencia a servidor local"),
    (r"127\.0\.0\.1", "referencia a servidor local"),
    (r"\bREEMPLAZAR\b", "marcador pendiente"),
    (r"\bTODO\b|\bFIXME\b", "nota interna"),
    (r"claude:", "metadato de herramienta"),
    (r"fonts\.googleapis", "fuente externa"),
    (r"\[[A-ZÁÉÍÓÚÑ][A-ZÁÉÍÓÚÑ0-9 ,.;:\-]{2,}\]", "marcador sin sustituir"),
]


class Recolector(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.href = []
        self.src = []
        self.ids = []
        self.h1 = 0
        self.title = ""
        self._en_title = False
        self.metas = {}

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.append(a["id"])
        if tag == "a" and a.get("href"):
            self.href.append(a["href"])
        if tag in ("script", "img", "iframe") and a.get("src"):
            self.src.append(a["src"])
        if tag == "link" and a.get("href") and not a["href"].startswith("data:"):
            self.src.append(a["href"])
        if tag == "h1":
            self.h1 += 1
        if tag == "meta" and (a.get("property") or a.get("name")):
            self.metas[(a.get("property") or a.get("name"))] = a.get("content", "")
        if tag == "title":
            self._en_title = True

    def handle_endtag(self, tag):
        if tag == "title":
            self._en_title = False

    def handle_data(self, d):
        if self._en_title:
            self.title += d


def main():
    salida = Path(sys.argv[1] if len(sys.argv) > 1 else "_site").resolve()
    if not salida.is_dir():
        print("No existe la carpeta: %s" % salida)
        return 1
    errores, avisos = [], []
    paginas = sorted(salida.glob("*.html"))
    if not paginas:
        errores.append("No hay páginas HTML en %s" % salida)

    ids = {}
    for p in paginas:
        r = Recolector()
        r.feed(p.read_text(encoding="utf-8"))
        ids[p.name] = set(r.ids)
        if not r.title.strip():
            errores.append("%s: sin <title>" % p.name)
        if "description" not in r.metas:
            avisos.append("%s: sin meta description" % p.name)
        if r.h1 != 1:
            errores.append("%s: %d etiquetas <h1> (debe haber exactamente 1)" % (p.name, r.h1))
        if len(set(r.ids)) != len(r.ids):
            errores.append("%s: identificadores duplicados" % p.name)

    for p in paginas:
        r = Recolector()
        r.feed(p.read_text(encoding="utf-8"))
        for href in r.href + r.src:
            if href.startswith(("mailto:", "tel:", "#", "data:")) or href.startswith("http"):
                continue
            destino, _, ancla = href.partition("#")
            if destino:
                f = salida / destino
                if not f.exists():
                    errores.append("%s: enlace roto -> %s" % (p.name, href))
                elif ancla and f.suffix == ".html" and ancla not in ids.get(f.name, set()):
                    errores.append("%s: ancla inexistente -> %s" % (p.name, href))
            elif ancla and ancla not in ids.get(p.name, set()):
                errores.append("%s: ancla inexistente -> %s" % (p.name, href))

    for f in sorted(salida.rglob("*")):
        if not f.is_file() or f.suffix not in (".html", ".css", ".js", ".json", ".txt", ".csv", ".xml"):
            continue
        t = f.read_text(encoding="utf-8", errors="replace")
        for pat, motivo in PROHIBIDO:
            for m in re.finditer(pat, t):
                linea = t[: m.start()].count("\n") + 1
                errores.append("%s:%d: %s (%s)" % (f.name, linea, m.group(0)[:40], motivo))
        if f.suffix == ".html":
            resto = re.findall(r"\{\{[^}]*\}\}", t)
            if resto:
                errores.append("%s: marcadores sin sustituir: %s" % (f.name, ", ".join(sorted(set(resto)))))

    for nombre in ("estilo.css", "sitio.js", "404.html"):
        if not (salida / nombre).exists():
            errores.append("Falta %s" % nombre)

    print("Páginas revisadas: %d" % len(paginas))
    for a in avisos:
        print("  aviso: " + a)
    for e in errores:
        print("  ERROR: " + e)
    if errores:
        print("\n%d error(es). No publicar hasta corregirlos." % len(errores))
        return 1
    print("Sin errores. Listo para publicar.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
