# Informe técnico de IndustrialData

Alumno, fecha, URL del repositorio personal y commit o etiqueta: **[COMPLETAR ALUMNO]**, 2026-12-10, https://github.com/Dropler3/Tarea_Evaluable_Practica_Integradora, **0785239**.

Extensión final objetivo: 6–10 páginas sin anexos. Este documento resume el trabajo realizado sobre la plantilla guiada.

## 1. Problema y alcance

**Contexto (ficticio):** planta industrial con 6 máquinas y 4 fuentes de datos (telemetría JSONL, producción CSV, mantenimiento CSV y catálogo SQL). El responsable de planta necesita detectar incidencias, consumo improductivo y calcular indicadores de energía con trazabilidad.

**Preguntas:**
- ¿Qué máquinas presentan episodios de temperatura/vibración alta, datos ausentes o paradas/consumo improductivo?
- ¿Cuánta energía (kWh) consume cada máquina por hora y cuándo es evaluable el KPI kWh/pieza correcta?
- ¿Qué datos se rechazan y por qué? ¿La llegada tardía o la repetición rompen el resultado?

**Alcance:** se completaron A1–A7, se ejecutó el pipeline en Docker, se verificó repetición/llegada tardía y persistencia. Los datos son sintéticos generados por el simulador proporcionado.

## 2. Arquitectura y modelo

**Fuentes y claves:**
- Telemetría (`raw/telemetry_*.jsonl`): observaciones por `event_id` y clave de negocio `(sensor_id, timestamp_utc)`. Incluye `machine_id`, `variable`, `value`, `unit`, tiempos de evento e ingesta.
- Producción (`raw/production.csv`): intervalos `[start_utc, end_utc)` por `production_id`/máquina con `units_ok` y `units_rejected`.
- Mantenimiento (`raw/maintenance.csv`): intervalos por `maintenance_id`/máquina con `planned`.
- Catálogo SQL (PostgreSQL): máquinas y sensores (periodo, unidad, rangos físico/operativo, ventana de validez).

**Relaciones:** un sensor pertenece a una máquina; la producción y mantenimiento se integran por máquina e intervalo temporal.

**Contrato temporal:** timestamps normalizados a UTC. La energía se integra por segmentos consecutivos con retención izquierda, huecos máximos de `1.5*cadencia` y recorte a `[start,end)`. No se extrapola el último valor.

## 3. Proceso y decisiones de calidad

**Ingesta (A1/A2):** `normalizar` valida contrato y física del dato; `clasificar` aplica política "primera observación aceptada prevalece". Duplicados exactos se contabilizan; conflictos de contenido generan rechazo.

**Trazabilidad:** el pipeline conserva `source_file`, `source_line`, `source_sha256`, `first_run_id`; los rechazos se guardan con motivo en `reports/rejects.csv`.

**Datos tardíos/repetición:** la segunda ejecución no añadió observaciones (`accepted_new=0`); al incorporar `telemetry_002.jsonl` se aceptó 1 nueva observación. La clave de idempotencia evita duplicados.

**Estados desconocidos:** A4 no marca parada/consumo improductivo si la producción no cubre completamente la muestra (`known_zero` falso). A6 devuelve `None` cuando el KPI no es evaluable.

**Publicación:** el código proporcionado publica de forma atómica (`current.json` -> snapshot) y conserva el último resultado válido.

## 4. Hallazgos

> Nota: completar con capturas/tablas del panel o de `gold/*.parquet` tras revisar los resultados. Los valores concretos dependen del snapshot generado.

### Hallazgo 1 — Rechazos de calidad detectados
- Pregunta: ¿Hay datos inválidos en la ingesta?
- Evidencia: ejecución del pipeline: `input=31697`, `accepted_new=31691`, `duplicates=1`, `rejected=5`.
- Interpretación: existen filas que no cumplen contrato/reglas (ver `reports/rejects.csv`).
- Limitación: los conteos dependen del lote generado por el simulador en esta ejecución.

### Hallazgo 2 — Episodios operativos
- Pregunta: ¿Se detectan incidencias?
- Evidencia: pipeline reporta `episodes=6` (tipos definidos por reglas A3/A4 y agrupador proporcionado).
- Interpretación: hay patrones anómalos/operativos detectables con reglas deterministas.
- Limitación: el detector usa reglas fijas (umbrales/cadencias); no prueba causalidad.

