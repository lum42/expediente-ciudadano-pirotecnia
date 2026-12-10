#!/usr/bin/env python3
r"""Genera el sitio estático a partir de una configuración.

Uso:
    python construir.py                         # usa mi-sitio/configuracion.json
    python construir.py ejemplo/configuracion.json --salida _site

Solo usa la biblioteca estándar de Python 3.8 o superior. No descarga nada.
La salida es una carpeta lista para subir a cualquier alojamiento estático.
"""
import argparse
import html
import json
import re
import shutil
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
PLANTILLA = RAIZ / "plantilla"

# (archivo, texto del menú, título de la página, descripción)
PAGINAS = [
    ("index.html", "Inicio", None, "{lema}"),
    ("evidencia.html", "Evidencia", "Evidencia", "Qué dice la investigación sobre pirotecnia, ruido impulsivo, aire, fauna y seguridad, con nivel de evidencia en cada dato."),
    ("antecedentes.html", "Antecedentes", "Antecedentes", "Archivo de incidentes con pirotecnia en {municipio}, con fuente y estado de verificación."),
    ("ley.html", "Marco legal", "Marco legal", "Qué normas aplican, qué autoridad es competente y dónde está el vacío."),
    ("acciones.html", "Acciones", "Acciones", "Las vías formales en orden: información pública, denuncia ambiental, derechos humanos y petición municipal."),
    ("registro.html", "Registro", "Registro de episodios", "Episodios de detonaciones registrados por vecinos y revisados antes de publicarse."),
    ("tramites.html", "Trámites", "Estado de los trámites", "Seguimiento público de las solicitudes y denuncias presentadas."),
    ("sumate.html", "Súmate", "Súmate", "Mensajes listos para compartir e invitaciones para organizaciones aliadas."),
    ("metodologia.html", "Método", "Método y privacidad", "Cómo se recogen, revisan y publican los datos, y qué no se publica nunca."),
    ("fuentes.html", "Fuentes", "Fuentes", "Todas las fuentes del sitio, con enlace al original."),
    ("reportar.html", "Registrar", "Registrar un episodio", "Cómo registrar una noche de detonaciones sin exponerte."),
]

OBLIGATORIAS = ["nombre", "lema", "municipio", "jurisdiccion", "fecha_revision"]
CSV_CABECERAS = {
    "registro.csv": ["fecha", "hora", "sector", "tipo", "cantidad", "efectos", "publicado"],
    "tramites.csv": ["tramite", "institucion", "presentado", "plazo", "estado", "expediente"],
    "archivo.csv": ["fecha", "lugar", "tipo_evento", "fallecidos", "heridos", "fuente_nombre", "fuente_url", "verificado"],
}

FAVICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E"
           "%3Crect width='64' height='64' rx='14' fill='%232e5a3c'/%3E"
           "%3Cpath d='M41 14a20 20 0 1 0 9 30A16 16 0 0 1 41 14z' fill='%23f7f5f0'/%3E%3C/svg%3E")


class ErrorConfig(Exception):
    pass


