"""
Controlador de vistas y menú lateral con desglose en cascada usando st.radio
"""
import streamlit as st
from config import INDICADORES


def mostrar_menu():
    with st.sidebar:
        st.markdown("### 📊 Navegación")

        if "menu_seleccion" not in st.session_state:
            st.session_state["menu_seleccion"] = "Panel de Control"

        actual = st.session_state["menu_seleccion"]

        # Construye las opciones del radio dinámicamente para el efecto en cascada
        opciones_menu = []
        for item in INDICADORES:
            if item == "Defectos de Impresión":
                continue
            opciones_menu.append(item)

            # Si Merma o su subpanel están seleccionados, desglosa el subnivel debajo
            if item == "Merma" and actual in ("Merma", "Defectos de Impresión"):
                opciones_menu.append("↳ Defectos de Impresión")

        valor_radio = "↳ Defectos de Impresión" if actual == "Defectos de Impresión" else actual
        if valor_radio not in opciones_menu:
            valor_radio = "Panel de Control"

        # Estilo sutil de sangría para el subelemento en cascada dentro del radiogroup
        st.markdown("""
            <style>
                div[role="radiogroup"] label:has(input[value="↳ Defectos de Impresión"]) {
                    margin-left: 18px !important;
                    width: calc(100% - 18px) !important;
                    font-size: 0.92em !important;
                }
            </style>
        """, unsafe_allow_html=True)

        seleccion_radio = st.radio(
            "Navegación",
            opciones_menu,
            index=opciones_menu.index(valor_radio),
            label_visibility="collapsed",
            key="radio_navegacion_principal"
        )

        # Limpia el prefijo visual '↳ ' para guardar el nombre real de la vista
        nueva_seleccion = seleccion_radio.replace("↳ ", "")

        if nueva_seleccion != actual:
            st.session_state["menu_seleccion"] = nueva_seleccion
            st.session_state["forzar_ultimo_mes"] = True
            st.rerun()

    return st.session_state["menu_seleccion"]


def cargar_vista(seleccion):
    # Scroll suave hacia arriba al cambiar de vista
    st.markdown(
        "<script>window.parent.document.querySelector('section.main').scrollTo(0, 0);</script>",
        unsafe_allow_html=True
    )

    if seleccion == "Panel de Control":
        from vistas.vista_panel_control import mostrar_pagina
        mostrar_pagina()
    elif seleccion == "Merma":
        from vistas.vista_merma import mostrar_pagina
        mostrar_pagina()
    elif seleccion == "Defectos de Impresión":
        from vistas.vista_defectos_impresion import mostrar_pagina
        mostrar_pagina()
    elif seleccion == "Tiempos de Paros":
        st.info("🚧 Módulo de **Tiempos de Paros** en construcción.")
