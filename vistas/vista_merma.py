"""
Página del indicador de Merma
✅ Estructura real: A=Supervisor, B=Desperdicio, C=Eventos, D=%, E=Costo Directo
"""
import streamlit as st
import pandas as pd
import openpyxl
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import CARPETA_MERMA, PATRON_ARCHIVO_MERMA


@st.cache_data(ttl=60)
def cargar_resumen_merma(ruta_archivo):
    """Lee todas las hojas (meses) del archivo de resumen"""
    datos_completos = []
    
    try:
        wb = openpyxl.load_workbook(ruta_archivo, data_only=True)
        
        for nombre_hoja in wb.sheetnames:
            hoja = wb[nombre_hoja]
            
            for fila in range(3, hoja.max_row + 1):
                # Estructura real:
                # A = Supervisor
                # B = $ Desperdicio supervisor
                # C = Eventos
                # D = %
                # E = Costo Directo
                supervisor = hoja.cell(row=fila, column=1).value
                desperdicio = hoja.cell(row=fila, column=2).value
                eventos = hoja.cell(row=fila, column=3).value
                porcentaje = hoja.cell(row=fila, column=4).value
                costo = hoja.cell(row=fila, column=5).value
                
                if supervisor or eventos:
                    datos_completos.append({
                        "Mes": nombre_hoja,
                        "Supervisor": supervisor,
                        "$ Desperdicio": desperdicio,
                        "Eventos": eventos,
                        "%": porcentaje,
                        "Costo Directo": costo
                    })
        
        wb.close()
        return pd.DataFrame(datos_completos) if datos_completos else pd.DataFrame()
    
    except Exception as e:
        st.error(f"Error al leer archivo: {str(e)}")
        return pd.DataFrame()


def listar_archivos_resumen():
    """Devuelve lista de archivos de resumen disponibles"""
    if not os.path.exists(CARPETA_MERMA):
        return []
    
    archivos = [
        archivo for archivo in os.listdir(CARPETA_MERMA)
        if archivo.lower().startswith(PATRON_ARCHIVO_MERMA) and archivo.lower().endswith(".xlsx")
    ]
    return sorted(archivos, reverse=True)


def mostrar_pagina():
    st.title("📉 Merma por Supervisor")
    st.divider()
    
    archivos = listar_archivos_resumen()
    
    if not archivos:
        st.warning("⚠️ No se encontraron archivos de resumen")
        st.info(f"Buscando en: {CARPETA_MERMA}")
        return
    
    archivo_sel = st.selectbox("Selecciona el archivo", options=archivos)
    ruta_archivo = os.path.join(CARPETA_MERMA, archivo_sel)
    
    df = cargar_resumen_merma(ruta_archivo)
    
    if df.empty:
        st.info("📭 Sin datos para mostrar")
        return
    
    # Filtro por mes
    st.sidebar.subheader("Filtros")
    meses = sorted(df["Mes"].unique())
    meses_sel = st.sidebar.multiselect("Mes", options=meses, default=meses)
    
    if meses_sel:
        df = df[df["Mes"].isin(meses_sel)]
    
    # Métricas
    st.subheader("📊 Resumen General")
    
    total_eventos = pd.to_numeric(df["Eventos"], errors="coerce").sum()
    total_costo = pd.to_numeric(df["Costo Directo"], errors="coerce").sum()
    total_desperdicio = pd.to_numeric(df["$ Desperdicio"], errors="coerce").sum()
    prom_pct = pd.to_numeric(df["%"], errors="coerce").mean()
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Eventos", f"{int(total_eventos):,}")
    with col2:
        st.metric("$ Desperdicio", f"${total_desperdicio:,.0f}")
    with col3:
        st.metric("Costo Directo", f"${total_costo:,.2f}")
    with col4:
        st.metric("Promedio %", f"{prom_pct:.2f}%")
    
    st.divider()
    
    # Tabla
    st.subheader("📋 Datos por Supervisor")
    df_display = df.copy()
    df_display["$ Desperdicio"] = pd.to_numeric(df_display["$ Desperdicio"], errors="coerce").apply(
        lambda x: f"${x:,.0f}" if pd.notna(x) else ""
    )
    df_display["Costo Directo"] = pd.to_numeric(df_display["Costo Directo"], errors="coerce").apply(
        lambda x: f"${x:,.2f}" if pd.notna(x) else ""
    )
    df_display["%"] = pd.to_numeric(df_display["%"], errors="coerce").apply(
        lambda x: f"{x:.2f}%" if pd.notna(x) else ""
    )
    st.dataframe(df_display, use_container_width=True, hide_index=True)
    
    # Gráficos
    st.divider()
    st.subheader("📈 Visualización")
    
    col_a, col_b = st.columns(2)
    
    with col_a:
        st.write("$ Desperdicio por Mes")
        df_desp = df.copy()
        df_desp["$ Desperdicio"] = pd.to_numeric(df_desp["$ Desperdicio"], errors="coerce")
        df_desp = df_desp.groupby("Mes")["$ Desperdicio"].sum().reset_index()
        st.bar_chart(df_desp, x="Mes", y="$ Desperdicio", color="#ffaa00")
    
    with col_b:
        st.write("Costo Directo por Mes")
        df_costo = df.copy()
        df_costo["Costo Directo"] = pd.to_numeric(df_costo["Costo Directo"], errors="coerce")
        df_costo = df_costo.groupby("Mes")["Costo Directo"].sum().reset_index()
        st.bar_chart(df_costo, x="Mes", y="Costo Directo", color="#ff4b4b")
