# IndustrialData Â· VersiÃ³n guiada individual

**UT1 Â· SBD Â· RA1 Â· IES Ataulfo Argenta Â· Castro Urdiales**

ConstruirÃ¡s una plataforma de datos industrial con seis mÃ¡quinas, cuatro fuentes, escenarios S01â€“S08 y un panel de calidad, energÃ­a e incidencias. Recibes herramientas y componentes preparados para centrar tu trabajo en el tratamiento de los datos, las pruebas y la interpretaciÃ³n de resultados.

**[Leer el enunciado guiado y la rÃºbrica](https://iesataulfoargentasor.github.io/industrialdata-ut1-guiado/enunciado.html)** Â· [GuÃ­a de actividades](docs/GUIA.md) Â· [Requisitos y evidencias](docs/EVIDENCIAS.md)

## 1. QuÃ© recibes y quÃ© completas

![Arquitectura guiada: azul proporcionado, naranja trabajo del alumno](docs/diagramas/arquitectura.svg)

| Proporcionado y utilizable | Tu aportaciÃ³n individual |
|---|---|
| Docker, PostgreSQL y persistencia | Explicar servicios y justificar decisiones |
| Simulador reproducible y catÃ¡logo SQL | Explorar fuentes y parÃ¡metros; verificar los casos |
| Lectura JSON/CSV/SQL, trazabilidad y publicaciÃ³n atÃ³mica | A1 validaciÃ³n y normalizaciÃ³n; A2 duplicados y conflictos |
| IntegraciÃ³n temporal de producciÃ³n/mantenimiento y agrupador de episodios | A3 umbrales; A4 reglas de consumo y paradas; explicar relaciones |
| Estructura de indicadores y panel completo | A5 integraciÃ³n de energÃ­a; A6 intensidad evaluable |
| Infraestructura de experimentos y pruebas | A7 agregaciÃ³n equivalente pandas/Spark; aÃ±adir pruebas y analizar mediciones |

El cÃ³digo proporcionado NO acredita que lo hayas escrito. Identifica tu contribuciÃ³n en el informe. El generador incluye los escenarios conocidos para probar: el detector no debe leer `escenarios_esperados.json`.

```mermaid
flowchart LR
  G["PROPORCIONADO: simulador"] --> R["Raw: originales"]
  R --> IO["PROPORCIONADO: lectura y trazabilidad"]
  DB[("PROPORCIONADO: catÃ¡logo SQL")] --> IO
  IO --> A["ALUMNO: A1 validar + A2 duplicados"]
  A --> Q["Rechazos con motivo"]
  A --> S["Silver: datos preparados"]
  S --> B["ALUMNO: A3-A6 reglas y energÃ­a"]
  B --> P["PROPORCIONADO: publicar Gold y conservar Ãºltimo resultado vÃ¡lido"]
  P --> UI["PROPORCIONADO: panel de tres vistas"]
  S --> E["ALUMNO: A7 pandas/Spark e interpretaciÃ³n"]
  classDef dado fill:#e8f2ff,stroke:#175b87,color:#17354d;
  classDef alumno fill:#fff0d4,stroke:#a4650b,color:#49310c;
  class G,IO,DB,P,UI dado;
  class A,B,E alumno;
```

## 2. Crear TU repositorio

1. Inicia sesiÃ³n en GitHub y abre [Use this template â†’ Create a new repository](https://github.com/iesataulfoargentasor/industrialdata-ut1-guiado/generate).
2. En **Owner**, selecciona **TU usuario**, no `iesataulfoargentasor`. Nombre sugerido: `industrialdata-guiado`.
3. El resultado serÃ¡ `github.com/TU_USUARIO/industrialdata-guiado`. El profesor proporciona la plantilla; tu copia pertenece a tu cuenta.
4. Puedes hacerlo privado invitando al profesor, o pÃºblico para tu portfolio. Es individual.
5. Copia la URL de **Code â†’ HTTPS** de TU repositorio y clÃ³nala:

```console
git clone https://github.com/TU_USUARIO/industrialdata-guiado.git
cd industrialdata-guiado
```

Sustituye `TU_USUARIO` por tu usuario real. No necesitas `git init` ni cambiar `origin`. La copia no recibe automÃ¡ticamente futuras actualizaciones de la plantilla. Pages lo publica el profesor; no necesitas activarlo en tu repositorio.

## 3. Arrancar y generar los datos

Necesitas Git, Docker Desktop con motor Linux y conexiÃ³n para la primera construcciÃ³n. No necesitas instalar Python o PostgreSQL en Windows. Ejecuta todo desde la carpeta de este README.

En PowerShell, una vez por clon nuevo:

```powershell
Copy-Item .env.example .env
```

En Linux/macOS usa `cp .env.example .env`. Si `.env` ya existe, revÃ­salo sin sobrescribirlo. El puerto por defecto es **8503**, separado de las otras versiones. Cambia `DASHBOARD_PORT` si estÃ¡ ocupado. La contraseÃ±a de ejemplo es solo para el entorno local.

```console
docker compose config --quiet
docker compose build pipeline
docker compose up -d --wait db dashboard
docker compose run --rm pipeline python scripts/check_infra.py
docker compose run --rm pipeline python -m pytest -q -m infra
docker compose run --rm simulator
```

Ahora hay seis mÃ¡quinas, catÃ¡logo PostgreSQL y archivos reales en `data/raw/`, generados de forma sintÃ©tica. El generador predeterminado cubre 24 horas; la llegada tardÃ­a estÃ¡ en `data/late/`. Abre [el panel local](http://localhost:8503): todavÃ­a no hay resultados publicados. Esto es correcto.

**Resultado inicial esperado:** 4 pruebas de infraestructura pasan. Las pruebas del alumno y del recorrido completo **fallan con `NotImplementedError`** hasta completar las actividades; no son una soluciÃ³n validada ni debes convertirlas en `skip`.

## 4. Completar el procesamiento

Edita `src/industrialdata/alumno.py` siguiendo [A1â€“A6](docs/GUIA.md). Los archivos estÃ¡n montados dentro de Docker: una ejecuciÃ³n nueva utiliza tus cambios sin reconstruir la imagen. Empieza por los casos pequeÃ±os:

```console
docker compose run --rm pipeline python -m pytest tests/test_alumno.py -q -k A1
docker compose run --rm pipeline python -m pytest tests/test_alumno.py -q -k A2
```

ContinÃºa con A3â€“A6. Para A7 editarÃ¡s `src/industrialdata/experimentos.py`. Cuando A1â€“A6 estÃ©n listas:

```console
docker compose run --rm pipeline
docker compose run --rm pipeline python -m pytest -q -m integracion
```

Al principio el pipeline termina con cÃ³digo 2 y explica la primera actividad pendiente. No publica resultados ficticios. Cuando lo completes, el panel mostrarÃ¡ tus incidencias, producciÃ³n, energÃ­a y calidad. Recarga la pÃ¡gina para leer la Ãºltima publicaciÃ³n.

El panel recibe un contrato fijo: `current.json` apunta a `snapshots/<run_id>/`, con `silver/telemetry.parquet`, `gold/episodes.parquet`, `gold/metrics.parquet`, `gold/quality.parquet` e informes. La escritura, Avro y el cambio atÃ³mico del puntero estÃ¡n proporcionados en `run.py`; evita romper ese contrato.

## 5. RepeticiÃ³n, llegada tardÃ­a y persistencia

Repite `docker compose run --rm pipeline`: no debe aÃ±adir observaciones ya aceptadas. DespuÃ©s incorpora el lote tardÃ­o y vuelve a ejecutar:

```console
docker compose run --rm pipeline python -c "import shutil; shutil.copyfile('/data/late/telemetry_002.jsonl','/data/raw/telemetry_002.jsonl')"
docker compose run --rm pipeline
docker compose run --rm pipeline python scripts/persistence.py before
docker compose down
docker compose up -d --wait db dashboard
docker compose run --rm pipeline python scripts/persistence.py after
```

Esto prueba recreaciÃ³n de contenedores, **no reinicio del motor Docker**. Para comprobar el reinicio de Docker Desktop, toma una captura `before`, reinÃ­cialo y espera al motor, levanta servicios y ejecuta `after` sin regenerar datos. Documenta quÃ© hiciste. Nunca uses `down -v` si quieres conservar PostgreSQL.

Los archivos viven en `data/` y SQL en el volumen `industrialdata-guiado_pgdata`. SQL se inicializa al crear un volumen vacÃ­o; editar el SQL no migra una base existente. Las otras versiones usan nombres de proyecto distintos. No ejecutes dos copias de esta versiÃ³n a la vez en un mismo ordenador sin personalizar tambiÃ©n proyecto, imagen y puerto.

## 6. Experimentos de UT1

Sigue [la guÃ­a de experimentos](docs/EXPERIMENTOS.md) para estudiar complejidad, formatos, 100.000 y un millÃ³n de observaciones y comparaciÃ³n pandas/Spark. Los scripts gestionan repeticiÃ³n y mediciÃ³n; tÃº completas A7, compruebas equivalencia e interpretas resultados. No hay tiempos de referencia inventados.

## 7. Entrega individual

Repositorio personal, commit/etiqueta, README adaptado, notebook ejecutado, informe y vÃ­deo segÃºn el enunciado. Declara los mÃ³dulos proporcionados y enlaza tus cambios. Usa issues, ramas y revisiones propias siguiendo [CONTRIBUTING.md](CONTRIBUTING.md). No subas `.env`, histÃ³ricos ni resultados privados del profesor.

DedicaciÃ³n orientativa: **12â€“14 horas para las actividades principales**. Los experimentos se integran en las sesiones de UT1. El profesor concretarÃ¡ el calendario y las fechas en Moodle.

## 8. Mapa de archivos

```text
src/industrialdata/alumno.py        A1â€“A6: completar
src/industrialdata/experimentos.py  A7: completar
src/industrialdata/generate.py      Simulador proporcionado
src/industrialdata/ingest.py        Lectura y llamadas a tus funciones
src/industrialdata/analyze.py       IntegraciÃ³n temporal y llamadas a tus reglas
src/industrialdata/run.py           OrquestaciÃ³n y publicaciÃ³n proporcionadas
dashboard/app.py                    Panel proporcionado
tests/                             Casos pÃºblicos; aÃ±ade tus propios casos
scripts/                           Herramientas de mediciÃ³n proporcionadas
notebooks/                         Cuaderno guiado de evidencias
docs/                              Enunciado, guÃ­a y evidencias
```

Si cambia una dependencia, reconstruye con `docker compose build pipeline` y recrea el panel. Si el generador avisa de datos diferentes, utiliza un nuevo `DATA_ROOT` para el experimento; no borres originales para ocultar el problema.

## Estado de esta copia (alumno)

- Repositorio trabajado localmente en: C:\Users\moure\industrialdata-ut1-guiado.
- Implementado: src/industrialdata/alumno.py (A1-A6), src/industrialdata/experimentos.py (A7).
- Pruebas aÃ±adidas: 	ests/test_alumno_extra.py (A1/A2/A5).
- VerificaciÃ³n realizada: pytest -q -> 36 passed; pipeline Docker ejecutado con Ã©xito; repeticiÃ³n/llegada tardÃ­a/persistencia comprobadas.
- Pendiente de personalizar por el alumno: URL de su repositorio propio (template), nombre/fecha en informe, capturas finales, ejecuciÃ³n/interpretaciÃ³n completa de experimentos y vÃ­deo.


