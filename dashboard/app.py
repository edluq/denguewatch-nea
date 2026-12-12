"""
DengueWatch NEA — Dashboard interactivo (Streamlit + Plotly).

Ejecutar desde la raíz del repo, con el entorno virtual activado:
    streamlit run dashboard/app.py
"""

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

import datos

st.set_page_config(page_title="DengueWatch NEA", page_icon="🦟", layout="wide")

# --- Identidad visual -------------------------------------------------------------
# El color codifica datos, no decora: rojo = casos de dengue, verde agua = ambiente,
# azul / gris / naranja = fases de El Niño. Los colores de la interfaz están en .streamlit/config.toml.
COLOR_TINTA = "#1E2A2B"
COLOR_GRILLA = "#DDE3E0"
COLOR_AMBIENTE = "#3E8E7E"
COLORES_PROVINCIA = {"Chaco": "#C8324B", "Corrientes": "#E8909C"}  # dos tonos del rojo de "casos"
COLOR_CASOS = COLORES_PROVINCIA["Chaco"]
COLORES_ENSO = {"La Niña": "#3E7CB1", "Neutral": "#B9C3C1", "El Niño": "#E07A2E"}
ORDEN_ENSO = ["La Niña", "Neutral", "El Niño"]

# Variables ambientales que se pueden comparar con los casos: columna -> etiqueta legible
VARIABLES_AMBIENTALES = {
    "lluvia_mm": "Lluvia semanal (mm)",
    "temp_media": "Temperatura media (°C)",
    "humedad": "Humedad relativa (%)",
    "rio_altura_media": "Altura del río Paraná (m)",
}
MAX_SEMANAS_DESFASE = 12
SEMANAS_PROMEDIO = 4  # ventana del promedio móvil: el mosquito responde al clima acumulado, no al de una semana suelta

MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio",
         "agosto", "septiembre", "octubre", "noviembre", "diciembre"]