### Hallazgo 3 — Efecto de llegada tardía
- Pregunta: ¿Cambian los resultados al llegar un lote tarde?
- Evidencia: antes del lote tardío `accepted_new=0`; tras copiar `data/late/telemetry_002.jsonl` a raw, `accepted_new=1`.
- Interpretación: el sistema incorpora datos tardíos sin duplicar históricos.
- Limitación: se probó un lote tardío pequeño; falta evaluar volúmenes mayores.

### Hallazgo 4 — KPI evaluable/no evaluable
- Pregunta: ¿Puede calcularse siempre kWh/pieza?
- Evidencia: A6 devuelve `None` cuando falta cobertura energética (<0.95), producción incompleta, intervalos cruzados o unidades válidas <= 0.
- Interpretación: la ausencia de KPI evita conclusiones falsas en periodos incompletos.
- Limitación: el umbral de evaluabilidad es una regla didáctica y debe justificarse en un contexto real.

## 5. Verificación, rendimiento y coste

**Pruebas:** 36 pruebas pasan (`pytest -q`), incluyendo 3 pruebas propias (`tests/test_alumno_extra.py`) para A1/A2/A5.

**Rendimiento/formatos (medición real, 3 repeticiones, `scripts/benchmark.py`, 31.692 filas):**
- CSV: mediana 0.749 s, tamaño 7.24 MB, RSS pico ~131.7 MB.
- Parquet: mediana 0.653 s, tamaño 1.21 MB, RSS pico ~163.3 MB.
- Método (script): subproceso nuevo por repetición; RSS muestreada cada 20 ms; caché de sistema no vaciada; tiempo lectura+agregación excluye importaciones.
- Interpretación: en este volumen Parquet ocupó mucho menos y fue algo más rápido en mediana, pero con RSS pico mayor en esta medición; no generalizar sin más tamaños/repeticiones.

**Spark (medición real, `scripts/compare_spark.py`, Spark local[2], 31.692 filas, 150 grupos):**
- Equivalencia: `equivalent=true` (misma salida pandas/Spark, tolerancia `1e-9`).
- Repeticiones (pandas_s / spark_s): 1) 1.942 / 13.737, 2) 0.487 / 3.141, 3) 0.476 / 2.597.
- Arranque Spark: ~20.77 s.
- Interpretación: en este volumen pequeño y proceso único, Spark tiene sobrecoste de arranque/ejecución; no inferir ventaja distribuida (tal como indica el propio script).

**Coste:** no se usan servicios cloud de pago; ejecución local con Docker Desktop.

## 6. Limitaciones y siguiente iteración

- El simulador genera datos sintéticos; no representa toda la variabilidad de planta real.
- Las reglas son deterministas y didácticas (umbrales fijos, ventanas de operación planificada simplificadas).
- Falta completar mediciones comparativas detalladas y análisis de formatos/tamaños con evidencias propias.
- Antes de planta real: validar contratos con OT/IT, gestión de zonas horarias, tolerancia a retrasos, monitoreo de calidad y versionado de esquemas.

## 7. Fuentes, ayudas y aportaciones

- Repositorio plantilla: `iesataulfoargentasor/industrialdata-ut1-guiado`.
- Código modificado por el alumno: `src/industrialdata/alumno.py`, `src/industrialdata/experimentos.py`, `tests/test_alumno_extra.py`, `docs/decisiones.md`, `docs/informe_plantilla.md`.
- Ayudas: ver tabla en `docs/decisiones.md` (incluye asistencia IA verificada con pruebas/pipeline).

## Anexos

Comandos principales:

```powershell
Copy-Item .env.example .env
docker compose build pipeline
docker compose up -d --wait db dashboard
docker compose run --rm simulator
docker compose run --rm pipeline
docker compose run --rm pipeline python -m pytest -q
docker compose run --rm pipeline python scripts/persistence.py before
docker compose down
docker compose up -d --wait db dashboard
docker compose run --rm pipeline python scripts/persistence.py after
```

Evidencias observadas:
- Pipeline inicial: `input=31697, accepted_new=31691, duplicates=1, rejected=5, episodes=6, status=success`.
- Repetición: `accepted_new=0`.
- Llegada tardía: `accepted_new=1`.
- Persistencia before/after: `canonical_rows=31692`, mismos conteos de tablas.

Vídeo (3–5 min): **[PENDIENTE]**.
