# Expediente ciudadano contra la pirotecnia nocturna

Plantilla abierta para documentar detonaciones pirotécnicas nocturnas, exigir información pública y
pedir medidas concretas a las autoridades. Pensada para cualquier municipio, no para uno solo.

**Sitio de demostración:** la dirección que GitHub Pages asigne a este repositorio
(*Settings → Pages*). La demostración usa un municipio ficticio y datos inventados.

La demostración usa un municipio ficticio y datos inventados. No describe ningún lugar real.

---

## Qué resuelve

Un vecino que se despierta a las 3 de la mañana con bombas no necesita otra queja en redes: necesita
un expediente. Esta plantilla arma ese expediente en cuatro piezas:

1. **Un sitio público** que presenta el problema con fuentes, sin exagerar y sin acusar a nadie.
2. **Un registro vecinal** de episodios, moderado y sin datos personales.
3. **Un archivo histórico** de incidentes, con fuente y estado de verificación.
4. **Un método de exigibilidad**: solicitudes de información, denuncia ambiental, queja por omisión y
   petición municipal, con plazos y modelos de escrito.

## Qué NO es

- No es asesoría legal.
- No es una campaña contra ninguna religión: las procesiones, la música y los castillos de luces
  pueden seguir.
- No inventa cifras. Cada afirmación del sitio lleva su nivel de evidencia.
- No es un producto terminado: es una base para que otro la continúe.

## Empezar en cinco minutos

```bash
git clone <URL-de-este-repositorio>
cd expediente-ciudadano-pirotecnia
python construir.py ejemplo/configuracion.json --salida _site
python herramientas/verificar.py _site
python -m http.server 8000 --directory _site
```

Abrí http://localhost:8000 y mirá la demostración.

Para tu municipio: copiá `ejemplo/configuracion.json` a `mi-sitio/configuracion.json`, cambiá los
campos y generá con `python construir.py` (sin argumentos usa esa ruta).

## Estructura

```
construir.py              genera el sitio desde la configuración
plantilla/
  base.html               esqueleto de cada página
  paginas/                las once páginas, con marcadores
  estilo.css              estilos propios, sin dependencias
  sitio.js                registro, archivo y trámites desde CSV
  jurisdicciones/         guatemala.html y una plantilla vacía
ejemplo/                  configuración y datos ficticios de demostración
mi-sitio/                 tu configuración y tus datos reales
guia/                     documentación de uso y de método
escritos/                 modelos de solicitud y denuncia
herramientas/             verificación y huellas de archivos
formatos/                 planillas CSV vacías
```

## Requisitos

Python 3.10 o superior (`construir.py` usa `Path.write_text(..., newline=)`, que existe desde 3.10).
Nada más: ni dependencias, ni conexión a internet para construir.

## Documentación

- [Empezar](guia/01-EMPIEZA.md) — qué cambiar, en qué orden.
- [Anonimato y firmas](guia/02-ANONIMATO.md) — la contradicción legal y cómo se resuelve.
- [Método y evidencia](guia/03-METODO.md) — cómo se documenta para que aguante una impugnación.
- [Datos y moderación](guia/04-DATOS.md) — CSV, formulario y qué se publica.
- [Escritos](guia/05-ESCRITOS.md) — qué presentar y en qué orden.
- [Comunicación](guia/06-COMUNICACION.md) — qué decir y qué no.
- [Publicar](guia/07-PUBLICAR.md) — Cloudflare Pages y GitHub Pages.
- [Contribuir](guia/08-CONTRIBUIR.md) — cómo continuar este repositorio.
- [Riesgos](guia/09-RIESGOS.md) — lo que puede salir mal.

## Licencias

- Código: MIT (`LICENSE`).
- Textos y guías: CC BY-SA 4.0 (`LICENCIA-TEXTOS.md`).

## Alcance

Esta plantilla no está afiliada a ninguna organización. Si la usás, tu sitio y tus decisiones son
tuyos. Los datos de ejemplo son ficticios.
