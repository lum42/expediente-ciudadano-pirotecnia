# Publicar

## Cloudflare Pages (arrastrar y soltar)

1. Generá: `python construir.py --salida _site` (el README y el CI usan `_site`; el valor por defecto es `sitio`).
2. Verificá: `python herramientas/verificar.py _site`
3. Entrá a Cloudflare Pages, *Create project*, *Direct upload*.
4. Arrastrá **la carpeta `_site` completa**.
5. Copiá la dirección que te da y ponela en `dominio`, con `/` al final.
6. Volvé a generar y a subir: ahora las etiquetas para redes y los enlaces copiados funcionan.

## GitHub Pages

1. Subí el repositorio a GitHub.
2. En *Settings → Pages*, elegí *GitHub Actions*.
3. El flujo `.github/workflows/publicar.yml` construye la demostración y la publica.

El flujo publica **la demostración**, no tus datos reales. Tus datos van en `mi-sitio/`, que no se sube.

## Después de publicar

- Forzá la vista previa de las redes con el depurador de Facebook; si no, se queda la caché vieja.
- Abrí una ruta inexistente: debe dar 404, no la portada.
- Abrí la portada en un teléfono angosto y comprobá que nada se desborda.

## `_headers`

Solo funciona en Cloudflare Pages y Netlify. En GitHub Pages se ignora: no es un error.