# Estilo del titular (la frase que resume la selección); el resto lo maneja el tema de Streamlit
st.markdown(
    """
    <style>
    /* Selector específico para ganarle al estilo por defecto de los párrafos de Streamlit */
    [data-testid="stMarkdownContainer"] p.titular {
        font-family: "Bricolage Grotesque", sans-serif;
        font-size: clamp(1.6rem, 2.6vw, 2.4rem);
        font-weight: 600;
        line-height: 1.2;
        letter-spacing: -0.015em;
        max-width: 36ch;
        margin: 0 0 1.75rem 0;
    }
    [data-testid="stMarkdownContainer"] p.titulo-grafico {
        font-family: "Bricolage Grotesque", sans-serif;
        font-size: 1.15rem;
        font-weight: 600;
        margin: 1.5rem 0 0 0;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# --- Funciones auxiliares -----------------------------------------------------------
@st.cache_data(ttl=3600)
def obtener_nea_semanal():
    """Lee la tabla semanal una sola vez y la guarda en caché por 1 hora (no relee en cada clic)."""
    return datos.cargar_nea_semanal()


@st.cache_data(ttl=3600)
def obtener_casos_departamento():
    """Casos por departamento y semana, en caché por 1 hora."""
    return datos.cargar_casos_departamento()


@st.cache_data(ttl=3600)
def obtener_departamentos_geo():
    """Contornos de los departamentos (GeoJSON), en caché por 1 hora."""
    return datos.cargar_departamentos_geo()


def aplicar_filtros(df, provincias, temporadas):
    """Devuelve solo las filas de las provincias y temporadas elegidas en la barra lateral."""
    return df[df["provincia"].isin(provincias) & df["temporada"].isin(temporadas)]


def desfasar(df, columna, semanas):
    """
    Agrega la columna '<columna>_desfasada', por provincia:
      1. promedio móvil de las últimas 4 semanas (suaviza el ruido semana a semana), y
      2. corrido 'semanas' semanas hacia adelante (el clima de antes frente a los casos de hoy).

    Se calcula sobre la tabla completa (antes de filtrar) para que la primera semana
    de una temporada pueda usar el clima de las semanas previas.
    """
    df = df.sort_values(["provincia", "semana_inicio"]).copy()
    promedio = df.groupby("provincia")[columna].transform(
        lambda s: s.rolling(SEMANAS_PROMEDIO, min_periods=1).mean()
    )
    df[f"{columna}_desfasada"] = promedio.groupby(df["provincia"]).shift(semanas)
    return df


def correlacion_por_desfase(df_completo, columna, provincias, temporadas):
    """
    Correlación entre los casos y la variable ambiental para cada desfase de 0 a 12 semanas.

    Responde: ¿cuántas semanas antes de los casos pesa más esta variable?
    """
    filas = []
    for semanas in range(MAX_SEMANAS_DESFASE + 1):
        d = aplicar_filtros(desfasar(df_completo, columna, semanas), provincias, temporadas)
        d = d.dropna(subset=["casos", f"{columna}_desfasada"])
        filas.append({"semanas": semanas, "correlacion": d["casos"].corr(d[f"{columna}_desfasada"])})
    return pd.DataFrame(filas)


def numero(n):
    """Formatea un número entero con punto de miles, como se escribe en Argentina."""
    return f"{int(n):,}".replace(",", ".")


def temporada_corta(t):
    """'2023/2024' -> '2023/24'."""
    inicio, fin = t.split("/")
    return f"{inicio}/{fin[-2:]}"


def frase_resumen(casos_por_semana, provincias, temporadas):
    """Arma el titular del tablero a partir de los filtros: cuántos casos hubo y cuándo fue el peor momento."""
    ordenadas = sorted(temporadas)
    if len(ordenadas) == 1:
        periodo = f"En la temporada {temporada_corta(ordenadas[0])}"
    else:
        periodo = f"Entre {temporada_corta(ordenadas[0])} y {temporada_corta(ordenadas[-1])}"
    lugar = " y ".join(provincias)

    total = casos_por_semana.sum()
    if total == 0:
        return f"{periodo} no se registraron casos confirmados en {lugar}."

    pico = casos_por_semana.idxmax()
    return (
        f"{periodo} se confirmaron {numero(total)} casos de dengue en {lugar}. "
        f"El peor momento fue la semana del {pico.day} de {MESES[pico.month - 1]} de {pico.year}, "
        f"con {numero(casos_por_semana.max())} casos."
    )


def fechas_en_castellano(fig, fechas):
    """
    Plotly escribe los meses en inglés ("Jan 2024"). Esta función pone marcas cada 6 meses
    (enero y julio) con el texto en castellano: "ene 2024", "jul 2024".
    """
    marcas = pd.date_range(fechas.min().to_period("M").to_timestamp(), fechas.max(), freq="MS")
    marcas = [m for m in marcas if m.month in (1, 7)]
    fig.update_xaxes(tickvals=marcas, ticktext=[f"{MESES[m.month - 1][:3]} {m.year}" for m in marcas])


def mostrar(fig, titulo, alto=420):
    """
    Dibuja un gráfico de Plotly con el estilo común del tablero.

    El título va como texto de la página (misma tipografía que el resto) y no dentro
    del gráfico, así no compite con la leyenda.
    """
    st.markdown(f'<p class="titulo-grafico">{titulo}</p>', unsafe_allow_html=True)
    fig.update_layout(
        height=alto,
        font=dict(family="Instrument Sans, sans-serif", size=13, color=COLOR_TINTA),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=70, r=70, t=40, b=50),
        hoverlabel=dict(font_family="Instrument Sans, sans-serif"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, title_text=""),
    )
    fig.update_xaxes(showgrid=False, linecolor=COLOR_GRILLA, ticks="outside", tickcolor=COLOR_GRILLA,
                     automargin=True)
    fig.update_yaxes(gridcolor=COLOR_GRILLA, zeroline=False, automargin=True)
    st.plotly_chart(fig, theme=None, config={"displayModeBar": False})


# --- Datos ----------------------------------------------------------------------
nea = obtener_nea_semanal()

# Temporadas que tienen datos de casos (las otras solo tienen clima)
temporadas_con_casos = sorted(nea.loc[nea["casos"].notna(), "temporada"].unique())

# --- Barra lateral: filtros comunes a todas las pestañas ------------------------
st.sidebar.header("DengueWatch NEA")
st.sidebar.write("Dengue y ambiente en Chaco y Corrientes")

provincias = st.sidebar.multiselect(
    "Provincia", datos.PROVINCIAS_NEA, default=datos.PROVINCIAS_NEA
)
temporadas = st.sidebar.multiselect(
    "Temporada", temporadas_con_casos, default=temporadas_con_casos,
    help="Una temporada va de la semana 31 de un año a la semana 30 del siguiente.",
)
st.sidebar.caption(
    "Datos: Ministerio de Salud de la Nación, Open-Meteo, INA y NOAA. "
    f"Fuente de lectura: {datos.FUENTE}."
)

if not provincias or not temporadas:
    st.info("Elegí al menos una provincia y una temporada en la barra lateral para ver los datos.")
    st.stop()

filtrado = aplicar_filtros(nea, provincias, temporadas)

# Casos sumando las provincias elegidas, semana por semana
casos_por_semana = filtrado.groupby("semana_inicio")["casos"].sum(min_count=1).dropna()

# --- Titular: la frase que resume lo elegido -------------------------------------
st.markdown(
    f'<p class="titular">{frase_resumen(casos_por_semana, provincias, temporadas)}</p>',
    unsafe_allow_html=True,
)

tab_resumen, tab_mapa, tab_clima, tab_enso = st.tabs(["Resumen", "Mapa", "Casos y clima", "El Niño"])

# ================================================================================
# Pestaña 1 — Resumen: ¿cuántos casos hubo y cuándo?
# ================================================================================
with tab_resumen:
    semanas_nino = (filtrado.drop_duplicates("semana_inicio")["fase_enso"] == "El Niño").mean()

    col1, col2, col3 = st.columns(3)
    col1.metric("Temperatura media", f"{filtrado['temp_media'].mean():.1f} °C")
    col2.metric("Lluvia semanal promedio", f"{filtrado['lluvia_mm'].mean():.0f} mm")
    col3.metric("Semanas con El Niño", f"{semanas_nino:.0%}")

    fig = px.line(
        filtrado.dropna(subset=["casos"]),
        x="semana_inicio", y="casos", color="provincia",
        color_discrete_map=COLORES_PROVINCIA,
        labels={"semana_inicio": "", "casos": "Casos confirmados", "provincia": "Provincia"},
    )
    fig.update_traces(line_width=2.2)
    fig.update_layout(hovermode="x unified")
    fechas_en_castellano(fig, filtrado["semana_inicio"])
    mostrar(fig, "Casos confirmados por semana")

# ================================================================================
# Pestaña 2 — Mapa: ¿dónde se concentraron los casos?
# ================================================================================
with tab_mapa:
    geo = obtener_departamentos_geo()
    casos_depto = obtener_casos_departamento()
    casos_depto = casos_depto[casos_depto["provincia"].isin(provincias)
                              & casos_depto["temporada"].isin(temporadas)]

    # Total por departamento. Se agrupa por el código INDEC completo (no por nombre) porque
    # algunos departamentos aparecen escritos de dos formas en los datos de origen.
    nombres = pd.DataFrame([f["properties"] for f in geo["features"]])
    por_depto = (
        casos_depto.groupby("id_indec", as_index=False)["casos"].sum()
        .merge(nombres, on="id_indec", how="right")      # incluye departamentos con 0 casos
        .fillna({"casos": 0})
    )
    por_depto = por_depto[por_depto["provincia"].isin(provincias)]

    # Escala logarítmica: Resistencia tiene tantos casos que en escala lineal el resto
    # quedaría casi blanco y no se vería que el dengue llegó a casi toda la región.
    por_depto["color"] = np.log10(por_depto["casos"] + 1)
    marcas = [0, 10, 100, 1_000, 10_000]

    # Fondo del mapa del mismo color que la página y sin calles: no depende de servidores de mapas
    estilo_mapa = {"version": 8, "sources": {}, "layers": [
        {"id": "fondo", "type": "background", "paint": {"background-color": "#F3F5F2"}}
    ]}

    col_mapa, col_ranking = st.columns([3, 2], gap="large")

    with col_mapa:
        fig = px.choropleth_map(
            por_depto, geojson=geo, locations="id_indec",
            featureidkey="properties.id_indec", color="color",
            color_continuous_scale=["#F7E6E9", "#E8909C", "#C8324B", "#7A1428"],
            range_color=[0, np.log10(max(por_depto["casos"].max(), 10) + 1)],
            hover_name="departamento",
            hover_data={"provincia": True, "casos": ":,.0f", "id_indec": False, "color": False},
            labels={"casos": "Casos", "provincia": "Provincia"},
            center={"lat": -27.9, "lon": -59.6}, zoom=4.9,
        )
        fig.update_layout(map_style=estilo_mapa)
        fig.update_traces(marker_line_color="#FFFFFF", marker_line_width=0.8)
        fig.update_layout(coloraxis_colorbar=dict(
            title="Casos", thickness=10, len=0.7, orientation="h", x=0.5, xanchor="center", y=-0.02,
            title_side="top",
            tickvals=[np.log10(m + 1) for m in marcas], ticktext=[numero(m) for m in marcas],
        ))
        mostrar(fig, "Casos confirmados por departamento", alto=580)

    with col_ranking:
        top = por_depto.nlargest(10, "casos").sort_values("casos")
        fig = px.bar(top, x="casos", y="departamento", orientation="h",
                     text=top["casos"].map(numero), hover_data={"provincia": True},
                     labels={"casos": "Casos confirmados", "departamento": "", "provincia": "Provincia"})
        fig.update_traces(marker_color=COLOR_CASOS, textposition="outside", cliponaxis=False)
        fig.update_xaxes(visible=False)
        mostrar(fig, "Los 10 departamentos con más casos", alto=580)

    sin_ubicar = int(casos_depto.loc[casos_depto["id_depto_indec"] == 999, "casos"].sum())
    st.caption(
        "Colores en escala logarítmica (cada tono es 10 veces más casos que el anterior). "
        "Son casos totales, no tasas: los departamentos más poblados tienden a sumar más. "
        f"{numero(sin_ubicar)} casos no tienen departamento informado y no aparecen en el mapa. "
        "Contornos: Instituto Geográfico Nacional."
    )

# ================================================================================
# Pestaña 3 — Casos y clima: ¿el clima de hace unas semanas anticipa los casos?
# ================================================================================
with tab_clima:
    col_var, col_desfase, col_prov = st.columns([3, 4, 2])
    variable = col_var.selectbox(
        "Variable ambiental", list(VARIABLES_AMBIENTALES),
        format_func=VARIABLES_AMBIENTALES.get,
    )
    semanas = col_desfase.slider(
        "Semanas antes de los casos", 0, MAX_SEMANAS_DESFASE, 4,
        help="El mosquito necesita semanas para reproducirse y el virus para incubarse: "
             "el clima de hoy puede reflejarse en los casos de dentro de un mes o más.",
    )
    # Una sola provincia en este gráfico para no mezclar dos climas distintos en un eje
    provincia_clima = col_prov.selectbox("Provincia", provincias)
    etiqueta = VARIABLES_AMBIENTALES[variable]

    serie = aplicar_filtros(desfasar(nea, variable, semanas), [provincia_clima], temporadas)
    serie = serie.dropna(subset=["casos"])

    # Doble eje: casos (barras, izquierda) y variable desfasada (línea, derecha)
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_trace(go.Bar(x=serie["semana_inicio"], y=serie["casos"], name="Casos",
                         marker_color=COLOR_CASOS, opacity=0.75), secondary_y=False)
    fig.add_trace(go.Scatter(x=serie["semana_inicio"], y=serie[f"{variable}_desfasada"],
                             name=f"{etiqueta}, promedio de {SEMANAS_PROMEDIO} semanas",
                             mode="lines", line=dict(color=COLOR_AMBIENTE, width=2.2)),
                  secondary_y=True)
    fig.update_yaxes(title_text="Casos confirmados", secondary_y=False)
    fig.update_yaxes(title_text=etiqueta, secondary_y=True, showgrid=False, tickformat=".0f")
    fig.update_layout(hovermode="x unified", bargap=0.1)
    fechas_en_castellano(fig, serie["semana_inicio"])
    mostrar(fig, f"{provincia_clima}: casos frente a {etiqueta.lower()} de {semanas} semanas antes")

    # ¿Con qué desfase la relación es más fuerte?
    corr = correlacion_por_desfase(nea, variable, provincias, temporadas)
    mejor = corr.loc[corr["correlacion"].idxmax()]

    fig_corr = px.bar(corr, x="semanas", y="correlacion",
                      labels={"semanas": "Semanas de anticipación", "correlacion": "Correlación con los casos"})
    fig_corr.update_traces(marker_color=[COLOR_AMBIENTE if s == semanas else "#C9D3CF" for s in corr["semanas"]])
    fig_corr.update_yaxes(range=[-1, 1])
    fig_corr.update_xaxes(dtick=1)
    mostrar(fig_corr, "¿Con cuántas semanas de anticipación se relaciona más?", alto=320)

    st.caption(
        f"La relación más fuerte aparece con {int(mejor['semanas'])} semanas de anticipación "
        f"(correlación {mejor['correlacion']:.2f}); la barra marcada es la elegida arriba. "
        f"La variable ambiental se toma como promedio de {SEMANAS_PROMEDIO} semanas. "
        "Que dos variables se muevan juntas no prueba que una cause a la otra."
    )

# ================================================================================
# Pestaña 4 — El Niño: ¿en qué fase climática hay más casos?
# ================================================================================
with tab_enso:
    con_casos = filtrado.dropna(subset=["casos"])
    resumen_enso = (
        con_casos.groupby("fase_enso", observed=True)["casos"]
        .agg(promedio="mean", semanas="count")
        .reindex(ORDEN_ENSO).dropna().reset_index()
    )

    fig = px.bar(
        resumen_enso, x="fase_enso", y="promedio", color="fase_enso",
        color_discrete_map=COLORES_ENSO, text_auto=".0f",
        hover_data={"semanas": True, "fase_enso": False},
        labels={"fase_enso": "", "promedio": "Casos promedio por semana", "semanas": "Semanas con datos"},
    )
    fig.update_traces(textposition="outside", cliponaxis=False)
    fig.update_layout(showlegend=False, bargap=0.45)
    mostrar(fig, "Casos semanales promedio según la fase de El Niño", alto=360)

    # Evolución del índice Niño 3.4 en el período elegido, con la fase como color de cada semana
    serie_enso = filtrado.groupby("semana_inicio").agg(
        casos=("casos", lambda s: s.sum(min_count=1)),
        nino34=("nino34_anom", "first"),
        fase=("fase_enso", "first"),
    ).reset_index()

    fig = make_subplots(specs=[[{"secondary_y": True}]])
    for fase in ORDEN_ENSO:
        d = serie_enso[serie_enso["fase"] == fase]
        fig.add_trace(go.Bar(x=d["semana_inicio"], y=d["casos"], name=fase,
                             marker_color=COLORES_ENSO[fase]), secondary_y=False)
    fig.add_trace(go.Scatter(x=serie_enso["semana_inicio"], y=serie_enso["nino34"], name="Índice Niño 3.4",
                             mode="lines", line=dict(color=COLOR_TINTA, width=1.5, dash="dot")),
                  secondary_y=True)
    fig.update_yaxes(title_text="Casos confirmados", secondary_y=False)
    fig.update_yaxes(title_text="Anomalía Niño 3.4 (°C)", secondary_y=True, showgrid=False, tickformat=".1f")
    fig.update_layout(hovermode="x unified", barmode="overlay", bargap=0.1)
    fechas_en_castellano(fig, serie_enso["semana_inicio"])
    mostrar(fig, "Casos por semana según la fase de El Niño")

    st.caption(
        "Cada barra es una semana, coloreada según la fase de El Niño de ese momento. "
        "Hay pocas temporadas con casos (2022 a 2025), así que la comparación es orientativa: "
        "el brote de 2023 ocurrió en fase neutral."
    )
