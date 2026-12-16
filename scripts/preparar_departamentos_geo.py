"""
Prepara los contornos de los departamentos de Chaco y Corrientes para el mapa del dashboard.

Fuente: polígonos del Instituto Geográfico Nacional (SIG 250), convertidos a GeoJSON en
https://github.com/mgaitan/departamentos_argentina

Pasos:
  1. Descarga (una vez) los GeoJSON de cada provincia a data/bronze/geo/.
  2. Les agrega el código INDEC completo del departamento (id_indec = provincia * 1000 +
     departamento, ej. 22007), cruzando por nombre con los datos de casos. Se usa el código
     completo porque el de departamento solo se repite entre provincias.
  3. Redondea las coordenadas a 3 decimales (~100 m) para que el archivo pese poco.
  4. Guarda data/silver/departamentos_nea.geojson.

Uso, desde la raíz del repo y con el entorno activado:
    python scripts/preparar_departamentos_geo.py
"""

import json
import re
import unicodedata
from pathlib import Path

import pandas as pd
import requests

RAIZ = Path(__file__).resolve().parents[1]
CARPETA_BRONZE = RAIZ / "data" / "bronze" / "geo"
SALIDA = RAIZ / "data" / "silver" / "departamentos_nea.geojson"
CASOS = RAIZ / "data" / "silver" / "dengue_semanal_departamento.parquet"

URL_BASE = "https://raw.githubusercontent.com/mgaitan/departamentos_argentina/master/departamentos-{}.json"
PROVINCIAS = {"chaco": "Chaco", "corrientes": "Corrientes"}
CODIGO_PROVINCIA = {"Chaco": 22, "Corrientes": 18}

# Nombres que no coinciden entre el mapa y los datos de casos: (provincia, nombre normalizado) -> código INDEC
ALIAS = {("Chaco", "1 DE MAYO"): 126}  # en los casos figura como "1a de Mayo" y "1º de Mayo"

# Nombre a mostrar cuando los datos de casos traen más de una escritura para el mismo código
NOMBRE_CORREGIDO = {("Chaco", 126): "1° de Mayo"}

DECIMALES = 3
TIEMPO_MAXIMO_SEG = 60  # si la descarga tarda más, se corta en vez de quedar colgada


def normalizar(nombre):
    """Pasa un nombre a mayúsculas sin tildes ni símbolos, para comparar 'Itatí' con 'ITATI'."""
    texto = unicodedata.normalize("NFKD", str(nombre)).encode("ascii", "ignore").decode().upper()
    texto = re.sub(r"[^A-Z0-9 ]", "", texto)
    return re.sub(r"\s+", " ", texto).strip()


def descargar(provincia):
    """
    Descarga el GeoJSON de una provincia si todavía no está en data/bronze/geo/ y lo devuelve leído.

    Usa requests con tiempo máximo y acepta solo HTTPS (no file:// ni otros esquemas),
    como recomienda el análisis de seguridad (Bandit).
    """
    destino = CARPETA_BRONZE / f"departamentos-{provincia}.json"
    if not destino.exists():
        url = URL_BASE.format(provincia)
        if not url.startswith("https://"):
            raise ValueError(f"Solo se permiten descargas por HTTPS: {url}")
        CARPETA_BRONZE.mkdir(parents=True, exist_ok=True)
        print(f"Descargando {provincia}...")
        respuesta = requests.get(url, timeout=TIEMPO_MAXIMO_SEG)
        respuesta.raise_for_status()  # corta con error si GitHub responde 404, 500, etc.
        destino.write_bytes(respuesta.content)
    return json.loads(destino.read_text(encoding="utf-8"))


def redondear(coordenadas):
    """Redondea recursivamente las coordenadas de un polígono o multipolígono."""
    if isinstance(coordenadas[0], (int, float)):
        return [round(c, DECIMALES) for c in coordenadas]
    return [redondear(c) for c in coordenadas]


def leer_departamentos_casos():
    """
    Devuelve, a partir de los datos de casos:
      - codigos: (provincia, nombre normalizado) -> código INDEC del departamento
      - nombres: (provincia, código) -> nombre bien escrito, con tildes, para mostrar en el mapa
    """
    casos = pd.read_parquet(CASOS, columns=["provincia", "departamento", "id_depto_indec"])
    casos = casos[casos["provincia"].isin(PROVINCIAS.values())].drop_duplicates()
    codigos = {(p, normalizar(d)): int(i) for p, d, i in casos.itertuples(index=False)}
    codigos.update(ALIAS)
    nombres = {(p, int(i)): d for p, d, i in casos.itertuples(index=False)}
    nombres.update(NOMBRE_CORREGIDO)
    return codigos, nombres


def main():
    codigos, nombres = leer_departamentos_casos()
    salida = {"type": "FeatureCollection", "features": []}
    sin_codigo = []

    for archivo, provincia in PROVINCIAS.items():
        for feature in descargar(archivo)["features"]:
            nombre = feature["properties"]["departamento"]
            codigo = codigos.get((provincia, normalizar(nombre)))
            if codigo is None:
                sin_codigo.append(f"{provincia} - {nombre}")
                continue
            salida["features"].append({
                "type": "Feature",
                "properties": {
                    "id_indec": CODIGO_PROVINCIA[provincia] * 1000 + codigo,
                    "departamento": nombres[(provincia, codigo)],
                    "provincia": provincia,
                },
                "geometry": {
                    "type": feature["geometry"]["type"],
                    "coordinates": redondear(feature["geometry"]["coordinates"]),
                },
            })

    SALIDA.write_text(json.dumps(salida, ensure_ascii=False), encoding="utf-8")
    print(f"Guardado {SALIDA.relative_to(RAIZ)} con {len(salida['features'])} departamentos.")
    if sin_codigo:
        print("Sin código INDEC (agregarlos a ALIAS):", ", ".join(sin_codigo))


if __name__ == "__main__":
    main()
