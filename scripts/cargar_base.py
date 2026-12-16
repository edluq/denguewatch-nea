"""
DengueWatch NEA
Carga de la base de datos: silver (transaccional) -> gold (modelo estrella).

Pasos:
  1. Crea las tablas de la base transaccional (migración 002).
  2. Lee los archivos limpios de data/silver/ (parquet + GeoJSON), los normaliza
     y los inserta en el schema silver.
  3. Arma el modelo estrella y las vistas del dashboard (migración 003).
  4. Crea (o actualiza) un usuario de solo lectura para el dashboard.
  5. Verifica los totales contra los archivos de origen.

Uso, con la base levantada (docker compose up -d):
    python -m scripts.cargar_base

Es re-ejecutable: cada corrida borra y vuelve a crear las tablas.
"""

import json
import logging
import os
import re
import sys
from pathlib import Path
from time import perf_counter

import pandas as pd
import psycopg
from dotenv import load_dotenv
from psycopg import sql
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL, Engine


BASE_DIR = Path(__file__).resolve().parents[1]
CARPETA_SILVER = BASE_DIR / "data" / "silver"

load_dotenv(BASE_DIR / ".env")

# Solo se ejecutan estos archivos SQL (mismo criterio que scripts/seed_database.py)
SQL_FILES = {
    "transaccional": BASE_DIR / "database/migrations/002_create_transactional_model.sql",
    "estrella": BASE_DIR / "database/migrations/003_create_star_schema.sql",
}

# Período con datos de casos (dengue_casos.parquet: SE1/2022 a SE38/2025).
# Fuera de este rango "sin notificaciones" significa "sin dato", no cero casos.
COBERTURA_CASOS = ("Ministerio de Salud - Vigilancia de dengue", 202201, 202538)

# Grupos de edad en orden de menor a mayor (el id sale de esta posición)
ORDEN_GRUPOS = [
    "Neonato (hasta 28 días)",
    "Posneonato (29 hasta 365 días)",
    "De 13 a 24 meses",
    "De 2 a 4 años",
    "De 5 a 9 años",
    "De 10 a 14 años",
    "De 15 a 19 años",
    "De 20 a 24 años",
    "De 25 a 34 años",
    "De 35 a 44 años",
    "De 45 a 65 años",
    "Mayores de 65 años",
    "Sin Especificar",
]

# Provincias del clima y el río (vienen con nombre, sin código INDEC)
CODIGO_PROVINCIA = {"Chaco": 22, "Corrientes": 18}

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
logger = logging.getLogger(__name__)


# =============================================
# Conexión
# =============================================

def crear_motor() -> Engine:
    """Motor SQLAlchemy con el usuario administrador del .env (URL.create escapa la contraseña)."""
    faltantes = [v for v in ("POSTGRES_DB", "POSTGRES_USER", "POSTGRES_PASSWORD") if not os.getenv(v)]
    if faltantes:
        raise RuntimeError("Faltan variables de entorno: " + ", ".join(faltantes))

    url = URL.create(
        drivername="postgresql+psycopg",
        username=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
        host=os.getenv("POSTGRES_HOST", "127.0.0.1"),
        port=int(os.getenv("POSTGRES_PORT", "5433")),
        database=os.environ["POSTGRES_DB"],
    )
    return create_engine(url)


def ejecutar_sql(motor: Engine, clave: str) -> None:
    """
    Ejecuta uno de los archivos SQL aprobados.

    El archivo maneja su propia transacción (BEGIN/COMMIT), por eso se corre en
    autocommit: si algo falla, Postgres deshace todo el archivo.
    """
    archivo = SQL_FILES[clave].resolve()
    if not archivo.is_file() or archivo.stat().st_size == 0:
        raise FileNotFoundError(f"Archivo SQL inexistente o vacío: {archivo}")

    contenido = archivo.read_text(encoding="utf-8")
    with motor.connect() as conexion:
        conexion = conexion.execution_options(isolation_level="AUTOCOMMIT")
        conexion.exec_driver_sql(contenido)
    logger.info("Ejecutado %s", archivo.relative_to(BASE_DIR))


# =============================================
# Transformación: data/silver -> tablas normalizadas
# =============================================

