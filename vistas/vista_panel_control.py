"""
Pagina de Inicio — Panel de Control
Empresa: Etiquetas Electrónicas de Occidente S.A. de C.V.
"""
import streamlit as st
from datetime import datetime

def mostrar_pagina():
    """Renderiza la pagina de inicio / panel de control"""
    
    # Encabezado
    st.markdown("""
    <div style="padding: 10px 0 20px 0;">
        <h2 style="color: #2C4D75; margin: 0;">🏠 Panel de Control</h2>
        <p style="color: #666666; font-size: 14px; margin-top: 5px;">
            Sistema de Monitoreo y Control de Producción
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Fecha y hora actual
    fecha_actual = datetime.now().strftime("%A, %d de %B de %Y — %H:%M:%S")
    st.markdown(f"""
    <div style="text-align: right; color: #666666; font-size: 14px; padding-bottom: 15px;">
        📅 {fecha_actual}
    </div>
    """, unsafe_allow_html=True)
    
    st.divider()
    
    # Seccion de accesos rapidos
    st.subheader("Accesos Rápidos")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div style="background-color: #FFFFFF; border: 2px solid #D81E3E; border-radius: 12px; 
                    padding: 30px 20px; text-align: center; min-height: 170px; 
                    box-shadow: 0 3px 8px rgba(216, 30, 62, 0.1);">
            <span style="font-size: 36px;">📉</span>
            <h3 style="color: #1A1A1A; margin: 15px 0 8px 0; font-size: 19px;">Merma</h3>
            <p style="color: #666666; font-size: 14px;">Registro y análisis de desperdicio</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div style="background-color: #F8F8F8; border: 2px solid #E5E5E5; border-radius: 12px; 
                    padding: 30px 20px; text-align: center; min-height: 170px;">
            <span style="font-size: 36px;">📊</span>
            <h3 style="color: #888888; margin: 15px 0 8px 0; font-size: 19px;">Producción</h3>
            <p style="color: #AAAAAA; font-size: 14px;">Próximamente</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div style="background-color: #F8F8F8; border: 2px solid #E5E5E5; border-radius: 12px; 
                    padding: 30px 20px; text-align: center; min-height: 170px;">
            <span style="font-size: 36px;">✅</span>
            <h3 style="color: #888888; margin: 15px 0 8px 0; font-size: 19px;">Calidad</h3>
            <p style="color: #AAAAAA; font-size: 14px;">Próximamente</p>
        </div>
        """, unsafe_allow_html=True)
    
    st.divider()
    
    # Pie de pagina
    st.markdown("""
    <div style="text-align: center; padding: 20px 0; color: #888888; font-size: 13px;">
        <p>Etiquetas Electrónicas de Occidente S.A. de C.V. © 2026</p>
    </div>
    """, unsafe_allow_html=True)
