# Seguridad y privacidad

Este proyecto documenta un problema público, pero trabaja con personas que pueden quedar expuestas.
La privacidad es parte del diseño, no un extra.

## Qué NO debe estar nunca en este repositorio

- Nombres, correos, teléfonos o direcciones de vecinos, de personas lesionadas o de organizadores.
- Archivos (audio, video, fotos) con coordenadas o metadatos personales.
- La hoja de respuestas de un formulario: contiene texto libre, contactos y archivos.
- Tokens, claves, o el correo personal de quien administra formularios y hojas de cálculo.
- Rutas locales del equipo de quien contribuye.

La carpeta `mi-sitio/datos/` está en `.gitignore` justamente para eso. No la fuerces.

## Si encontrás una exposición

1. **No abras un issue público** con el dato dentro.
2. Escribí al mantenedor indicando archivo y cadena exacta, sin repetir el dato sensible en el título.
3. Si el dato ya está en el historial de git, hay que reescribirlo: borrar el archivo no alcanza porque los
   clones y los forks conservan los commits anteriores.

## Modelo de amenaza del proyecto

| Actor | Riesgo | Mitigación |
|---|---|---|
| Quien reporta | Represalia social o económica | No se pide nombre; se publican solo seis campos |
| Quien firma un escrito | Quedar identificado | Firmantes distintos del núcleo; rotación |
| Quien mantiene el sitio | Correlación de identidad | Cuentas separadas; sin datos personales en el árbol |
| Adoptantes | Publicar datos reales por error | `mi-sitio/datos/` ignorado; moderación por defecto en «no publicar» |

## Límite honesto

Ninguna plantilla puede garantizar anonimato frente a una investigación determinada. Lo que hace es evitar
las filtraciones evitables: datos en el repositorio, metadatos, hojas publicadas de más y registros sin
revisar.