def leer(nombre: str) -> pd.DataFrame:
    """Lee un parquet de data/silver/ con un mensaje claro si falta."""
    archivo = CARPETA_SILVER / f"{nombre}.parquet"
    if not archivo.exists():
        raise FileNotFoundError(f"Falta {archivo.relative_to(BASE_DIR)} (ver README, sección datos)")
    return pd.read_parquet(archivo)


def temporada_de(anio: int, se: int) -> str:
    """La temporada de dengue va de la SE31 de un año a la SE30 del siguiente."""
    inicio = anio if se >= 31 else anio - 1
    return f"{inicio}/{inicio + 1}"


def armar_semanas(fuentes: list[pd.DataFrame]) -> pd.DataFrame:
    """Calendario único de semanas epidemiológicas a partir de todas las fuentes."""
    semanas = (
        pd.concat([f[["anio_epi", "se", "semana_inicio"]] for f in fuentes])
        .drop_duplicates()
        .astype({"anio_epi": int, "se": int})
    )
    if semanas.duplicated(["anio_epi", "se"]).any():
        raise ValueError("Una misma semana epidemiológica tiene dos fechas de inicio distintas")

    semanas["id_semana"] = semanas["anio_epi"] * 100 + semanas["se"]
    semanas["temporada"] = [temporada_de(a, s) for a, s in zip(semanas["anio_epi"], semanas["se"])]
    semanas["fecha_inicio"] = pd.to_datetime(semanas["semana_inicio"]).dt.date
    return semanas[["id_semana", "anio_epi", "se", "fecha_inicio", "temporada"]].sort_values("id_semana")


def normalizar_grupo(texto: str) -> str:
    """Unifica variantes del mismo grupo ('365 dias' / '365 días')."""
    return re.sub(r"\bdias\b", "días", texto.strip())


def armar_departamentos(casos: pd.DataFrame, geo: dict) -> pd.DataFrame:
    """
    Un registro por departamento, con clave INDEC completa y contorno (si es del NEA).

    Algunos departamentos aparecen con dos nombres (ej. '1a de Mayo' y '1º de Mayo'):
    se usa el nombre del mapa del IGN cuando existe, si no el más frecuente.
    """
    frecuencia = (
        casos.groupby(["id_prov_indec", "id_depto_indec", "departamento"]).size()
        .rename("n").reset_index()
        .sort_values("n", ascending=False)
        .drop_duplicates(["id_prov_indec", "id_depto_indec"])
    )
    deptos = pd.DataFrame({
        "id_departamento": frecuencia["id_prov_indec"] * 1000 + frecuencia["id_depto_indec"],
        "id_provincia": frecuencia["id_prov_indec"],
        "codigo_departamento": frecuencia["id_depto_indec"],
        "nombre": frecuencia["departamento"],
    })

    contornos = {
        f["properties"]["id_indec"]: (f["properties"]["departamento"], json.dumps(f["geometry"]))
        for f in geo["features"]
    }
    sin_casos = set(contornos) - set(deptos["id_departamento"])
    if sin_casos:
        raise ValueError(f"Departamentos del mapa sin datos de casos: {sorted(sin_casos)}")

    deptos["nombre"] = [contornos.get(i, (n, None))[0] for i, n in zip(deptos["id_departamento"], deptos["nombre"])]
    deptos["geom"] = [contornos.get(i, (None, None))[1] for i in deptos["id_departamento"]]
    return deptos.sort_values("id_departamento")


def armar_notificaciones(casos: pd.DataFrame, grupos: pd.DataFrame) -> pd.DataFrame:
    """Casos por departamento, semana y grupo de edad (suma las filas repetidas del origen)."""
    df = casos.assign(
        id_departamento=casos["id_prov_indec"] * 1000 + casos["id_depto_indec"],
        id_semana=casos["anio_epi"] * 100 + casos["se"],
        descripcion=casos["grupo_etario"].map(normalizar_grupo),
    ).merge(grupos, on="descripcion", how="left", validate="many_to_one")

    if df["id_grupo"].isna().any():
        raise ValueError(f"Grupos de edad desconocidos: {df.loc[df['id_grupo'].isna(), 'descripcion'].unique()}")

    return (
        df.groupby(["id_departamento", "id_semana", "id_grupo"], as_index=False)["casos"].sum()
        .query("casos > 0")
    )


