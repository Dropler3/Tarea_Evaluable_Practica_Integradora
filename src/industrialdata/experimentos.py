"""A7: completar la misma agregación en ambos motores. Leer docs/EXPERIMENTOS.md."""
import pandas as pd


def pandas_agregar(df):
    """Solo power; agrupar por machine_id y hora UTC.
    Devolver DataFrame: machine_id, hour (YYYY-MM-DD HH:00:00), mean_power, n.
    n cuenta observaciones. Ordenar machine_id/hour y reiniciar índice.
    """
    d = df[df['variable'] == 'power'].copy()
    ts = pd.to_datetime(d['timestamp_utc'], utc=True)
    d['hour'] = ts.dt.floor('h').dt.strftime('%Y-%m-%d %H:%M:%S')
    out = (
        d.groupby(['machine_id', 'hour'], as_index=False)
        .agg(mean_power=('value', 'mean'), n=('value', 'size'))
        .sort_values(['machine_id', 'hour'])
        .reset_index(drop=True)
    )
    return out[['machine_id', 'hour', 'mean_power', 'n']]


def spark_agregar(df):
    """Mismo contrato que pandas_agregar. Recibe Spark DataFrame, devuelve pandas.
    Usar operaciones Spark antes de recoger la agregación con toPandas().
    """
    from pyspark.sql import functions as F
    from pyspark.sql.types import StringType

    d = df.filter(F.col('variable') == 'power')
    if isinstance(d.schema['timestamp_utc'].dataType, StringType):
        ts = F.to_timestamp(F.col('timestamp_utc'))
    else:
        ts = F.col('timestamp_utc').cast('timestamp')

    out = (
        d.withColumn('ts', ts)
        .withColumn('hour', F.date_format(F.date_trunc('hour', F.col('ts')), 'yyyy-MM-dd HH:mm:ss'))
        .groupBy('machine_id', 'hour')
        .agg(F.avg('value').alias('mean_power'), F.count('value').alias('n'))
        .orderBy('machine_id', 'hour')
    )
    result = out.toPandas()
    result['n'] = result['n'].astype('int64')
    return result[['machine_id', 'hour', 'mean_power', 'n']].reset_index(drop=True)
