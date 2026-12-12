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

# Provincias que analiza el proyecto
PROVINCIAS_NEA = ["Chaco", "Corrientes"]

# --- Contrato de columnas -------------------------------------------------------
# Una fila por provincia y semana epidemiológica: casos + clima + río + El Niño
COLUMNAS_NEA_SEMANAL = [
    "provincia", "anio_epi", "se", "semana_inicio", "temporada",
    "casos",
    "temp_media", "temp_max", "temp_min", "lluvia_mm", "dias_lluvia", "humedad",
    "rio_altura_media", "rio_altura_max", "dias_sobre_alerta",
    "nino34_anom", "oni", "fase_enso",
]

# Una fila por departamento y semana epidemiológica (solo casos)
COLUMNAS_CASOS_DEPARTAMENTO = [
    "provincia", "departamento", "id_depto_indec",
    "anio_epi", "se", "semana_inicio", "temporada", "casos",
]


def _motor_postgres():
    """Crea la conexión a PostgreSQL con los datos del .env (solo en modo 'postgres')."""
    from sqlalchemy import create_engine  # se importa acá para no exigirlo en modo parquet

    url = (
        f"postgresql+psycopg://{os.environ['POSTGRES_USER']}:{os.environ['POSTGRES_PASSWORD']}"
        f"@{os.getenv('POSTGRES_HOST', '127.0.0.1')}:{os.getenv('POSTGRES_PORT', '5432')}"
        f"/{os.environ['POSTGRES_DB']}"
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
    return df.reset_index(drop=True)
