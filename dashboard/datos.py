"""
Capa de lectura del dashboard de DengueWatch NEA.

Toda la app obtiene los datos SOLO a través de las funciones de este archivo.
Así, para pasar de los archivos de prueba a la base de datos, se cambia una
variable del .env y no hay que tocar ningún gráfico.

Fuentes posibles (variable DASHBOARD_FUENTE del .env):
    - "parquet"  (por defecto): lee las tablas de data/silver/ del repo.
    - "postgres": lee las vistas del modelo analítico en PostgreSQL.

Contrato de columnas: sin importar la fuente, cada función devuelve SIEMPRE
las mismas columnas (ver COLUMNAS_*). Si la base las llama distinto, se
renombran acá, en un solo lugar.
"""

import json
import os
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv

# Raíz del repo (este archivo está en <repo>/dashboard/datos.py)
RAIZ = Path(__file__).resolve().parents[1]
CARPETA_SILVER = RAIZ / "data" / "silver"

# Carga el .env de la raíz del repo, si existe (en Docker las variables ya vienen del entorno)
load_dotenv(RAIZ / ".env")

FUENTE = os.getenv("DASHBOARD_FUENTE", "parquet").lower()

# Provincias que analiza el proyecto, con su código INDEC
CODIGO_PROVINCIA = {"Chaco": 22, "Corrientes": 18}
PROVINCIAS_NEA = list(CODIGO_PROVINCIA)

# --- Contrato de columnas -------------------------------------------------------
# Una fila por provincia y semana epidemiológica: casos + clima + río + El Niño
COLUMNAS_NEA_SEMANAL = [
    "provincia", "anio_epi", "se", "semana_inicio", "temporada",
    "casos",
    "temp_media", "temp_max", "temp_min", "lluvia_mm", "dias_lluvia", "humedad",
    "rio_altura_media", "rio_altura_max", "dias_sobre_alerta",
    "nino34_anom", "oni", "fase_enso",
]

# Totales de los Boletines Epidemiológicos Nacionales (temporadas sin datos semanales)
COLUMNAS_BEN_TEMPORADAS = [
    "temporada", "fuente", "hasta_se", "jurisdiccion",
    "total_notificados", "sospechosos_en_estudio", "descartados",
    "conf_sav_lab", "prob_sav", "conf_cav_lab", "prob_cav", "total_confirmados",
]

# Una fila por departamento y semana epidemiológica (solo casos)
COLUMNAS_CASOS_DEPARTAMENTO = [
    "provincia", "departamento", "id_depto_indec",
    "anio_epi", "se", "semana_inicio", "temporada", "casos",
]


def _motor_postgres():
    """
    Crea la conexión a PostgreSQL con los datos del .env (solo en modo 'postgres').

    Si existen DASHBOARD_DB_USUARIO / DASHBOARD_DB_PASSWORD usa ese usuario de solo
    lectura (lo crea scripts/cargar_base.py); si no, el usuario administrador.
    URL.create escapa la contraseña, así funcionan claves con @, : o /.
    """
    from sqlalchemy import create_engine  # se importa acá para no exigirlo en modo parquet
    from sqlalchemy.engine import URL

    usuario = os.getenv("DASHBOARD_DB_USUARIO")
    clave = os.getenv("DASHBOARD_DB_PASSWORD")
    if not (usuario and clave):
        usuario, clave = os.environ["POSTGRES_USER"], os.environ["POSTGRES_PASSWORD"]

    url = URL.create(
        drivername="postgresql+psycopg",
        username=usuario,
        password=clave,
        host=os.getenv("POSTGRES_HOST", "127.0.0.1"),
        port=int(os.getenv("POSTGRES_PORT", "5432")),
        database=os.environ["POSTGRES_DB"],
    )
    return create_engine(url)


def _validar_columnas(df: pd.DataFrame, columnas: list[str], nombre: str) -> pd.DataFrame:
    """Verifica que la fuente cumpla el contrato y devuelve solo esas columnas, en ese orden."""
    faltantes = set(columnas) - set(df.columns)
    if faltantes:
        raise ValueError(f"A '{nombre}' le faltan columnas: {sorted(faltantes)}")
    return df[columnas]


