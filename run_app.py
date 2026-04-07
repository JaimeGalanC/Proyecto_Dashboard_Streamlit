import streamlit.web.cli as stcli
import os, sys

def get_resource_path(relative_path):
    """ Obtiene la ruta absoluta de los recursos, funciona para dev y para PyInstaller """
    try:
        # PyInstaller crea una carpeta temporal y guarda la ruta en _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

if __name__ == "__main__":
    # Localizamos el main.py dentro del paquete temporal
    main_script_path = get_resource_path("Principal.py")
    
    sys.argv = [
        "streamlit",
        "run",
        main_script_path,
        "--global.developmentMode=false",
        "--server.headless=true"
    ]
    sys.exit(stcli.main())