def leer_config(ruta):
    try:
        cfg = json.loads(Path(ruta).read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise ErrorConfig("No existe la configuración: %s" % ruta)
    except json.JSONDecodeError as e:
        raise ErrorConfig("La configuración no es JSON válido (línea %d): %s" % (e.lineno, e.msg))
    faltan = [k for k in OBLIGATORIAS if not str(cfg.get(k, "")).strip()]
    if faltan:
        raise ErrorConfig("Faltan campos obligatorios: " + ", ".join(faltan))
    # Un valor entre corchetes es una plantilla sin rellenar: no se construye.
    sin_rellenar = [k for k in OBLIGATORIAS if re.search(r"\[[^\]]+\]", str(cfg.get(k, "")))]
    if sin_rellenar:
        raise ErrorConfig(
            "Estos campos todavía tienen marcadores sin rellenar: " + ", ".join(sin_rellenar) +
            "\nSustituí los valores entre corchetes en la configuración antes de construir.")
    for k in ("dominio", "formulario_url", "formulario_embed", "registro_csv", "tramites_csv", "archivo_csv", "repositorio"):
        v = str(cfg.get(k, "")).strip()
        if v and not v.startswith("https://"):
            raise ErrorConfig("«%s» debe empezar por https:// o quedar vacío (valor actual: %s)" % (k, v))
    if cfg.get("dominio") and not cfg["dominio"].endswith("/"):
        cfg["dominio"] += "/"
    jur = PLANTILLA / "jurisdicciones" / (cfg["jurisdiccion"] + ".html")
    if not jur.exists():
        disponibles = sorted(p.stem for p in (PLANTILLA / "jurisdicciones").glob("*.html") if not p.stem.endswith("-fuentes"))
        raise ErrorConfig("Jurisdicción «%s» sin archivo. Disponibles: %s" % (cfg["jurisdiccion"], ", ".join(disponibles)))
    return cfg


def lista_html(items):
    return "\n".join("<li>%s</li>" % html.escape(str(i)) for i in items)


def tokens(cfg):
    e = lambda v: html.escape(str(v), quote=True)
    t = {k: e(v) for k, v in cfg.items() if isinstance(v, (str, int, float))}
    for k, v in (cfg.get("autoridades") or {}).items():
        t["autoridades." + k] = e(v)
    t["lista_sectores"] = lista_html(cfg.get("sectores") or ["(sin sectores definidos)"])
    t["lista_peticiones"] = lista_html(cfg.get("peticiones") or [])
    t["sectores_texto"] = e(", ".join(cfg.get("sectores") or []))
    contacto = str(cfg.get("contacto", "")).strip()
    t["contacto_html"] = ('Contacto: <a href="mailto:%s">%s</a>.' % (e(contacto), e(contacto))) if contacto else "Sin correo público de contacto: usa el formulario de registro."
    repo = str(cfg.get("repositorio", "")).strip()
    t["enlace_escritos"] = ('<a href="%sescritos">modelos de escritos en el repositorio</a>' % e(repo.rstrip("/") + "/tree/main/")) if repo else "modelos de escritos (pídelos al equipo coordinador)"
    t["credito"] = ('Construido con la plantilla abierta <a href="%s">Expediente ciudadano</a>.' % e(repo)) if repo else "Construido con la plantilla abierta Expediente ciudadano."
    for k in ("municipio", "region", "nombre"):
        t[k + "_attr"] = e(cfg[k])
    return t


def sustituir(texto, t, origen):
    def rep(m):
        clave = m.group(1).strip()
        if clave not in t:
            raise ErrorConfig("Marcador sin valor {{%s}} en %s" % (clave, origen))
        return str(t[clave])
    return re.sub(r"\{\{\s*([\w.]+)\s*\}\}", rep, texto)


def meta_social(cfg, archivo, titulo, desc):
    if not cfg.get("dominio"):
        return "<!-- Sin dominio configurado: no se generan etiquetas para redes sociales. -->\n"
    url = cfg["dominio"] + ("" if archivo == "index.html" else archivo)
    e = lambda v: html.escape(str(v), quote=True)
    out = ['<link rel="canonical" href="%s">' % e(url),
           '<meta property="og:type" content="website">',
           '<meta property="og:locale" content="%s">' % e(cfg.get("locale", "es_419")),
           '<meta property="og:site_name" content="%s">' % e(cfg["nombre"]),
           '<meta property="og:title" content="%s">' % e(titulo),
           '<meta property="og:description" content="%s">' % e(desc),
           '<meta property="og:url" content="%s">' % e(url)]
    img = str(cfg.get("imagen_social", "")).strip()
    if img:
        out += ['<meta property="og:image" content="%s">' % e(cfg["dominio"] + Path(img).name),
                '<meta property="og:image:width" content="1200">',
                '<meta property="og:image:height" content="630">',
                '<meta name="twitter:card" content="summary_large_image">']
    else:
        out.append('<meta name="twitter:card" content="summary">')
    return "\n".join(out) + "\n"


def construir(ruta_cfg, salida):
    cfg = leer_config(ruta_cfg)
    carpeta_cfg = Path(ruta_cfg).resolve().parent
    salida = Path(salida).resolve()
    protegidas = {"plantilla", "ejemplo", "mi-sitio", "guia", "escritos", "herramientas", "formatos", ".git"}
    if salida == RAIZ or any(p in protegidas for p in salida.parts[-3:]):
        raise ErrorConfig("La salida no puede ser una carpeta de trabajo ni el repositorio: %s" % salida)
    if salida.exists():
        # Borrar solo una carpeta de salida reconocible, o una que esté vacía.
        # Una ruta mal escrita (Documents, el escritorio, la raíz del disco) se rechaza.
        reconocidas = {"_site", "sitio", "dist", "build", "public"}
        if salida.name not in reconocidas and any(salida.iterdir()):
            raise ErrorConfig(
                "La carpeta de salida ya existe y no está vacía: %s\n"
                "Borrala vos mismo, o usá un nombre reconocido (_site, sitio, dist, build, public)." % salida)
        shutil.rmtree(salida)
    (salida / "datos").mkdir(parents=True)

    t = tokens(cfg)
    base = (PLANTILLA / "base.html").read_text(encoding="utf-8")
    jur = cfg["jurisdiccion"]
    t["ley"] = sustituir((PLANTILLA / "jurisdicciones" / (jur + ".html")).read_text(encoding="utf-8"), t, jur + ".html")
    fj = PLANTILLA / "jurisdicciones" / (jur + "-fuentes.html")
    t["fuentes_ley"] = sustituir(fj.read_text(encoding="utf-8"), t, fj.name) if fj.exists() else "<p>Sin fuentes jurídicas cargadas para esta jurisdicción.</p>"

    config_js = {k: cfg.get(k, "") for k in ("dominio", "formulario_url", "formulario_embed", "registro_csv", "tramites_csv", "archivo_csv")}
    config_js = json.dumps(config_js, ensure_ascii=False).replace("</", "<\\/")
    aviso = ('<p class="demo" role="note">Sitio de demostración: los datos son ficticios. '
             'No describe ningún lugar real.</p>\n') if cfg.get("demo") else ""
    pie = sustituir((PLANTILLA / "paginas" / "_pie.html").read_text(encoding="utf-8"), t, "_pie.html")

    for archivo, menu, titulo, desc in PAGINAS + [("404.html", None, "Página no encontrada", "La dirección no existe.")]:
        fuente = PLANTILLA / "paginas" / archivo
        contenido = sustituir(fuente.read_text(encoding="utf-8"), t, archivo)
        desc_txt = desc.format(**{k: cfg.get(k, "") for k in ("lema", "municipio")})
        titulo_pag = titulo or cfg["nombre"]
        nav = "".join(
            '<a href="%s"%s%s>%s</a>' % (a, ' class="go"' if a == "reportar.html" else "",
                                         ' aria-current="page"' if a == archivo else "", html.escape(m))
            for a, m, _, _ in PAGINAS)
        doc = base
        reemplazos = {
            "{{idioma}}": html.escape(cfg.get("idioma", "es")),
            "{{titulo_completo}}": html.escape(titulo_pag if not titulo else "%s · %s" % (titulo, cfg["nombre"])),
            "{{descripcion_pagina}}": html.escape(desc_txt, quote=True),
            "{{favicon}}": FAVICON,
            "{{meta_social}}": "" if archivo == "404.html" else meta_social(cfg, archivo, titulo_pag, desc_txt),
            "{{config_js}}": config_js,
            "{{aviso_demo}}": aviso,
            "{{nombre}}": html.escape(str(cfg.get("nombre_corto") or cfg["nombre"])),
            "{{nav}}": nav,
            "{{contenido}}": contenido,
            "{{pie}}": pie,
        }
        for k, v in reemplazos.items():
            if doc.count(k) != 1:
                raise ErrorConfig("La plantilla base debe tener exactamente un %s" % k)
            doc = doc.replace(k, v)
        if archivo == "404.html":
            doc = doc.replace('<meta name="theme-color"', '<meta name="robots" content="noindex">\n<meta name="theme-color"', 1)
            # Estilos propios: el 404 se sirve en rutas de cualquier profundidad,
            # así que no puede depender de estilo.css ni de rutas relativas.
            propio = ("<style>body{margin:0;background:#f7f5f0;color:#141a1d;"
                      "font:17px/1.6 system-ui,-apple-system,'Segoe UI',Roboto,sans-serif}"
                      "@media(prefers-color-scheme:dark){body{background:#0e1417;color:#e9e4d9}a{color:#6cbcd8}}"
                      ".wrap{max-width:1080px;margin:0 auto;padding:48px 16px}"
                      "a{color:#1f5f7a}.eyebrow{font-size:13px;font-weight:700;letter-spacing:.08em;"
                      "text-transform:uppercase;margin:0 0 12px}h1{font-size:clamp(30px,4.6vw,46px);line-height:1.15}"
                      ".lede{font-size:19px;max-width:60ch}.row{display:flex;gap:10px;flex-wrap:wrap;margin-top:22px}"
                      ".btn{display:inline-block;padding:11px 18px;border-radius:10px;text-decoration:none;font-weight:700}"
                      ".pri{background:#1f5f7a;color:#fff}.sec{box-shadow:inset 0 0 0 2px #1f5f7a}</style>")
            doc = doc.replace("</head>", propio + "</head>", 1)
            if cfg.get("dominio"):
                doc = doc.replace("<head>", '<head>\n<base href="%s">' % html.escape(cfg["dominio"], quote=True), 1)
        resto = re.findall(r"\{\{[^}]*\}\}", doc)
        if resto:
            raise ErrorConfig("Quedaron marcadores sin sustituir en %s: %s" % (archivo, ", ".join(sorted(set(resto)))))
        (salida / archivo).write_text(doc, encoding="utf-8", newline="\n")

    for f in ("estilo.css", "sitio.js"):
        shutil.copyfile(PLANTILLA / f, salida / f)

    datos = carpeta_cfg / "datos"
    for nombre, cab in CSV_CABECERAS.items():
        origen = datos / nombre
        destino = salida / "datos" / nombre
        if origen.exists():
            primera = origen.read_text(encoding="utf-8-sig").splitlines()[:1]
            tiene = [c.strip().lower() for c in (primera[0].split(",") if primera else [])]
            faltan = [c for c in cab if c not in tiene and not (nombre == "registro.csv" and c == "publicado")]
            if faltan:
                raise ErrorConfig("%s no tiene las columnas: %s" % (origen, ", ".join(faltan)))
            shutil.copyfile(origen, destino)
        else:
            destino.write_text(",".join(cab) + "\n", encoding="utf-8", newline="\n")

    img = str(cfg.get("imagen_social", "")).strip()
    if img:
        src = (carpeta_cfg / img).resolve()
        if not src.exists():
            raise ErrorConfig("No existe la imagen social: %s" % src)
        shutil.copyfile(src, salida / src.name)

    (salida / "robots.txt").write_text("User-agent: *\nAllow: /\n" if not cfg.get("demo") else "User-agent: *\nDisallow: /\n", encoding="utf-8", newline="\n")
    (salida / ".nojekyll").write_text("", encoding="utf-8")
    (salida / "_headers").write_text(
        "/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n"
        "  Permissions-Policy: geolocation=(), microphone=(), camera=()\n", encoding="utf-8", newline="\n")
    return salida, len(PAGINAS) + 1


def main(argv=None):
    ap = argparse.ArgumentParser(description="Genera el sitio estático del expediente ciudadano.")
    ap.add_argument("config", nargs="?", default=str(RAIZ / "mi-sitio" / "configuracion.json"))
    ap.add_argument("--salida", default=str(RAIZ / "sitio"))
    a = ap.parse_args(argv)
    try:
        salida, n = construir(a.config, a.salida)
    except ErrorConfig as e:
        print("ERROR: " + str(e), file=sys.stderr)
        return 1
    print("Listo: %d páginas en %s" % (n, salida))
    print("Comprueba con: python herramientas/verificar.py \"%s\"" % salida)
    return 0


if __name__ == "__main__":
    sys.exit(main())
