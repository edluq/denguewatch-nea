"""
DengueWatch NEA — Dashboard interactivo (Streamlit + Plotly).

Ejecutar desde la raíz del repo, con el entorno virtual activado:
    streamlit run dashboard/app.py
"""

import plotly.express as px
import streamlit as st

import datos

st.set_page_config(page_title="DengueWatch NEA", page_icon="🦟", layout="wide")


@st.cache_data(ttl=3600)
def obtener_nea_semanal():
    """Lee la tabla semanal una sola vez y la guarda en caché por 1 hora (no relee en cada clic)."""
    return datos.cargar_nea_semanal()


def aplicar_filtros(df, provincias, temporadas):
    """Devuelve solo las filas de las provincias y temporadas elegidas en la barra lateral."""
    return df[df["provincia"].isin(provincias) & df["temporada"].isin(temporadas)]


# --- Datos ----------------------------------------------------------------------
nea = obtener_nea_semanal()

# Temporadas que tienen datos de casos (las otras solo tienen clima)
temporadas_con_casos = sorted(nea.loc[nea["casos"].notna(), "temporada"].unique())

# --- Barra lateral: filtros -----------------------------------------------------
st.sidebar.title("🦟 DengueWatch NEA")
st.sidebar.caption(f"Fuente de datos: **{datos.FUENTE}**")

provincias = st.sidebar.multiselect(
    "Provincia", datos.PROVINCIAS_NEA, default=datos.PROVINCIAS_NEA
)
temporadas = st.sidebar.multiselect(
    "Temporada", temporadas_con_casos, default=temporadas_con_casos,
    help="Una temporada va de la semana 31 de un año a la semana 30 del siguiente.",
)

if not provincias or not temporadas:
    st.warning("Elegí al menos una provincia y una temporada.")
    st.stop()

filtrado = aplicar_filtros(nea, provincias, temporadas)

# --- Encabezado -----------------------------------------------------------------
st.title("Dengue y ambiente en el NEA")
st.caption("Casos confirmados de dengue en Chaco y Corrientes y su relación con el clima.")

# --- KPIs -----------------------------------------------------------------------
# Casos sumando las provincias elegidas, semana por semana
casos_por_semana = filtrado.groupby("semana_inicio")["casos"].sum(min_count=1).dropna()

total_casos = int(casos_por_semana.sum())
semana_pico = casos_por_semana.idxmax()
casos_pico = int(casos_por_semana.max())

col1, col2, col3, col4 = st.columns(4)
col1.metric("Casos confirmados", f"{total_casos:,}".replace(",", "."))
col2.metric(f"Semana pico ({casos_pico:,} casos)".replace(",", "."), semana_pico.strftime("%d/%m/%Y"))
col3.metric("Temperatura media", f"{filtrado['temp_media'].mean():.1f} °C")
col4.metric("Lluvia semanal promedio", f"{filtrado['lluvia_mm'].mean():.1f} mm")

# --- Evolución de casos ---------------------------------------------------------
st.subheader("Casos por semana")
fig = px.line(
    filtrado.dropna(subset=["casos"]),
    x="semana_inicio", y="casos", color="provincia",
    labels={"semana_inicio": "Semana", "casos": "Casos confirmados", "provincia": "Provincia"},
)
fig.update_layout(hovermode="x unified", legend_title_text="")
st.plotly_chart(fig, use_container_width=True)
