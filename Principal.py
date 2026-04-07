import streamlit as st
import pandas as pd
import src.utils as utils

st.set_page_config(page_title="ICE Videogames", page_icon="📊")
utils.inicializar_estilos()
st.title("Dashboard Principal")
st.header("Selecciona una página en la barra lateral")

# --- CSS para el background ---
page_bg_img = """
<style>
[data-testid="stAppViewContainer"] {
    background-image: url("https://i.pinimg.com/736x/47/8e/1b/478e1b3787b72d901f97de87bbe81628.jpg");
    background-size: cover;
    background-repeat: no-repeat;
    background-attachment: fixed;
    color: #FFD700; /* color de la fuente */
}
h1 {
    text-align: center;
    font-size: 100px !important; /* tamaño grande */
    color: black; /*color fuente */
}
p [data-testid="stMarkdownContainer"] {
    color: #FFD700;
    font-size:20px;
    text-align: center;
}
.stHeading {
    text-align: center;
}
[data-testid="stExpandSidebarButton"] span{
    color: #FFD700;
    font-size:30px
}
[data-testid="stAppDeployButton"] span{
    font-size:20px
}
[data-testid="stHeader"] {
    background: rgba(0,0,0,0); /* hace transparente el header */
}
[data-testid="stSidebar"] {
    background: #EAE0CF; /* sidebar semitransparente rgba(255,255,255,0.8)*/
    color: black;
    font-size:20px;
}
[data-testid="stFileUploader"] p {
        color: black; /* Cambia el color del texto */
        font-weight: bold;
        background-color: #1E90FF;
        padding: 8px 16px;
    }
.stFileUploader label {
        color: red; /* Puedes usar hex (#FF0000), rgb o nombres de color */
        font-weight: bold;
}
/* Selecciona el botón dentro del uploader */
    div[data-testid="stFileUploader"] button {
        color: black;              /* Color del texto */
        background-color: #1E90FF; /* Fondo azul */
        font-weight: bold;         /* Texto en negritas */
        border-radius: 6px;        /* Bordes redondeados */
        padding: 8px 16px;
    }
div[data-testid="stAlertContentInfo"] p {
    background-color: #FFD700; /* Fondo dorado */
    color: red;              /* Texto rojo */
    font-weight: bold;         /* Texto en negritas */
    border-radius: 8px;        /* Bordes redondeados */
    padding: 10px;
    }
.stFileUploaderFileName {
    color: #FFD700;              /* Texto rojo */
}
div[data-testid="stWidgetLabel"] p {
    color: #FFD700;              /* Texto rojo */
    font-weight: bold;         /* Texto en negritas */
    border-radius: 8px;        /* Bordes redondeados */
    padding: 10px;
    }
</style>
"""

st.markdown(page_bg_img, unsafe_allow_html=True)

# Selector de tema en el sidebar
with st.sidebar:
    st.header("Configuración")
    seleccion = st.selectbox("Cambiar Tema Global:", list(utils.TEMAS.keys()))
    
    if st.button("Guardar Cambios"):
        
        # Si el usuario cambia de tema, actualizamos la tupla
        if seleccion != st.session_state:
            st.session_state.tema_actual = (seleccion, utils.TEMAS[seleccion])
            st.rerun()
    st.write("Estilo aplicado:", st.session_state.tema_actual[0])
    
@st.cache_data
def cargar_archivo(archivo):
    data=pd.read_csv(archivo)
    # desdinamizamos las columnas de ventas por region
    # Unpivot con melt
    df_unpivot = pd.melt(
        data,
        id_vars=["Name","Platform", "Year_of_Release", "Genre", "Critic_Score", "User_Score", "Rating"],   # columnas que permanecen fijas
        value_vars=["NA_sales", "EU_sales", "JP_sales", "Other_sales"],     # columnas que se convierten en filas
        var_name="Region_sales",       # nombre de la columna que indica la variable original
        value_name="Ventas"         # nombre de la columna con los valores
    )
    # agregamos las regiones de ventas
    df_unpivot['Region']=[
        'Norteamerica' if val == 'NA_sales' 
        else 'USA' if val == 'EU_sales'
        else  'Japón' if val == 'JP_sales'
        else 'Otra' 
        for val in df_unpivot['Region_sales']
    ]
    df_unpivot = df_unpivot.drop(columns=['Region_sales'])
    df_unpivot['Name'] = df_unpivot['Name'].fillna('Desconocido')
    df_unpivot['Genre'] = df_unpivot['Genre'].fillna('Desconocido')
    df_unpivot['Critic_Score'] = df_unpivot['Critic_Score'].fillna(0)
    df_unpivot['User_Score'] = df_unpivot['User_Score'].fillna(0)
    df_unpivot['User_Score'] = df_unpivot['User_Score'].replace('tbd',0)
    df_unpivot['Rating'] = df_unpivot['Rating'].fillna('No aplica')
    year_mean=df_unpivot['Year_of_Release'].mean()
    df_unpivot['Year_of_Release'] = df_unpivot['Year_of_Release'].fillna(year_mean)
    df_unpivot['Year_of_Release']=df_unpivot['Year_of_Release'].astype(int)
    return df_unpivot

archivo_cargado = st.file_uploader("Selecciona tu archivo en formato CSV")

if archivo_cargado is None:
    st.info("Debes subir un archivo con los datos", icon="🚨")
    st.stop()
else:
    df=cargar_archivo(archivo_cargado)
    st.session_state["df"] = df   # Guardar en session_state
    st.write("Datos cargados correctamente")
    st.info("Subir otro archivo con datos", icon="🚨")

if st.checkbox('Mostrar datos'):
    st.subheader('Dataframe de datos')
    st.dataframe(df.sample(10),hide_index=True,width='stretch')