def con_claves_provincia_semana(df: pd.DataFrame) -> pd.DataFrame:
    """Reemplaza provincia/año/semana por las claves id_provincia e id_semana."""
    return df.assign(
        id_provincia=df["provincia"].map(CODIGO_PROVINCIA),
        id_semana=df["anio_epi"].astype(int) * 100 + df["se"].astype(int),
    ).drop(columns=["provincia", "anio_epi", "se", "semana_inicio"])


# =============================================
# Carga
# =============================================

def insertar(conexion, tabla: str, df: pd.DataFrame) -> None:
    """Inserta un DataFrame en silver.<tabla> con consultas parametrizadas (to_sql)."""
    df = df.astype(object).where(df.notna(), None)  # NaN -> NULL
    df.to_sql(tabla, conexion, schema="silver", if_exists="append", index=False,
              method="multi", chunksize=2000)
    logger.info("silver.%-25s %8d filas", tabla, len(df))


def cargar_silver(motor: Engine) -> None:
    """Lee data/silver/, arma las tablas normalizadas y las inserta en una sola transacción."""
    casos = leer("dengue_casos")
    clima, rio, enso = leer("clima_semanal"), leer("rio_semanal"), leer("enso_semanal")
    ben = leer("dengue_ben_temporadas")
    geo = json.loads((CARPETA_SILVER / "departamentos_nea.geojson").read_text(encoding="utf-8"))

    provincias = (casos[["id_prov_indec", "provincia"]].drop_duplicates()
                  .rename(columns={"id_prov_indec": "id_provincia", "provincia": "nombre"}))
    semanas = armar_semanas([casos, clima, rio, enso])
    grupos = pd.DataFrame({"id_grupo": range(1, len(ORDEN_GRUPOS) + 1), "descripcion": ORDEN_GRUPOS})
    departamentos = armar_departamentos(casos, geo)
    notificaciones = armar_notificaciones(casos, grupos)
    cobertura = pd.DataFrame([COBERTURA_CASOS], columns=["fuente", "desde_semana", "hasta_semana"])

    enso_tabla = enso.assign(
        id_semana=enso["anio_epi"].astype(int) * 100 + enso["se"].astype(int),
        fase_enso=enso["fase_enso"].astype(object),  # categórica -> texto (NaN queda NULL)
    )[["id_semana", "nino34_anom", "oni", "fase_enso"]]

    with motor.begin() as conexion:   # todo o nada
        insertar(conexion, "provincias", provincias)
        insertar(conexion, "semanas_epidemiologicas", semanas)
        insertar(conexion, "grupos_etarios", grupos)

        # Departamentos: la geometría se convierte en PostGIS, por eso va con SQL propio.
        # ST_MakeValid corrige los contornos que se auto-intersecan al redondear coordenadas
        # y ST_CollectionExtract(..., 3) se queda solo con los polígonos.
        filas = departamentos.astype(object).where(departamentos.notna(), None).to_dict("records")
        conexion.execute(text("""
            INSERT INTO silver.departamentos (id_departamento, id_provincia, codigo_departamento, nombre, geom)
            VALUES (:id_departamento, :id_provincia, :codigo_departamento, :nombre,
                    ST_Multi(ST_CollectionExtract(ST_MakeValid(
                        ST_SetSRID(ST_GeomFromGeoJSON(:geom), 4326)), 3)))
        """), filas)
        logger.info("silver.%-25s %8d filas", "departamentos", len(filas))

        insertar(conexion, "notificaciones_dengue", notificaciones)
        insertar(conexion, "cobertura_casos", cobertura)
        insertar(conexion, "clima_semanal", con_claves_provincia_semana(clima))
        insertar(conexion, "rio_semanal", con_claves_provincia_semana(rio))
        insertar(conexion, "enso_semanal", enso_tabla)
        insertar(conexion, "boletines_temporada", ben)


# =============================================
# Usuario de solo lectura para el dashboard
# =============================================

