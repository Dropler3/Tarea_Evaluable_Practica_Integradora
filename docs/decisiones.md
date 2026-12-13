# Registro de decisiones

Registro de decisiones técnicas relevantes para la versión guiada individual.

## D-001 · Normalización y validación en A1

- Fecha, responsables e issue: 2026-12-10, alumno, actividad A1.
- Problema y restricciones: validar filas JSON de telemetría sin modificar la fila original y sin usar valores fijos de la demo; conservar superaciones operativas válidas.
- Alternativas consideradas: (1) validar solo campos mínimos; (2) validar contrato completo (máquina/variable/unidad, fechas con zona, ventana de catálogo, rango físico, rejilla, tipo numérico).
- Decisión y motivo: se eligió la opción (2) para cumplir el contrato de `docs/GUIA.md` y evitar que datos inválidos entren en silver.
- Consecuencias y límites: se rechazan filas fuera de ventana/rejilla/rango físico; las superaciones del rango operativo se conservan porque son incidencias de negocio.
- Cómo se comprobó: `pytest tests/test_alumno.py -k A1` y prueba propia con límite físico, fecha sin zona y recepción tardía.
- Revisión y enlace a evidencia: `src/industrialdata/alumno.py`, `tests/test_alumno_extra.py`, ejecución del pipeline.

## D-002 · Duplicados y conflictos en A2

- Fecha, responsables e issue: 2026-12-10, alumno, actividad A2.
- Problema y restricciones: decidir qué hacer ante reenvíos y valores contradictorios para la misma clave de negocio.
- Alternativas consideradas: (1) sobrescribir con el último valor; (2) conservar la primera observación aceptada y marcar duplicados/conflictos.
- Decisión y motivo: se eligió (2). Un duplicado exacto no aporta información nueva; un conflicto sí y debe quedar registrado como error (`conflicting_value`).
- Consecuencias y límites: la política es determinista y auditable; no resuelve automáticamente conflictos de fuente.
- Cómo se comprobó: pruebas públicas de A2 y prueba propia de duplicado con distinto `event_id`/recepción.
- Revisión y enlace a evidencia: `reports/rejects.csv`, resultado del pipeline (1 duplicado, 5 rechazados en el lote inicial).

## D-003 · Energía y evaluabilidad de KPI

- Fecha, responsables e issue: 2026-12-10, alumno, actividades A5-A6.
- Problema y restricciones: estimar energía sin extrapolar y evitar indicadores engañosos.
- Alternativas consideradas: (1) usar último valor conocido hasta el final del periodo; (2) integrar solo segmentos reales con huecos válidos y recorte al intervalo.
- Decisión y motivo: se eligió (2). En A6 se devuelve `None` cuando falta cobertura, hay cruce de intervalo o no hay denominador válido.
- Consecuencias y límites: algunos periodos quedan no evaluables; se prefiere un KPI ausente antes que uno falso.
- Cómo se comprobó: pruebas públicas de A5/A6 y prueba propia de segmento que cruza límite horario.
- Revisión y enlace a evidencia: `gold/metrics.parquet`, panel local.

## D-004 · Persistencia y llegada tardía

- Fecha, responsables e issue: 2026-12-10, alumno, verificación operativa.
- Problema y restricciones: comprobar que no se pierden datos al recrear contenedores y que la llegada tardía no duplica observaciones.
- Alternativas consideradas: `down -v` (borra volumen, no válido para la prueba) vs `down` + `up` conservando volumen.
- Decisión y motivo: se usó `down`/`up` sin `-v` y el comando `scripts/persistence.py before/after`.
- Consecuencias y límites: la prueba cubre recreación de contenedores; no equivale a reinicio del motor Docker Desktop.
- Cómo se comprobó: segunda ejecución del pipeline (`accepted_new=0`) y lote tardío (`accepted_new=1`); before/after con mismas filas y tablas.
- Revisión y enlace a evidencia: salidas de comandos registradas en la entrega.

## Fuentes y ayudas

| Recurso / ayuda | URL o identificación | Uso concreto | Comprobación propia | Licencia si procede |
|---|---|---|---|---|
| Enunciado/guía del repositorio | `docs/GUIA.md`, `docs/EXPERIMENTOS.md`, README | Contratos de A1-A7 y comandos de ejecución | Ejecución de pruebas y pipeline | Material docente |
| Código proporcionado del repositorio | `src/industrialdata/ingest.py`, `analyze.py`, `run.py` | Entender cómo se llaman las funciones del alumno | Lectura de código y ejecución completa | Material docente |
| Asistencia IA (OpenCode) | sesión local de agente | Ayuda para implementar A1-A7, pruebas extra y documentación | Se ejecutaron `pytest` (36 passed) y pipeline Docker con resultado success | N/A |

Incluye aquí cualquier otra ayuda usada (compañeros, foros, documentación externa) y su verificación.
