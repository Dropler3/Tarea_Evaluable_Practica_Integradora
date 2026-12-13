"""TU TRABAJO. Los contratos completos y ejemplos están en docs/GUIA.md.
No importes soluciones externas ni leas escenarios_esperados.json desde el detector.
Las funciones deben trabajar con los argumentos recibidos, sin valores fijos de la demo.
"""
import math
from .common import timestamp, iso


def normalizar(row, sensor, catalog):
    """A1. Devuelve una COPIA validada y con fechas UTC, o lanza ValueError.
    Comprueba máquina/variable/unidad contra sensor; fechas con zona; ventana
    inclusiva del catálogo; valor numérico finito (no bool), rango FÍSICO y rejilla.
    Una superación del rango operativo se conserva. No modifiques row.
    """
    out = dict(row)

    if out.get('machine_id') != sensor['machine_id']:
        raise ValueError('invalid_machine_id')
    if out.get('variable') != sensor['variable']:
        raise ValueError('invalid_variable')
    if out.get('unit') != sensor['unit']:
        raise ValueError('invalid_unit')

    ts = timestamp(out['timestamp_utc'])
    ing = timestamp(out['ingested_at_utc'])
    start = timestamp(catalog['start'])
    end = timestamp(catalog['end'])

    if ts < start or ts > end:
        raise ValueError('outside_window')

    value = out.get('value')
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError('numeric_value_required')
    value = float(value)
    if not math.isfinite(value):
        raise ValueError('physical_range')
    if value < sensor['physical_min'] or value > sensor['physical_max']:
        raise ValueError('physical_range')

    delta = (ts - start).total_seconds()
    period = int(sensor['expected_period_s'])
    if not float(delta).is_integer() or int(delta) % period != 0:
        raise ValueError('off_grid')

    out['timestamp_utc'] = iso(ts)
    out['ingested_at_utc'] = iso(ing)
    if isinstance(row.get('value'), int) and not isinstance(row.get('value'), bool):
        out['value'] = int(value) if value.is_integer() else value
    else:
        out['value'] = value
    return out


def clasificar(row, previous, event_collision=False):
    """A2. Devuelve 'new' o 'duplicate'; conflicto -> ValueError.
    event_collision -> event_id_collision. Si previous existe, comparar
    machine_id, variable, unit y value; diferencia -> conflicting_value.
    Mismo contenido de negocio = duplicado aunque cambien event_id o recepción.
    """
    if event_collision:
        raise ValueError('event_id_collision')
    if previous is None:
        return 'new'
    for key in ('machine_id', 'variable', 'unit', 'value'):
        if row.get(key) != previous.get(key):
            raise ValueError('conflicting_value')
    return 'duplicate'


def superaciones(values, limit):
    """A3. Lista de bool: valor estrictamente mayor que limit.
    La agrupación temporal, 5/3 muestras y corte de huecos ya están proporcionados.
    """
    return [value > limit for value in values]


def estados(known_zero, values, planned, idle_kw):
    """A4. Dict con listas bool: idle_consumption, planned_stop, unplanned_stop.
    known_zero implica producción conocida y cero unidades (correctas+rechazadas).
    Consumo improductivo: cero producción y potencia > umbral.
    Parada: cero producción y potencia <= umbral; dividir según planned.
    No afirmar parada/consumo improductivo cuando producción es desconocida.
    """
    n = len(values)
    idle_consumption = [False] * n
    planned_stop = [False] * n
    unplanned_stop = [False] * n
    for i in range(n):
        if not known_zero[i]:
            continue
        if values[i] > idle_kw:
            idle_consumption[i] = True
        elif planned[i]:
            planned_stop[i] = True
        else:
            unplanned_stop[i] = True
    return {
        'idle_consumption': idle_consumption,
        'planned_stop': planned_stop,
        'unplanned_stop': unplanned_stop,
    }


def energia(times, values, start, end, cadence=60):
    """A5. Devuelve (kWh, segundos cubiertos) para [start,end).
    Fechas ordenadas con zona. Retención del valor izquierdo entre muestras.
    Solo huecos positivos <= 1.5*cadence; recortar al periodo; no extrapolar.
    """
    if len(times) < 2 or len(values) < 2:
        return (0, 0)
    pairs = sorted(zip(times, values), key=lambda item: item[0])
    max_gap = 1.5 * cadence
    total_seconds = 0.0
    total_kwh = 0.0
    for (t0, v0), (t1, _v1) in zip(pairs, pairs[1:]):
        gap = (t1 - t0).total_seconds()
        if gap <= 0 or gap > max_gap:
            continue
        seg_start = t0 if t0 >= start else start
        seg_end = t1 if t1 <= end else end
        overlap = (seg_end - seg_start).total_seconds()
        if overlap <= 0:
            continue
        total_seconds += overlap
        total_kwh += float(v0) * overlap / 3600.0
    if total_seconds.is_integer():
        total_seconds = int(total_seconds)
    return (total_kwh, total_seconds)


def intensidad(kwh, units_ok, energy_coverage, production_coverage, crossing):
    """A6. kWh/pieza correcta o None si no es evaluable.
    Requiere cobertura energética >= .95, producción >= .999999,
    ausencia de intervalos cruzados y units_ok > 0. No inventar ceros.
    """
    if crossing:
        return None
    if energy_coverage < 0.95 or production_coverage < 0.999999:
        return None
    if units_ok <= 0:
        return None
    return kwh / units_ok
