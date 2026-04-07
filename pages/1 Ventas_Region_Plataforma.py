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
    page_title="Ventas por Región",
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
    generos_seleccionados = st.sidebar.multiselect(
        'Selecciona un Género:',
        options=df['Genre'].unique(),
        default=df['Genre'].unique()
    )
    if len(generos_seleccionados)==0:
        raise ValueError("Debes elegir al menos un Género")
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
    (df['Genre'].isin(generos_seleccionados)) & 
    ((df['Year_of_Release']>= year_min) & (df['Year_of_Release']<= year_max))
    ]

df_filtered_gp = df[
    (df['Platform'].isin(plataformas_seleccionadas)) &
    (df['Genre'].isin(generos_seleccionados))
    ]

# 1. Análisis por region
df_region=df_filtered.groupby('Region')['Ventas'].sum().sort_values(ascending=False).reset_index()
# Promedio de ventas
avg_ventas_region=df_region['Ventas'].mean()
# Encontrar la fila con las mayores ventas

# DataFrame agrupado:
ventas_genero = df_filtered.groupby(["Genre"])["Ventas"].sum().sort_values(ascending=True).reset_index()
ventas_plataforma = df_filtered.groupby(["Platform"])["Ventas"].sum().sort_values(ascending=True).reset_index()

# Encontrar la fila con las mayores ventas para el genero
fila_max_genero = ventas_genero.loc[ventas_genero["Ventas"].idxmax()]
# Extraer género
genero_max = fila_max_genero["Genre"]

# Encontrar la fila con las mayores ventas para la plataforma
fila_max_plataforma = ventas_plataforma.loc[ventas_plataforma["Ventas"].idxmax()]
# Extraer plataforma
plataforma_max = fila_max_plataforma["Platform"]

fig_region=px.bar(df_region,x=df_region['Region'],y=df_region['Ventas'],
                     orientation='v',title='Ventas Anuales por Región',
                     labels={'Region':'Region','Ventas':'Ventas Totales ($)'},
                     color=df_region['Region'],
                     color_discrete_map=paleta_regiones,
                     hover_data={
                        "Region": True,       # mostrar Genero
                        "Ventas": ":.2f"      # formato numérico con 2 decimales
                        }
                     )
# Agregar línea de promedio
fig_region.add_hline(y=avg_ventas_region, 
              line_dash="dash", 
              line_color="red", 
              annotation_text=f"Promedio $: {avg_ventas_region:.2f}")

fig_region.update_layout(title_x=0.3,title_font=dict(size=20, color="white"),paper_bgcolor="#25343F", plot_bgcolor="#25343F",showlegend=False )

# 1. Agrupar para calcular ventas totales y número de títulos
df_grouped = df_filtered.groupby(['Genre','Platform']).agg(
    Ventas=('Ventas','sum'),
    Titulos=('Name','count')
).reset_index()

# 2. Crear treemap con custom_data
fig_genero = px.treemap(
    df_grouped,
    path=['Genre','Platform'],
    values='Ventas',
    title='Ventas por Género',
    custom_data=['Titulos']  # aquí pasamos el número de títulos
)
fig_genero.update_layout(title_x=0.3,title_font=dict(size=20, color="white"),paper_bgcolor="#25343F", plot_bgcolor="#25343F",showlegend=False )

# 2.1 Personalizar etiquetas en hover
fig_genero.update_traces(
    hovertemplate="<b>Género:</b> %{id}<br>"
                    "<b>Plataform:</b> %{label}<br>" +
                  '<b>Ventas $:</b> %{value:,}<br>Títulos: %{customdata[0]:,}<extra></extra>'
)

# 3. Ventas anuales
df_anual = df_filtered_gp.groupby(['Year_of_Release'])['Ventas'].sum().reset_index()

fig_anual = px.line(df_anual, x='Year_of_Release', y='Ventas',
                    title='Tendencias de Ventas Anuales',
                    labels = {'Ventas':'Ventas Totales ($)','Year_of_Release':'Año de lanzamiento'},
                    color_discrete_sequence=paleta)
