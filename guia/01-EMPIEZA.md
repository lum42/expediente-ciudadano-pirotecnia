# Empezar

## 1. Copiá la configuración

```
ejemplo/configuracion.json  ->  mi-sitio/configuracion.json
```

## 2. Cambiá estos campos

| Campo | Qué es | Ejemplo |
|---|---|---|
| `nombre` | Título del sitio | «[MUNICIPIO] también necesita dormir» |
| `nombre_corto` | Opcional: versión breve para la cabecera | «Expediente ciudadano» |
| `lema` | Una frase: qué pedís y para quién | «Pedimos horario, permisos y control» |
| `municipio` | Nombre del municipio | «[MUNICIPIO]» |
| `region` | Departamento o provincia | «[REGION]» |
| `jurisdiccion` | Archivo legal a usar | `guatemala` |
| `sectores` | Zonas del municipio | `["Centro","Zona 4"]` |
| `peticiones` | Las medidas concretas | lista de frases |
| `fecha_revision` | Cuándo se revisaron los datos | «10 de diciembre de 2026» |
| `dominio` | Tu dirección final, con `/` al final | `https://mi-sitio.pages.dev/` |
| `contacto` | Correo público, o vacío | `` |
| `demo` | `false` para publicar | `false` |

## 3. Generá y mirá

```bash
python construir.py
python herramientas/verificar.py sitio
python -m http.server 8000 --directory sitio
```

El generador falla a propósito si falta un campo, si una jurisdicción no existe o si un CSV no tiene
las columnas esperadas. Es mejor que falle aquí que en público.

## 4. Antes de publicar

- Leé `02-ANONIMATO.md` y decidí quién firma.
- Reemplazá los datos de ejemplo por los tuyos.
- Revisá cada afirmación de `evidencia.html`: si no tiene fuente, bajala a «por confirmar».

## 5. Qué NO tocar sin entender

`construir.py` y `plantilla/base.html`. Si los cambiás, corré `verificar.py` siempre.
