"""
Tarjeta KPI reutilizable
"""
import streamlit as st

def mostrar_tarjeta_kpi(titulo: str, valor, unidad: str = "", ayuda: str = ""):
    """Muestra una tarjeta con un indicador clave"""
    st.metric(
        label=titulo,
        value=f"{valor} {unidad}".strip(),
        help=ayuda
    )