fig_anual.update_traces(line=dict(width=3))
fig_anual.update_layout(title_x=0.3,title_font=dict(size=20, color="white"),paper_bgcolor="#25343F", plot_bgcolor="#25343F")

# 4. Ventas anuales por region
df_anual_region = df_filtered_gp.groupby(['Year_of_Release','Region'])['Ventas'].sum().reset_index()

fig_region_anual=px.line(df_anual_region, x="Year_of_Release", y="Ventas", color="Region", markers=True,
              title="Tendencias de Ventas Anuales por Región",
              labels = {'Ventas':'Ventas Totales ($)','Year_of_Release':'Año de lanzamiento'},
              color_discrete_map=paleta_regiones
              )
fig_region_anual.update_traces(line=dict(width=3))
fig_region_anual.update_layout(title_x=0.3,legend=dict(title="Región",font=dict(color="grey", size=12)),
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
st.markdown('<div class="fixed-header">📊 Ventas Anuales de Videojuegos por Plataforma y Región</div>', unsafe_allow_html=True)

# Metricas principales

with st.container(width="stretch",horizontal=False,key="container-indicadores"):
    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        st.metric('Ventas Totales (millones)', f"$ {df_filtered['Ventas'].sum():,.2f}")
    with col2:
        st.metric('Promedio de Ventas Anuales (miles)', f"$ {df_filtered['Ventas'].mean() * 1000000:,.2f}")
    with col3:
        st.metric('Juegos Lanzados', f"{len(df_filtered):,}")
    with col4:
        st.metric('Género con más Ventas', f"{genero_max}")
    with col5:
        st.metric('Plataforma con más Ventas', f"{plataforma_max}")

# Layout con dos columnas
with st.container(key="container-graficas"):
    col1, col2 = st.columns(2)
    with col1:
        st.plotly_chart(fig_genero, width='stretch')
        st.plotly_chart(fig_region, width='stretch')
    with col2:
        st.plotly_chart(fig_anual, width='stretch')
        st.plotly_chart(fig_region_anual, width='stretch')

# 5. Ventas de plataforma por region
df_platform_genero = utils.agrupar_dataframe(df_filtered,['Platform','Genre'],['Ventas'],'sum')

df_platform_region = utils.agrupar_dataframe(df_filtered,['Region','Platform'],['Ventas'],'sum')

# Ventas por Genero y Plataforma
fig_platform=px.bar(df_platform_genero[0:40],x='Genre',y='Ventas',
                     orientation='v',title='Cuarenta Ventas más altas por Género y Plataforma',
                     labels={'Genre':'Género - Plataforma','Ventas':'Ventas totales $'},
                     text_auto=True,
                     color='Platform',
                     custom_data=['Platform']
)
fig_platform.update_layout(barmode='stack',title_x=0.3,title_font=dict(size=20, color="white"),paper_bgcolor="#25343F", plot_bgcolor="#25343F",showlegend=False )
fig_platform.update_traces(
    hovertemplate="<b>Plataforma:</b> %{customdata[0]}<br>"
                    "<b>Género:</b> %{label}<br>" +
                  "<b>Ventas $:</b> %{value}<extra></extra>"
)
st.plotly_chart(fig_platform, width='stretch')

fig_genero_tree=px.treemap(df_platform_region[0:40],
                      path=['Platform','Region'],title='Cuarenta Ventas más altas por Plataforma y Región ',
                      values='Ventas',
                      color='Region',
                      color_discrete_map=paleta_regiones,
                      hover_data={
                        "Region": True,       # mostrar Región
                        "Platform": True,    # mostrar Platform
                        "Ventas": ":.2f"      # formato numérico con 2 decimales
                        }
                      )
fig_genero_tree.update_layout(title_x=0.3,title_font=dict(size=20, color="white"),paper_bgcolor="#25343F", plot_bgcolor="#25343F",showlegend=False )
fig_genero_tree.update_traces(
    hovertemplate="<b>Plataforma:</b> %{id}<br>"
                    "<b>Región:</b> %{label}<br>" +
                  "<b>Ventas $:</b> %{value}<extra></extra>"
)
st.plotly_chart(fig_genero_tree, width='stretch')