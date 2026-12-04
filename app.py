
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats

sns.set_theme(style="whitegrid")

st.set_page_config(
    page_title="Dashboard de plantas eléctricas",
    layout="wide"
)

# Cargar base de datos
df = pd.read_csv("global_power_plant_database.csv")

st.title("Análisis de plantas eléctricas a nivel mundial")
st.write(
    "Exploración de la capacidad instalada, los tipos de combustible "
    "y la generación estimada de energía eléctrica."
)

# Filtros interactivos
st.sidebar.header("Filtros del análisis")

combustibles = sorted(df["fuel1"].dropna().unique().tolist())

combustible = st.sidebar.selectbox(
    "Tipo de combustible",
    ["Todos"] + combustibles
)

capacidad_min = float(df["capacity_mw"].min())
capacidad_max = float(df["capacity_mw"].max())

rango_capacidad = st.sidebar.slider(
    "Capacidad instalada (MW)",
    min_value=capacidad_min,
    max_value=capacidad_max,
    value=(capacidad_min, capacidad_max)
)

# Aplicar filtros
filtrado = df[
    df["capacity_mw"].between(
        rango_capacidad[0],
        rango_capacidad[1]
    )
].copy()

if combustible != "Todos":
    filtrado = filtrado[
        filtrado["fuel1"] == combustible
    ]

# Exploración de datos
st.header("Exploración de datos")

if filtrado.empty:
    st.warning("No hay registros para los filtros seleccionados.")
else:
    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Número de plantas",
        f"{len(filtrado):,}"
    )

    col2.metric(
        "Capacidad promedio (MW)",
        f"{filtrado['capacity_mw'].mean():,.2f}"
    )

    col3.metric(
        "Desviación estándar (MW)",
        f"{filtrado['capacity_mw'].std():,.2f}"
    )

    st.subheader("Tabla de plantas eléctricas")
    st.dataframe(filtrado, use_container_width=True)

    # Visualizaciones
    st.header("Visualizaciones del análisis")

    # Gráfico 1: Frecuencia por combustible
    st.subheader("1. Centrales eléctricas por tipo de combustible")

    fig, ax = plt.subplots(figsize=(10, 5))

    conteo = filtrado["fuel1"].value_counts()

    sns.barplot(
        x=conteo.index,
        y=conteo.values,
        ax=ax
    )

    ax.set_xlabel("Tipo de combustible")
    ax.set_ylabel("Número de plantas")
    ax.tick_params(axis="x", rotation=45)

    st.pyplot(fig)
    plt.close(fig)

    # Gráfico 2: Distribución de capacidad instalada
    st.subheader("2. Distribución de la capacidad instalada")

    fig, ax = plt.subplots(figsize=(10, 5))

    sns.boxplot(
        data=filtrado,
        y="capacity_mw",
        ax=ax
    )

    ax.set_ylabel("Capacidad instalada (MW)")

    st.pyplot(fig)
    plt.close(fig)

    # Gráfico 3: Capacidad instalada y generación estimada
    st.subheader("3. Relación entre capacidad y generación estimada")

    datos_scatter = filtrado.dropna(
        subset=["capacity_mw", "estimated_generation_gwh"]
    )

    if len(datos_scatter) > 5000:
        datos_scatter = datos_scatter.sample(
            5000,
            random_state=42
        )

    fig, ax = plt.subplots(figsize=(10, 5))

    sns.scatterplot(
        data=datos_scatter,
        x="capacity_mw",
        y="estimated_generation_gwh",
        alpha=0.5,
        ax=ax
    )

    ax.set_xlabel("Capacidad instalada (MW)")
    ax.set_ylabel("Generación estimada (GWh)")

    st.pyplot(fig)
    plt.close(fig)

    # Gráfico 4: Tendencia temporal
    st.subheader("4. Evolución de la capacidad instalada")

    datos_tiempo = filtrado.dropna(
        subset=["commissioning_year", "capacity_mw"]
    )

    datos_tiempo = datos_tiempo[
        datos_tiempo["commissioning_year"].between(1950, 2026)
    ]

    tendencia = (
        datos_tiempo.groupby("commissioning_year")["capacity_mw"]
        .sum()
        .reset_index()
    )

    fig, ax = plt.subplots(figsize=(10, 5))

    sns.lineplot(
        data=tendencia,
        x="commissioning_year",
        y="capacity_mw",
        marker="o",
        ax=ax
    )

    ax.set_xlabel("Año de puesta en marcha")
    ax.set_ylabel("Capacidad instalada total (MW)")

    st.pyplot(fig)
    plt.close(fig)

# Validación estadística
st.header("Validación estadística")

st.write(
    "Comparación de la capacidad instalada entre plantas "
    "hidroeléctricas y solares mediante la prueba t de Welch."
)

hydro = df.loc[
    df["fuel1"] == "Hydro",
    "capacity_mw"
].dropna()

solar = df.loc[
    df["fuel1"] == "Solar",
    "capacity_mw"
].dropna()

t_stat, p_value = stats.ttest_ind(
    hydro,
    solar,
    equal_var=False
)

col1, col2 = st.columns(2)

col1.metric("Estadístico t", f"{t_stat:.4f}")
col2.metric("Valor p", f"{p_value:.4e}")

if p_value < 0.05:
    st.success(
        "Existe una diferencia estadísticamente significativa "
        "entre la capacidad instalada de las plantas hidroeléctricas "
        "y solares."
    )
else:
    st.info(
        "No se encontró una diferencia estadísticamente significativa "
        "entre los dos grupos."
    )

# Hallazgos
st.header("Hallazgos e interpretación")

st.markdown("""
### ¿Qué se analizó?
Se estudió la infraestructura mundial de generación eléctrica mediante
la Global Power Plant Database, considerando la capacidad instalada,
los combustibles utilizados, la ubicación y la generación estimada.

### ¿Qué se encontró?
El análisis de la Tarea 3 registró 28.664 plantas en 164 países.
La capacidad instalada presentó un promedio de 186,10 MW y una mediana
de 18,64 MW, lo que evidencia diferencias importantes en el tamaño
de las instalaciones. También se identificó una asociación positiva
entre capacidad instalada y generación estimada.

### ¿Qué significa?
La infraestructura eléctrica mundial es heterogénea: existen numerosas
plantas de capacidad reducida y otras instalaciones de gran escala.
La relación observada entre capacidad y generación permite comprender
cómo se relaciona el tamaño de las instalaciones con su producción
estimada, sin afirmar que una variable cause por sí sola la otra.

### ¿Qué se recomienda?
Se recomienda analizar la capacidad y la generación por tipo de
combustible y país, y considerar las diferencias entre tecnologías
al planificar la infraestructura energética. También es importante
tener en cuenta los valores extremos y los datos faltantes al interpretar
los resultados.
""")
