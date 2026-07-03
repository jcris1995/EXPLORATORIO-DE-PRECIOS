import re
import pandas as pd
import plotly.express as px
import streamlit as st

# -----------------------------------------------------------------------
# CONFIGURACIÓN GENERAL DE LA PÁGINA
# -----------------------------------------------------------------------
st.set_page_config(
    page_title="Precios Canasta Básica - Eje Cafetero",
    page_icon="🛒",
    layout="wide",
)

DATA_FILE = "Historico_de_Precios_Productos_de_la_Canasta_Familiar_RAP_Eje_Cafetero_20260701.xlsx"

MESES = {
    "enero": 1, "febrero": 2, "marzo": 3, "abril": 4, "mayo": 5, "junio": 6,
    "julio": 7, "agosto": 8, "septiembre": 9, "octubre": 10,
    "noviembre": 11, "diciembre": 12,
}


def extraer_fecha(fecha_str):
    """Convierte 'sábado, 30 de marzo de 2024' en un pd.Timestamp."""
    match = re.search(r"(\d+) de (\w+) de (\d+)", str(fecha_str))
    if match:
        dia, mes_nombre, anio = match.groups()
        mes = MESES.get(mes_nombre.lower(), 1)
        return pd.Timestamp(year=int(anio), month=mes, day=int(dia))
    return pd.NaT


@st.cache_data
def cargar_datos(ruta_o_archivo):
    df = pd.read_excel(ruta_o_archivo)
    df["Fecha_inicial_dt"] = df["Fecha_inicial"].apply(extraer_fecha)
    df["Fecha_final_dt"] = df["Fecha_final"].apply(extraer_fecha)
    df["Mes_Año"] = df["Fecha_inicial_dt"].dt.to_period("M").astype(str)
    return df


# -----------------------------------------------------------------------
# CARGA DE DATOS
# -----------------------------------------------------------------------
st.title("🛒 Precios de la Canasta Básica - Eje Cafetero")
st.caption("Fuente: Histórico de Precios de Productos de la Canasta Familiar (RAP Eje Cafetero)")

archivo_subido = st.sidebar.file_uploader(
    "Cargar un archivo distinto (opcional)", type=["xlsx"]
)

try:
    precios = cargar_datos(archivo_subido if archivo_subido is not None else DATA_FILE)
except FileNotFoundError:
    st.error(
        f"No se encontró el archivo '{DATA_FILE}'. Súbelo desde la barra lateral "
        "o colócalo en la misma carpeta que app.py."
    )
    st.stop()

# -----------------------------------------------------------------------
# FILTROS (barra lateral)
# -----------------------------------------------------------------------
st.sidebar.header("Filtros")

ciudades = sorted(precios["Ciudad"].unique())
ciudades_sel = st.sidebar.multiselect("Ciudad", ciudades, default=ciudades)

categorias = sorted(precios["Categoria"].unique())
categorias_sel = st.sidebar.multiselect("Categoría", categorias, default=categorias)

fecha_min = precios["Fecha_inicial_dt"].min().date()
fecha_max = precios["Fecha_inicial_dt"].max().date()
rango_fechas = st.sidebar.slider(
    "Rango de fechas",
    min_value=fecha_min,
    max_value=fecha_max,
    value=(fecha_min, fecha_max),
    format="DD/MM/YYYY",
)

df_filtrado = precios[
    (precios["Ciudad"].isin(ciudades_sel))
    & (precios["Categoria"].isin(categorias_sel))
    & (precios["Fecha_inicial_dt"].dt.date >= rango_fechas[0])
    & (precios["Fecha_inicial_dt"].dt.date <= rango_fechas[1])
]

if df_filtrado.empty:
    st.warning("No hay datos para los filtros seleccionados. Ajusta los filtros en la barra lateral.")
    st.stop()

# -----------------------------------------------------------------------
# INDICADORES (KPIs)
# -----------------------------------------------------------------------
col1, col2, col3, col4 = st.columns(4)
col1.metric("Registros filtrados", f"{len(df_filtrado):,}")
col2.metric("Precio medio general", f"$ {df_filtrado['Precio_medio'].mean():,.0f}")
col3.metric("Producto más caro (promedio)",
            df_filtrado.groupby("Productos")["Precio_medio"].mean().idxmax())
