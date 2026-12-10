# Cómo contribuir

Gracias por querer continuarlo. Este repositorio está pensado para que sobreviva a quien lo empezó.

La guía completa está en [`guia/08-CONTRIBUIR.md`](guia/08-CONTRIBUIR.md). Resumen:

## Tipos de aporte

- **Corrección de un dato:** decí qué dice el sitio, qué dice la fuente y el enlace. Sin fuente no se evalúa.
- **Jurisdicción nueva:** copiá `plantilla/jurisdicciones/plantilla.html` a `tu-pais.html`, completá solo lo
  que hayas verificado en el texto oficial y agregá las fuentes en `tu-pais-fuentes.html`.
- **Mejora del método:** guías, modelos de escrito, criterios de moderación.
- **Traducción** de las páginas.

## Reglas

1. Un tema por cambio.
2. Si tocás `construir.py` o `plantilla/`, corré `python construir.py ejemplo/configuracion.json --salida _site`
   y `python herramientas/verificar.py _site`, y pegá la salida en el cambio.
3. Toda norma se cita con artículo y enlace oficial.
4. Todo estudio se cita con DOI.
5. **Nunca** datos personales, ni de municipios reales sin su permiso, ni cifras sin fuente.
6. Nada de contenido partidario.

## Licencias

Al contribuir aceptás que tu código se publique bajo MIT y tus textos bajo CC BY-SA 4.0.
Ver `LICENSE` y `LICENCIA-TEXTOS.md`.

## Antes de abrir un cambio

- ¿El cambio hace que el sitio afirme algo sin fuente? Entonces no va.
- ¿Agrega una norma que no leíste? Entonces no va.
- ¿Expone a alguien? Entonces no va.
