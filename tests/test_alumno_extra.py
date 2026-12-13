import pytest
from datetime import timedelta
from industrialdata import alumno as a
from industrialdata.common import timestamp


def sample():
    sensor = dict(machine_id='M01', variable='temperature', unit='°C',
                  expected_period_s=60, physical_min=-40, physical_max=200)
    catalog = dict(start='2026-01-01T00:00:00Z', end='2026-01-01T01:00:00Z')
    row = dict(machine_id='M01', variable='temperature', unit='°C',
               timestamp_utc='2026-01-01T00:10:00Z', ingested_at_utc='2026-01-01T00:11:00Z',
               value=25.0, event_id='evt-1', sensor_id='M01_temperature')
    return row, sensor, catalog


def test_A1_limites_fisicos_y_recepcion_tardia():
    row, s, c = sample()
    # límite físico inclusivo: se acepta
    ok = a.normalizar(row | {'value': 200}, s, c)
    assert ok['value'] == 200

    # fuera de rango físico: se rechaza
    with pytest.raises(ValueError, match='physical_range'):
        a.normalizar(row | {'value': 200.1}, s, c)

    # fecha sin zona horaria: se rechaza
    with pytest.raises(ValueError, match='timezone_required'):
        a.normalizar(row | {'timestamp_utc': '2026-01-01T00:10:00'}, s, c)

    # ingested_at_utc puede llegar tarde (fuera de ventana observada) y no debe rechazarse
    late = a.normalizar(row | {'ingested_at_utc': '2026-01-02T12:00:00Z'}, s, c)
    assert late['ingested_at_utc'] == '2026-01-02T12:00:00Z'


def test_A2_duplicado_mismo_contenido_y_conflicto():
    row, _, _ = sample()
    prev = row | {'timestamp_utc': '2026-01-01T00:10:00Z'}
    # mismo contenido de negocio, cambia event_id y recepción => duplicado
    dup = row | {'event_id': 'evt-otro', 'ingested_at_utc': '2026-01-01T03:00:00Z'}
    assert a.clasificar(dup, prev) == 'duplicate'

    # conflicto de contenido (unidad distinta) => error
    with pytest.raises(ValueError, match='conflicting_value'):
        a.clasificar(row | {'unit': 'K'}, prev)


def test_A5_segmento_cruza_limite_horario():
    # Dos muestras separadas 60s: el segmento [00:59:30, 01:00:30) cruza la hora.
    # Solo debe contarse la parte dentro de [01:00:00, 02:00:00).
    t0 = timestamp('2026-01-01T00:59:30Z')
    t1 = timestamp('2026-01-01T01:00:30Z')
    start = timestamp('2026-01-01T01:00:00Z')
    end = timestamp('2026-01-01T02:00:00Z')
    kwh, secs = a.energia([t0, t1], [6.0, 6.0], start, end, cadence=60)
    assert secs == 30
    assert kwh == pytest.approx(6.0 * 30 / 3600)
