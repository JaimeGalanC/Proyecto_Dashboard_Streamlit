import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from plotly.subplots import make_subplots
from datetime import datetime, timedelta
import plotly.io as pio
import src.utils as utils
import os
import sys

# Configurar la pagina para el Dashboard
st.set_page_config(
    page_title="Ventas por Rating",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Obtiene los colores de fondo y texto del tema actual
backgroundColor=st.get_option('theme.secondaryBackgroundColor')
textColor=st.get_option('theme.textColor')
paleta=["#1092dd","#f7b801","#47af57","#919297","#cb282a","#274886"]
paleta_regiones={
    "Norteamerica":paleta[0],
    "Japón":paleta[1],
    "USA":paleta[2],
    "Otra":paleta[3]
}

# Aplica estilos CSS personalizados
utils.local_css(utils.get_resource_path("assets\estilos.css"),backgroundColor)

# Es vital llamar a estas funciones al inicio de cada archivo en /pages
utils.inicializar_estilos()
utils.aplicar_estilos_globales()

# Sidebar para filtros
try:
    df = st.session_state["df"]
except Exception as e:
    st.warning("Primero carga un archivo en la página Inicio")
    st.stop()

st.sidebar.header('Filtros')
años_seleccionados=st.sidebar.slider(
    "Selecciona el año de lanzamiento:",
    min_value=min(df['Year_of_Release']),
    max_value=max(df['Year_of_Release']),
    value=(min(df['Year_of_Release']),max(df['Year_of_Release']))
)
year_min,year_max=años_seleccionados
try:
    plataformas_seleccionadas = st.sidebar.multiselect(
        'Selecciona una Plataforma:',
        options=df['Platform'].unique(),
        default=df['Platform'].unique()
    )
    if len(plataformas_seleccionadas)==0:
        raise ValueError("Debes elegir al menos una Plataforma")
except ValueError as e:
    st.error(f"Error: {e}", icon="🚨")
    st.stop()  # Detiene la ejecución del script en este punto

try:
    rating_seleccionados = st.sidebar.multiselect(
        'Selecciona un tipo de Rating:',
        options=df['Rating'].unique(),
        default=df['Rating'].unique()
    )
    if len(rating_seleccionados)==0:
        raise ValueError("Debes elegir al menos un tipo de Rating")
except ValueError as e:
    st.error(f"Error: {e}", icon="🚨")
    st.stop()  # Detiene la ejecución del script en este punto

st.sidebar.write('---')
st.sidebar.write('Nota: Ventas en millones el año de su lanzamiento')
st.sidebar.write("Entertainment Software Rating Board (ESRB) es un sistema de clasificación estadounidense" \
" de contenido de los videojuegos. " \
"Fue establecido en 1994 por la Entertainment Software Association (ESA)")
st.sidebar.write("[Visitar Wikipedia](https://es.wikipedia.org/wiki/Entertainment_Software_Rating_Board)")
# Filtrar datos basados en la selección
df_filtered = df[
    (df['Platform'].isin(plataformas_seleccionadas)) &
    (df['Rating'].isin(rating_seleccionados)) & 
    ((df['Year_of_Release']>= year_min) & (df['Year_of_Release']<= year_max))
    ]

df_filtered_platform_rating = df[
    (df['Platform'].isin(plataformas_seleccionadas)) &
    (df['Rating'].isin(rating_seleccionados))
    ]

df_filtered_platform_year = df[
    (df['Platform'].isin(plataformas_seleccionadas)) &
    ((df['Year_of_Release']>= year_min) & (df['Year_of_Release']<= year_max))
    ]

# 1. Análisis por rating
df_rating=df_filtered.groupby('Rating')['Ventas'].sum().sort_values(ascending=False).reset_index()
# Promedio de ventas
avg_ventas_rating=df_rating['Ventas'].mean()
# Encontrar la fila con las mayores ventas

# DataFrame agrupado:
# La agrupacion está hecha de mayor a menor
df_rating_platform = utils.agrupar_dataframe(df_filtered,['Rating','Platform'],['Ventas'],'sum')

# Dataframe para Ventas de Rating y Plataforma
df_rating = utils.agrupar_dataframe(df_filtered_platform_year,['Rating'],['Ventas'],'sum')

# Creamos el gráfico de barras para el Rating
#2. Análisis por Rating
fig_rating=px.bar(df_rating,x='Rating',y='Ventas',
                     orientation='v',title=' ',
                     labels={'Rating':'Rating','Ventas':'Ventas totales $'},
                     color='Rating'
                     )
fig_rating.update_layout(title_x=0.3,title_font=dict(size=20, color="white"),paper_bgcolor="#25343F", plot_bgcolor="#25343F",showlegend=False )

# Encontrar la fila con las mayores ventas
try:
    fila_max_rating_platform = df_rating_platform.loc[df_rating_platform["Ventas"].idxmax()]
    # Extraer rating
    rating_max = fila_max_rating_platform["Rating"]

    # Extraer plataforma
    plataforma_max = fila_max_rating_platform["Platform"]

    # Extraer ventas máximas
    ventas_max = fila_max_rating_platform['Ventas']
except Exception as e:
    st.error(f"Debes elegir otro rango de fechas para generar una tabla: ", icon="🚨")
    st.stop()  # Detiene la ejecución del script en este punto


# 3. Análisis del Rating por Region
fig_rating_region=px.treemap(df_filtered,
                      path=['Rating','Region'],title='Ventas por Rating y Region (millones)',
                      values='Ventas',
                      color='Region',
                      color_discrete_map=paleta_regiones
                      )
fig_rating_region.update_layout(title_x=0.3,title_font=dict(size=20, color="white"),paper_bgcolor="#25343F", plot_bgcolor="#25343F",showlegend=False )
fig_rating_region.update_traces(
    hovertemplate="<b>Rating:</b> %{id}<br>"
                    "<b>Región:</b> %{label}<br>" +
                  "<b>Ventas $:</b> %{value}<extra></extra>"
)

# 4. Ventas anuales por Rating
df_anual_rating = df_filtered_platform_rating.groupby(['Rating','Year_of_Release'])['Ventas'].sum().reset_index()

fig_rating_anual=px.line(df_anual_rating, x='Year_of_Release', y='Ventas', color='Rating', markers=True,
              title="Tendencias de Ventas Anuales por Rating (millones)",
              labels = {'Ventas':'Ventas Totales ($)','Year_of_Release':'Año de lanzamiento'}
              )
fig_rating_anual.update_traces(line=dict(width=3))
fig_rating_anual.update_layout(title_x=0.3,legend=dict(title="Rating",font=dict(color="grey", size=12)),
        title_font=dict(size=20, color="white"),paper_bgcolor="#25343F", plot_bgcolor="#25343F")

st.markdown(
    """
    <style>
    .stApp {
        background-color:#ada69a;  /* Fondo general */
    }
    </style>
    """,
    unsafe_allow_html=True
)

# Inyectar CSS para fijar el header en cada pagina
st.markdown(
    """
    <style>
    .fixed-header {
        position: fixed;
        top: 0;
        left: 50;
        width: 100%;
        background-color: #ada69a; /* color de fondo */
        color: #270672;              /* color del texto */
        text-align: left;        /* centra el texto */
        font-size: 45px !important;           /* aumenta tamaño del texto */
        font-weight: bold;         /* negrita */
        padding: 70px;
        z-index: 100;
    }
    [data-testid="stSidebar"] {
        border-right: 3px solid #4CAF50; /* color y grosor de la línea */
    }
    .main {
        margin-top: 30px; /* espacio para que el contenido no se superponga */
    }
    </style>
    """,
    unsafe_allow_html=True
)

# Header fijo
st.markdown('<div class="fixed-header">📊 Ventas Anuales de Videojuegos por Rating</div>', unsafe_allow_html=True)

# Metricas principales

with st.container(width="stretch",horizontal=False,key="container-indicadores"):
    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        st.metric('Ventas Totales (millones)', f"$ {df_filtered['Ventas'].sum():,.2f}")
    with col2:
        st.metric('Juegos Lanzados', f"{len(df_filtered):,}")
    with col3:
        st.metric('Rating con más Ventas', f"{rating_max}")
    with col4:
        st.metric('Plataforma principal para ese Rating', f"{plataforma_max}")
    with col5:
        st.metric('Ventas Rating + vendido (millones)', f"\$ {ventas_max:,.2f}")

st.write(5)
st.write(5)
st.write()
st.write()
st.write()

with st.container(width="stretch",horizontal=False):
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("#### Diez principales Ventas por Rating y Plataforma (millones)",text_alignment="center")
        st.dataframe(df_rating_platform.head(10)\
                     .style.format({"Ventas": "$ {:.2f}"})
                     .set_properties(**{
                    'background-color': "#25343F",   # color de fondo
                    'color': 'white'               # color de la fuente
    }) ,hide_index=True)
    with col2:
        st.markdown("#### Ventas por Rating (millones)",text_alignment="center")
        st.plotly_chart(fig_rating, width='stretch')


# Grafico completo en la parte inferior para Treemap de Rating
st.plotly_chart(fig_rating_region, width='stretch')

# Grafico completo en la parte inferior para años de Rating
st.plotly_chart(fig_rating_anual, width='stretch')
