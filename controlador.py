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
        # Reinicia filtros de Merma
        st.session_state.pop("idx_archivo_merma", None)
        st.session_state.pop("idx_mes_3d", None)
        st.session_state.pop("archivo_mes_3d_ref", None)
        # Reinicia filtros de Defectos de Impresión
        st.session_state.pop("def_anio", None)
        st.session_state.pop("def_mes", None)
        st.session_state["forzar_ultimo_mes"] = True
        st.session_state["vista_anterior"] = nombre_vista
        st.session_state.pop("merma_anio", None)
        st.session_state.pop("merma_mes", None)


    # 1. Primero renderiza la vista seleccionada
    if nombre_vista == "Panel de Control":
        from vistas.vista_panel_control import mostrar_pagina
        mostrar_pagina()
    elif nombre_vista == "Merma":
        from vistas.vista_merma import mostrar_pagina
        mostrar_pagina()
    elif nombre_vista == "Defectos de Impresión":
        from vistas.vista_defectos_impresion import mostrar_pagina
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
    """Muestra la barra lateral con el menu de indicadores en cascada"""
    st.sidebar.title("Indicadores")

    if "vista_activa_persistente" not in st.session_state:
        st.session_state["vista_activa_persistente"] = INDICADORES[0]

    # Detecta si un botón externo (Panel de Control) cambió menu_navegacion
    if "menu_navegacion" in st.session_state:
        val_externo = str(st.session_state["menu_navegacion"]).replace("↳ ", "").strip()
        if val_externo in INDICADORES and val_externo != st.session_state["vista_activa_persistente"]:
            st.session_state["vista_activa_persistente"] = val_externo
            # Sincroniza el widget visual SOLO cuando el cambio vino de afuera
            st.session_state["_radio_widget_nav"] = (
                "↳ Defectos de Impresión" if val_externo == "Defectos de Impresión" else val_externo
            )

    actual = st.session_state["vista_activa_persistente"]

    # Construye las opciones desplegando el subpanel en cascada bajo Merma
    opciones_menu = []
    for item in INDICADORES:
        if item == "Defectos de Impresión":
            continue
        opciones_menu.append(item)

        if item == "Merma" and actual in ("Merma", "Defectos de Impresión"):
            opciones_menu.append("↳ Defectos de Impresión")

    valor_radio = "↳ Defectos de Impresión" if actual == "Defectos de Impresión" else actual
    idx_actual = opciones_menu.index(valor_radio) if valor_radio in opciones_menu else 0

    if actual in ("Merma", "Defectos de Impresión"):
        st.sidebar.markdown("""
            <style>
                [data-testid="stSidebar"] div[role="radiogroup"] > div:nth-child(3) {
                    margin-left: 26px !important;
                    transition: margin-left 0.2s ease;
                }
            </style>
        """, unsafe_allow_html=True)

    def _al_cambiar_radio():
        elegido = str(st.session_state.get("_radio_widget_nav", INDICADORES[0])).replace("↳ ", "").strip()
        st.session_state["vista_activa_persistente"] = elegido
        st.session_state["menu_navegacion"] = elegido

    st.sidebar.radio(
        "Selecciona un indicador",
        options=opciones_menu,
        index=idx_actual,
        key="_radio_widget_nav",
        on_change=_al_cambiar_radio
    )

    st.session_state["menu_navegacion"] = actual
    return actual

    # Usa index explícito y callback para evitar que Streamlit reinicie al índice 0 al cambiar opciones
    def _actualizar_navegacion():
        elegido = st.session_state.get("_radio_widget_nav", INDICADORES[0])
        st.session_state["menu_navegacion"] = str(elegido).replace("↳ ", "").strip()

    st.sidebar.radio(
        "Selecciona un indicador",
        options=opciones_menu,
        index=idx_actual,
        key="_radio_widget_nav",
        on_change=_actualizar_navegacion
    )

    return str(st.session_state["menu_navegacion"]).replace("↳ ", "").strip()





