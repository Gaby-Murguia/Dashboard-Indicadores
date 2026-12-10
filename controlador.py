"""
Navegacion y control de las paginas
"""
import streamlit as st
import streamlit.components.v1 as components
from config import INDICADORES

def cargar_vista(nombre_vista: str):
    """Carga y muestra la vista seleccionada"""
    cambio_de_vista = st.session_state.get("vista_anterior") != nombre_vista

    if cambio_de_vista:
        st.session_state.pop("idx_archivo_merma", None)
        st.session_state.pop("idx_mes_3d", None)
        st.session_state.pop("archivo_mes_3d_ref", None)
        st.session_state["vista_anterior"] = nombre_vista

    # 1. Primero renderiza la vista seleccionada
    if nombre_vista == "Panel de Control":
        from vistas.vista_panel_control import mostrar_pagina
        mostrar_pagina()
    elif nombre_vista == "Merma":
        from vistas.vista_merma import mostrar_pagina
        mostrar_pagina()
    else:
        st.info(f"Vista '{nombre_vista}' en construccion")

    # 2. Después de renderizar, sube el scroll de todos los contenedores al inicio
    if cambio_de_vista:
        components.html(
            f"""
            <script>
                function subirAlInicio() {{
                    const doc = window.parent.document;
                    const selectores = [
                        'section.main',
                        '[data-testid="stMain"]',
                        '[data-testid="stAppViewContainer"]',
                        '.main'
                    ];
                    selectores.forEach(sel => {{
                        const el = doc.querySelector(sel);
                        if (el) el.scrollTop = 0;
                    }});
                    window.parent.scrollTo(0, 0);
                }}
                // Ejecuta al instante y repite tras 100ms por si AgGrid termina de cargar después
                subirAlInicio();
                setTimeout(subirAlInicio, 100);
                // vista: {nombre_vista}
            </script>
            """,
            height=0
        )

def mostrar_menu():
    """Muestra la barra lateral con el menu de indicadores"""
    st.sidebar.title("Indicadores")

    if "menu_navegacion" not in st.session_state:
        st.session_state["menu_navegacion"] = INDICADORES[0]

    seleccion = st.sidebar.radio(
        "Selecciona un indicador",
        options=INDICADORES,
        key="menu_navegacion"
    )
    return seleccion
