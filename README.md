# IndustrialData · Práctica integradora (UT1 · SBD · RA1)

Repositorio de la práctica integradora de **Sistemas de Big Data (UT1, RA1)**.  
Base: plantilla guiada del profesor (`iesataulfoargentasor/industrialdata-ut1-guiado`).  
Repositorio personal: https://github.com/Dropler3/Tarea_Evaluable_Practica_Integradora

## 1. Objetivo

Construir una plataforma de datos industrial (caso ficticio) con 6 máquinas, 4 fuentes y escenarios S01–S08, para:

- Ingerir y validar datos de telemetría (JSONL), producción/mantenimiento (CSV) y catálogo (PostgreSQL).
- Detectar incidencias (temperatura/vibración, ausencias, paradas/consumo improductivo).
- Calcular métricas energéticas y de producción, evitando KPIs no evaluables.
- Publicar resultados en un panel (Streamlit) y verificar calidad, repetición, llegada tardía y persistencia.

## 2. Qué se ha implementado (aportación propia)

### A1–A6 (`src/industrialdata/alumno.py`)
- **A1 `normalizar`**: copia validada, normalización de fechas a UTC, validación de máquina/variable/unidad, ventana de catálogo, tipo/rango físico, rejilla temporal; no limita `ingested_at_utc`.
- **A2 `clasificar`**: política de primera observación aceptada; `new`/`duplicate`; conflicto de contenido (`conflicting_value`) y colisión de `event_id` (`event_id_collision`).
- **A3 `superaciones`**: detección estricta de umbral (`value > limit`).
- **A4 `estados`**: `idle_consumption`, `planned_stop`, `unplanned_stop` solo cuando la producción es conocida/cero (`known_zero`).
- **A5 `energia`**: integración por segmentos consecutivos (retención izquierda), hueco máximo `1.5*cadencia`, recorte a `[start,end)`, sin extrapolación.
- **A6 `intensidad`**: KPI `kWh/pieza` o `None` si no es evaluable (cobertura/producción/cruce/denominador).

### A7 (`src/industrialdata/experimentos.py`)
- **`pandas_agregar` / `spark_agregar`**: misma agregación (solo `power`, por `machine_id` y hora UTC, `mean_power`, `n`), ordenada.

### Pruebas propias
- `tests/test_alumno_extra.py`:
  - A1: límites físicos inclusivos, fecha sin zona, recepción tardía válida.
  - A2: duplicado con distinto `event_id`/recepción, conflicto por contenido.
  - A5: segmento que cruza límite horario.

### Documentación
- `docs/decisiones.md`: decisiones técnicas y registro de ayudas.
- `docs/informe_plantilla.md`: borrador técnico con evidencias de ejecución.

## 3. Componentes proporcionados por la plantilla

- Simulador y generación de datos (`generate.py`).
- Ingesta/orquestación/publicación (`ingest.py`, `analyze.py`, `run.py`).
- Dashboard (`dashboard/app.py`).
- Infraestructura Docker/SQL y scripts de verificación/benchmark.

## 4. Cómo ejecutar

Desde la carpeta del proyecto:

```powershell
Copy-Item .env.example .env
docker compose build pipeline
docker compose up -d --wait db dashboard
docker compose run --rm pipeline python scripts/check_infra.py
docker compose run --rm pipeline python -m pytest -q -m infra
docker compose run --rm simulator
docker compose run --rm pipeline
```

Panel local: http://localhost:8503

Pruebas completas:

```powershell
docker compose run --rm pipeline python -m pytest -q
```

## 5. Evidencias obtenidas

- **Pruebas:** 36 passed (`pytest -q`).
- **Pipeline (ejecución real):** `input=31697`, `accepted_new=31691`, `duplicates=1`, `rejected=5`, `episodes=6`, `status=success`.
- **Repetición:** `accepted_new=0` (idempotencia).
- **Llegada tardía:** al incorporar `telemetry_002.jsonl` -> `accepted_new=1`.
- **Persistencia (`down`/`up` sin `-v`):** before/after iguales (`canonical_rows=31692`, mismos conteos de tablas).

### Benchmark CSV vs Parquet (`scripts/benchmark.py`, 31.692 filas)
- CSV: mediana 0.749 s, 7.24 MB, RSS pico ~131.7 MB.
- Parquet: mediana 0.653 s, 1.21 MB, RSS pico ~163.3 MB.

### Comparación pandas vs Spark (`scripts/compare_spark.py`, local[2])
- `equivalent=true` (tolerancia 1e-9).
- Repeticiones (pandas/spark s): 1.942/13.737, 0.487/3.141, 0.476/2.597.
- Arranque Spark: ~20.77 s.
- Conclusión: en este volumen pequeño hay sobrecoste de Spark; no extrapolar a entornos distribuidos.

## 6. Estructura relevante

```text
src/industrialdata/alumno.py        A1-A6
src/industrialdata/experimentos.py  A7
tests/test_alumno_extra.py          Pruebas propias
docs/decisiones.md                  Decisiones
docs/informe_plantilla.md           Borrador de informe
data/reports/                       Evidencias de benchmark/persistencia
```

## 7. Autoría y ayuda

Trabajo realizado sobre la plantilla del profesor. Se usó asistencia de IA para apoyo en implementación/documentación; los resultados se verificaron con pruebas y ejecución del pipeline (ver `docs/decisiones.md`).

Pendiente de completar por el alumno para la entrega final: nombre/fecha en informe, capturas del panel, ejecución/comentario final del notebook y vídeo.