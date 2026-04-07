¿Qué determina si un juego es exitoso o no?
En este proyecto analizamos los datos históricos sobre las ventas de videojuegos de la tienda online ICE que vende videojuegos por todo el mundo. Contamos con un dataset que contiene datos desde el año 1980 hasta el año 2016 y lo usamos para planificar una campaña para el 2017.
El dataset contiene reseñas de usuarios y expertos, los géneros, las plataformas (por ejemplo, XBOX o PlayStation) y los datos históricos sobre las ventas de cada videojuego. Tratamos de identificar patrones que determinen si un juego tiene éxito o no. Esto nos permitirá detectar proyectos prometedores y campañas publicitarias.
La clasificación de los videojuegos tiene la abreviatura ESRB. The Entertainment Software Rating Board (la Junta de Clasificación de Software de Entretenimiento) evalúa el contenido de un juego y asigna una clasificación de edad como adolescente o adulto.

El proyecto del Dashboard fue creado en Streamlit. Se asume que el archivo que contiene los datos está limpio y contiene al menos las columnas y sus nombres siguientes:
- 'Name'. Columna con los nombres de los juegos lanzados
- 'Platform'. Columna con los nombres de las plataformas
- Year_of_Release'. Columna de tipo entero con el año de lanzamiento del juego
- 'Genre'. Columna con el tipo de género del juego lanzado
- 'NA_sales'. Columna con las ventas realizadas (en millones) en la región de Norteamérica
- 'EU_sales'. Columna con las ventas realizadas (en millones) en la región de Estados Unidos de América
- 'JP_sales'. Columna con las ventas realizadas (en millones) en la región de Japón
- 'Other_sales'. Columna con las ventas realizadas (en millones) en otras regiones
- 'Critic_Score'. Columna con la calificación otorgada por los críticos a los videojuegos lanzados
- 'User_Score'.	Columna con la calificación otorgada por los usuarios a los videojuegos lanzados
- 'Rating'. Columna con el rating asignado por la Entertainment Software Association (ESA)a los videojuegos lanzados 

La carga de los datos se hace usando un archivo ".csv". Para que el dashboard funcione adecuadamente el archivo proporcionado debe contener al menos esas columnas y esos nombres de columnas especificados.

Este proyecto de Dashboard es algo muy sencillo y a pesar de ello está listo para poder crear una aplicación de tipo ".exe" o ser desplegado. También puede ser modificado para hacer una conexión desde una base de datos o hacer la conexión a una ruta específica desde el código.

Este proyecto fue realizado usando:

- [![Python](https://img.shields.io/badge/Python-yellow?style=for-the-badge&logo=python&logoColor=white&labelColor=101010)]()
- ![Streamlit](https://img.shields.io/badge/Streamlit-Analytics-red?logo=streamlit&labelColor=000000&style=flat-square)
- ![Visual Studio Code](https://img.shields.io/badge/Editor-VS%20Code-blue?logo=visualstudiocode)
