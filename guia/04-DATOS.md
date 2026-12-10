# Datos, formulario y moderación

## Los tres CSV

Están en `mi-sitio/datos/`. Se editan en cualquier planilla y se guardan como CSV.

**registro.csv** — lo que se publica en el sitio.

```
fecha,hora,sector,tipo,cantidad,efectos,publicado
```

`publicado` acepta `si`, `x`, `1` o `true`. Si está vacío, dice `no` o la columna **no existe**, la fila
**no** se muestra. El valor seguro por defecto es no publicar: un registro sin revisar nunca debe quedar
expuesto por un descuido de formato.

**tramites.csv** — seguimiento de solicitudes.

```
tramite,institucion,presentado,plazo,estado,expediente
```

**archivo.csv** — antecedentes históricos.

```
fecha,lugar,tipo_evento,fallecidos,heridos,fuente_nombre,fuente_url,verificado
```

`verificado` solo dice `si` cuando alguien leyó la fuente primaria. Todo lo demás sale como «por confirmar».

## Formulario

El sitio no incluye backend. Dos caminos:

1. **Formulario externo** (Tally, Google Forms, Formspree). Poné la URL pública en `formulario_url` y el
   enlace de inserción en `formulario_embed`. El sitio lo muestra embebido y con enlace.
2. **Sin formulario.** El sitio explica qué anotar y cómo enviarlo cuando exista.

Cualquiera de los dos sirve. Lo que no sirve es un formulario que parece enviar y no envía: si no está
conectado, decilo en la página.

## Moderación

1. Recibís el registro, sin nombre.
2. Quitás datos personales, direcciones exactas y detalles identificables.
3. Contrastás coherencia: hora, sector, tipo, cantidad.
4. Publicás con la etiqueta que corresponde.
5. Si corregís algo, dejás constancia.

## La hoja de respuestas NO se publica

El formulario guarda respuestas con texto libre, correos opcionales y archivos con coordenadas. Esa hoja
es privada. A la hoja pública van solo las seis columnas de `registro.csv` y solo filas ya revisadas.

**Este es el error más caro posible:** publicar la hoja de respuestas expone a las personas que confiaron
en el anonimato.
