# Atlas de criaturas

Servicio de lectura para el juego Android Cuadritos. Incluye SQLite y los archivos estáticos de 171 criaturas. Los 18 tipos individuales y las 153 parejas distintas cubren todas las selecciones de la cuadrícula. Cada criatura tiene cuatro sprites, dos ilustraciones, una voz Ogg y seis estadísticas. Las 57 familias tienen tres etapas.

## Ejecutar

En Python 3.12, instala `pip install -r requirements.txt` y ejecuta `uvicorn main:app` desde este directorio. Consulta `http://127.0.0.1:8000/api/v2/creature/albebris/`. Para un dispositivo físico configura el origen HTTPS como se indica en [Despliegue](DEPLOYMENT.md).

## Contratos del juego

| Consumidor Android | Ruta bajo /api/v2/ | Datos utilizados |
|---|---|---|
| Cuadrícula y totalizadores | type/{id o nombre} | creatures[].creature.name, slot. Cruza los nombres de ambos tipos |
| Búsqueda, galería y detalle | creature/{id o nombre} | id, name, types[].type.name, stats[].base_stat y stat.name |
| Coil y MediaPlayer | Enlaces del detalle | sprites.front_default, front_shiny, other.official-artwork, cries.latest y legacy opcional |
| Familia evolutiva | species/{id o nombre} | Último segmento de evolution_chain.url |
| Diálogo de evolución | evolution-chain/{id} | Árbol recursivo de species.name y evolves_to |
| Herramientas de catálogo | creature/?limit=20&offset=0 | count, previous, next, results |

El cliente original usa Kotlin, Compose, Retrofit y Gson. Las listas y consultas se conservaban en mapas en memoria y los descubrimientos en una lista de Compose. El menú de medallas cuenta identificadores descubiertos. El cliente no solicita regiones, movimientos, objetos ni habilidades. Las relaciones elementales mostradas se definen en Android. La búsqueda tenía un nombre inicial fijo y sondeaba tres sufijos para detectar formas adicionales. La adaptación usa Albebris y sigue las familias explícitas. Los cambios de rutas y de claves en las listas de tipos requieren la adaptación del cliente incluida en el directorio de trabajo del juego.

## Mantener el catálogo

Añade registros a `catalog.json` con un ID nuevo, un nombre único, uno o dos tipos y un identificador de familia. Conserva los ID y nombres publicados. Para reconstruir los archivos en una copia de trabajo, instala `pip install -r requirements-dev.txt`, ejecuta `python build_catalog.py` y después `python -m pytest -q`. Revisa y publica en el mismo commit el manifiesto, SQLite y los archivos generados. Incrementa la versión del catálogo en `main.py`.

Consulta [procedencia](THIRD_PARTY_LICENSES.md) y [despliegue y pruebas móviles](DEPLOYMENT.md).