def cargar_nea_semanal() -> pd.DataFrame:
    """
    Tabla principal: provincia x semana con casos, clima, altura del río y El Niño.

    'casos' es NaN en las semanas sin datos de casos (antes de 2022 y después de
    la SE38/2025); se deja así a propósito para no confundir "sin dato" con "cero casos".
    """
    if FUENTE == "postgres":
        # Vista que debe crear el equipo de base de datos sobre el modelo estrella
        df = pd.read_sql("SELECT * FROM gold.vw_nea_semanal", _motor_postgres())
    else:
        df = pd.read_parquet(CARPETA_SILVER / "nea_semanal.parquet")

    df = _validar_columnas(df, COLUMNAS_NEA_SEMANAL, "nea_semanal")
    df["semana_inicio"] = pd.to_datetime(df["semana_inicio"])
    return df.sort_values(["provincia", "semana_inicio"]).reset_index(drop=True)


def cargar_casos_departamento() -> pd.DataFrame:
    """Casos por departamento y semana, solo de las provincias del proyecto (Chaco y Corrientes)."""
    if FUENTE == "postgres":
        df = pd.read_sql("SELECT * FROM gold.vw_casos_departamento", _motor_postgres())
    else:
        df = pd.read_parquet(CARPETA_SILVER / "dengue_semanal_departamento.parquet")

    df = _validar_columnas(df, COLUMNAS_CASOS_DEPARTAMENTO, "casos_departamento")
    df = df[df["provincia"].isin(PROVINCIAS_NEA)].copy()
    df["semana_inicio"] = pd.to_datetime(df["semana_inicio"])
    # El código de departamento se repite entre provincias (el 7 es Almirante Brown en Chaco y
    # Bella Vista en Corrientes): el código único es provincia * 1000 + departamento, ej. 22007.
    df["id_indec"] = df["provincia"].map(CODIGO_PROVINCIA) * 1000 + df["id_depto_indec"]
    return df.reset_index(drop=True)


def cargar_departamentos_geo() -> dict:
    """
    Contornos de los departamentos de Chaco y Corrientes como GeoJSON (FeatureCollection).

    Cada departamento trae en 'properties' su id_indec (código INDEC completo de 5 dígitos,
    provincia + departamento), que es la clave para unirlo con los casos. En modo parquet se lee el archivo que genera
    scripts/preparar_departamentos_geo.py; en modo postgres, la geometría guardada en PostGIS.
    """
    if FUENTE == "postgres":
        consulta = """
            SELECT id_indec, departamento, provincia, ST_AsGeoJSON(geom) AS geometria
            FROM gold.dim_departamento
            WHERE geom IS NOT NULL
        """
        filas = pd.read_sql(consulta, _motor_postgres())
        return {
            "type": "FeatureCollection",
            "features": [
                {
                    "type": "Feature",
                    "properties": {"id_indec": int(f.id_indec),
                                   "departamento": f.departamento, "provincia": f.provincia},
                    "geometry": json.loads(f.geometria),
                }
                for f in filas.itertuples(index=False)
            ],
        }

    archivo = CARPETA_SILVER / "departamentos_nea.geojson"
    if not archivo.exists():
        raise FileNotFoundError(
            "Falta data/silver/departamentos_nea.geojson. "
            "Generalo con: python scripts/preparar_departamentos_geo.py"
        )
    return json.loads(archivo.read_text(encoding="utf-8"))


def cargar_ben_temporadas() -> pd.DataFrame:
    """
    Totales de dengue por jurisdicción de las temporadas más recientes, tomados de los
    Boletines Epidemiológicos Nacionales (BEN), que todavía no tienen datos semanales.
    """
    if FUENTE == "postgres":
        df = pd.read_sql("SELECT * FROM gold.vw_ben_temporadas", _motor_postgres())
    else:
        df = pd.read_parquet(CARPETA_SILVER / "dengue_ben_temporadas.parquet")
    return _validar_columnas(df, COLUMNAS_BEN_TEMPORADAS, "ben_temporadas")
