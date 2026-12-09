"""
Punto de entrada principal de la aplicacion
"""
import streamlit as st
from config import NOMBRE_APP, ANCHO_PAGINA
from controlador import mostrar_menu, cargar_vista
from PIL import Image
import os

# Ruta al logo
RUTA_LOGO = os.path.join("recursos", "logo.gif")

# Configuracion de la pagina
st.set_page_config(
    page_title=NOMBRE_APP,
    layout=ANCHO_PAGINA,
    initial_sidebar_state="expanded"
)

# Estilos personalizados — Azul mas suave
st.markdown("""
    <style>

        .block-container {
    padding-top: 1rem !important;
        }

        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #2C4D75 0%, #3D6496 100%);
            color: #FFFFFF;
        }
        [data-testid="stSidebar"] * {
            color: #FFFFFF;
        }
        [data-testid="stSidebar"] hr {
            border-color: rgba(255,255,255,0.2);
        }
        div[role="radiogroup"] label:has(input:checked) > div:first-child {
            background-color: #5B9BD5;
            border: 1px solid #7FB3E8;
            color: #FFFFFF;
        }
        div[role="radiogroup"] label > div:first-child {
            background-color: transparent;
            border: 1px solid rgba(255,255,255,0.25);
            color: #FFFFFF;
            transition: all 0.2s ease;
        }
        div[role="radiogroup"] label:hover > div:first-child {
            background-color: rgba(91, 155, 213, 0.3);
            border-color: #5B9BD5;
        }
    </style>
""", unsafe_allow_html=True)

# Logo en la barra lateral — GIF animado
if os.path.exists(RUTA_LOGO):
    with st.sidebar:
        st.markdown("""
            <style>
                /* Reduce el espacio sin tapar el botón de cerrar (X / <) */
                [data-testid="stSidebarHeader"] {
                    padding-bottom: 0px !important;
                }
                section[data-testid="stSidebarContent"] {
                    padding-top: 0px !important;
                }
                /* Asegura que el botón de abrir/cerrar barra siempre sea visible */
                [data-testid="stSidebarCollapseButton"] button,
                [data-testid="collapsedControl"] button {
                    color: #2C4D75 !important;
                    background-color: rgba(255, 255, 255, 0.85) !important;
                    border-radius: 50%;
                }
                .gif-logo {
                    display: block;
                    margin: -40px auto 0 auto;
                    width: 260px; /* Ajustado para que no desborde el ancho */
                }
            </style>
        """, unsafe_allow_html=True)
        
        import base64
        with open(RUTA_LOGO, "rb") as f:
            gif_bytes = base64.b64encode(f.read()).decode()
        
        st.markdown(f"""
            <img src="data:image/gif;base64,{gif_bytes}" class="gif-logo">
        """, unsafe_allow_html=True)
        
        st.markdown("<hr style='margin: 20px 0;'>", unsafe_allow_html=True)



# Titulo principal
st.title(NOMBRE_APP)

# Navegacion y contenido
seleccion = mostrar_menu()
cargar_vista(seleccion)