col4.metric("Ciudades incluidas", df_filtrado["Ciudad"].nunique())

st.divider()

# -----------------------------------------------------------------------
# GRÁFICO 1: Tendencia del precio medio mensual
# -----------------------------------------------------------------------
st.subheader("📈 Tendencia del precio medio mensual")
tendencia = (
    df_filtrado.groupby("Mes_Año")["Precio_medio"].mean().reset_index().sort_values("Mes_Año")
)
fig1 = px.line(tendencia, x="Mes_Año", y="Precio_medio", markers=True)
fig1.update_layout(xaxis_title="Mes", yaxis_title="Precio medio ($)")
st.plotly_chart(fig1, use_container_width=True)

# -----------------------------------------------------------------------
# GRÁFICO 2 y 3: lado a lado -> Top productos y precio medio por ciudad
# -----------------------------------------------------------------------
c1, c2 = st.columns(2)

with c1:
    st.subheader("🍎 Top 10 productos más registrados")
    top_productos = df_filtrado["Productos"].value_counts().head(10).reset_index()
    top_productos.columns = ["Producto", "Registros"]
    fig2 = px.pie(top_productos, names="Producto", values="Registros", hole=0.4)
    st.plotly_chart(fig2, use_container_width=True)

with c2:
    st.subheader("🏙️ Precio medio por ciudad")
    precio_ciudad = df_filtrado.groupby("Ciudad")["Precio_medio"].mean().sort_values(ascending=False).reset_index()
    fig3 = px.bar(precio_ciudad, x="Ciudad", y="Precio_medio", color="Ciudad")
    fig3.update_layout(showlegend=False, yaxis_title="Precio medio ($)")
    st.plotly_chart(fig3, use_container_width=True)

# -----------------------------------------------------------------------
# GRÁFICO 4: Precio medio por categoría y ciudad (barras apiladas)
# -----------------------------------------------------------------------
st.subheader("📊 Precio medio por categoría y ciudad")
barras = df_filtrado.groupby(["Categoria", "Ciudad"])["Precio_medio"].mean().reset_index()
fig4 = px.bar(barras, x="Categoria", y="Precio_medio", color="Ciudad", barmode="stack")
fig4.update_layout(xaxis_title="Categoría", yaxis_title="Precio medio ($)")
st.plotly_chart(fig4, use_container_width=True)

# -----------------------------------------------------------------------
# GRÁFICO 5: Dispersión precio mínimo vs máximo
# -----------------------------------------------------------------------
st.subheader("🔎 Relación entre precio mínimo y máximo")
muestra = df_filtrado.sample(min(1000, len(df_filtrado)), random_state=42)
fig5 = px.scatter(
    muestra, x="Precio_mínimo", y="Precio_máximo", color="Categoria", opacity=0.6,
    hover_data=["Productos", "Ciudad"],
)
st.plotly_chart(fig5, use_container_width=True)

# -----------------------------------------------------------------------
# GRÁFICO 6: Top 10 productos más costosos dentro de la categoría/filtros
# -----------------------------------------------------------------------
st.subheader("💰 Top 10 productos más costosos (según filtros aplicados)")
top_costosos = (
    df_filtrado.groupby("Productos")["Precio_medio"].mean().sort_values(ascending=False).head(10).reset_index()
)
fig6 = px.bar(top_costosos, x="Precio_medio", y="Productos", orientation="h")
fig6.update_layout(yaxis={"categoryorder": "total ascending"}, xaxis_title="Precio medio ($)")
st.plotly_chart(fig6, use_container_width=True)

# -----------------------------------------------------------------------
# TABLA DE DATOS
# -----------------------------------------------------------------------
with st.expander("Ver datos filtrados (tabla)"):
    st.dataframe(df_filtrado.drop(columns=["Fecha_inicial_dt", "Fecha_final_dt"]))