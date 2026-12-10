"""
Navegacion y control de las paginas
"""
import streamlit as st
from config import INDICADORES


def cargar_vista(nombre_vista: str):
    """Carga y muestra la vista seleccionada"""
    # Si el usuario viene de otra pestaña, reinicia los selectores de Merma al año y mes actual
    if st.session_state.get("vista_anterior") != nombre_vista:
        st.session_state.pop("idx_archivo_merma", None)
        st.session_state.pop("idx_mes_3d", None)
        st.session_state.pop("archivo_mes_3d_ref", None)
        st.session_state["vista_anterior"] = nombre_vista

    if nombre_vista == "Panel de Control":
        from vistas.vista_panel_control import mostrar_pagina
        mostrar_pagina()
    elif nombre_vista == "Merma":
        from vistas.vista_merma import mostrar_pagina
        mostrar_pagina()
    else:
        st.info(f"Vista '{nombre_vista}' en construccion")


def mostrar_menu():
    """Muestra la barra lateral con el menu de indicadores"""
    st.sidebar.title("Indicadores")
    
    # Inicializa la clave de navegación si no existe
    if "menu_navegacion" not in st.session_state:
        st.session_state["menu_navegacion"] = INDICADORES[0]
        
    seleccion = st.sidebar.radio(
        "Selecciona un indicador",
        options=INDICADORES,
        key="menu_navegacion"
    )
    return seleccion
