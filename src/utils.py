import streamlit as st
import pandas as pd
import os
import sys

def get_resource_path(relative_path):
    """ Obtiene la ruta absoluta para recursos, funciona en dev y en PyInstaller """
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

# Cargar CSS
ruta_css = get_resource_path("assets\estilos.css")

with open(ruta_css) as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

def local_css(ruta_css,backgroundcolor=None):
    with open(ruta_css) as f:
        if backgroundcolor:
            st.markdown(f'<style>{f.read().replace("[backgroundcolor]",backgroundcolor)}</style>', unsafe_allow_html=True)
        else:
            st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)

# Temas a aplicar en la página
TEMAS = {
    "Claro": {"bg": "#EAE0CF", "font": "#270672", "font_metrica": "#EAE0CF", "sidebar": "#EAE0CF", "sidebar-pc":"#6D9E51"},
    "Oscuro": {"bg": "#0E1117", "font": "#FAFAFA", "font_metrica": "#0E1117","sidebar": "#262730", "sidebar-pc":"#4E92C9"},
    "Bosque": {"bg": "#EAE0CF", "font": "#0E1117", "font_metrica": "#A4C94E", "sidebar": "#A4C94E", "sidebar-pc":"#A4C94E"}
}

def inicializar_estilos():
    # Inicializa el estado si no existe
    if 'tema_actual' not in st.session_state:
        st.session_state['tema_actual'] = ("Claro",TEMAS["Claro"])

def aplicar_estilos_globales():
    # Esta función se debe llamar al inicio de cada página
    config = st.session_state['tema_actual'][1]
    css = f"""
    <style>
        [data-testid="stAppViewContainer"] {{
            background-color: {config['bg']};
        }}
        [data-testid="stSidebar"], [data-testid="stToolbar"] {{
            background-color: {config['sidebar']};
        }}
        span [data-testid="stMultiSelect"] {{
            background-color: {config['sidebar-pc']};
        }}
        .stColumn:has(.stMetric) {{
            background-color: {config['font_metrica']} !important;
            color: {config['font_metrica']} !important;
        }}
        h1, h2, h3, p, span, label, .stMarkdown {{
            color: {config['font']} !important;
        }}
        
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)

# Funciones para agrupar datos

def agrupar_dataframe(df, group_cols, agg_col, agg_func):
    """
    Agrupa un DataFrame según columnas y aplica una función de agregación.

    Parámetros:
    df (pd.DataFrame): DataFrame de entrada
    group_cols (list): Lista de columnas para agrupar ['col1','col2']
    agg_col (str): Columna sobre la cual se aplica la función
    agg_func (str): Función de agregación ('sum', 'mean', 'max', 'min', etc.)

    Retorna:
    pd.DataFrame: DataFrame agrupado con la operación aplicada
    """
    if not isinstance(group_cols, list):
        raise ValueError("group_cols debe ser una lista de nombres de columnas")
    
    if agg_func not in ['sum', 'mean', 'max', 'min', 'count', 'median']:
        raise ValueError("Función no soportada. Usa: sum, mean, max, min, count, median")

    return df.groupby(group_cols)[agg_col].agg(agg_func).sort_values(ascending=False,by=agg_col).reset_index()