def crear_usuario_lectura() -> None:
    """
    Crea o actualiza el usuario del dashboard, que solo puede leer el schema gold.

    Usa DASHBOARD_DB_USUARIO / DASHBOARD_DB_PASSWORD del .env. Si no están, se saltea
    (el dashboard puede seguir usando el usuario administrador en desarrollo).
    """
    usuario, clave = os.getenv("DASHBOARD_DB_USUARIO"), os.getenv("DASHBOARD_DB_PASSWORD")
    if not usuario or not clave:
        logger.warning("Sin DASHBOARD_DB_USUARIO/DASHBOARD_DB_PASSWORD: no se crea el usuario de lectura")
        return
    if not re.fullmatch(r"[a-z_][a-z0-9_]{0,62}", usuario):
        raise ValueError("DASHBOARD_DB_USUARIO: solo minúsculas, números y guion bajo")

    rol = sql.Identifier(usuario)
    base = sql.Identifier(os.environ["POSTGRES_DB"])
    with psycopg.connect(
        dbname=os.environ["POSTGRES_DB"], user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"], host=os.getenv("POSTGRES_HOST", "127.0.0.1"),
        port=int(os.getenv("POSTGRES_PORT", "5433")), autocommit=True,
    ) as conexion:
        existe = conexion.execute("SELECT 1 FROM pg_roles WHERE rolname = %s", (usuario,)).fetchone()
        accion = "ALTER" if existe else "CREATE"
        # Identifier y Literal escapan nombre y contraseña: no hay SQL armado con texto suelto
        conexion.execute(sql.SQL(accion + " ROLE {} LOGIN PASSWORD {}").format(rol, sql.Literal(clave)))
        for orden in (
            "GRANT CONNECT ON DATABASE {base} TO {rol}",
            "GRANT USAGE ON SCHEMA gold TO {rol}",
            "GRANT SELECT ON ALL TABLES IN SCHEMA gold TO {rol}",
            "ALTER DEFAULT PRIVILEGES IN SCHEMA gold GRANT SELECT ON TABLES TO {rol}",
        ):
            conexion.execute(sql.SQL(orden).format(base=base, rol=rol))
    logger.info("Usuario de solo lectura '%s' listo (SELECT sobre gold)", usuario)


# =============================================
# Verificación
# =============================================

def verificar(motor: Engine) -> None:
    """Compara los totales de la base con los archivos de origen; corta si no coinciden."""
    esperado_nea = leer("nea_semanal")
    esperado_casos = esperado_nea.groupby("provincia")["casos"].sum().astype(int).to_dict()

    with motor.connect() as conexion:
        nea = pd.read_sql(text("SELECT * FROM gold.vw_nea_semanal"), conexion)
        geo = conexion.execute(text(
            "SELECT COUNT(*) FROM gold.dim_departamento WHERE geom IS NOT NULL AND ST_IsValid(geom)"
        )).scalar_one()
        # Los nombres de tabla son fijos (están escritos acá), no vienen de afuera
        conteos = {t: conexion.execute(text(f"SELECT COUNT(*) FROM {t}")).scalar_one()  # nosec B608
                   for t in ("silver.notificaciones_dengue", "gold.fact_casos_dengue",
                             "gold.fact_ambiente_semanal", "gold.dim_tiempo")}

    obtenido_casos = nea.groupby("provincia")["casos"].sum().astype(int).to_dict()
    errores = []
    if len(nea) != len(esperado_nea):
        errores.append(f"vw_nea_semanal tiene {len(nea)} filas, se esperaban {len(esperado_nea)}")
    if nea["casos"].isna().sum() != esperado_nea["casos"].isna().sum():
        errores.append("vw_nea_semanal no marca igual las semanas sin dato de casos")
    if obtenido_casos != esperado_casos:
        errores.append(f"casos por provincia {obtenido_casos} != {esperado_casos}")
    if geo != 50:
        errores.append(f"{geo} departamentos con geometría válida, se esperaban 50")

    for tabla, n in conteos.items():
        logger.info("%-30s %8d filas", tabla, n)
    logger.info("Casos por provincia: %s | departamentos con mapa: %d", obtenido_casos, geo)
    if errores:
        raise RuntimeError("La verificación falló: " + "; ".join(errores))
    logger.info("Verificación OK")


def main() -> int:
    inicio = perf_counter()
    try:
        motor = crear_motor()
        ejecutar_sql(motor, "transaccional")
        cargar_silver(motor)
        ejecutar_sql(motor, "estrella")
        crear_usuario_lectura()
        verificar(motor)
    except Exception:
        logger.exception("La carga falló")
        return 1
    logger.info("Carga completa en %.1f s", perf_counter() - inicio)
    return 0


if __name__ == "__main__":
    sys.exit(main())
