"""
Pagina de Inicio — Panel de Control
Empresa: Etiquetas Electrónicas de Occidente S.A. de C.V.
"""
import os
import re
import base64
import mimetypes
import pandas as pd
import streamlit as st
from datetime import datetime
from config import CARPETA_MERMA
from vistas.vista_merma import listar_archivos_resumen, cargar_resumen_merma
from gestor_actualizaciones import obtener_fecha_actualizacion


@st.cache_data
def cargar_data_uri(ruta_imagen):
    if os.path.exists(ruta_imagen):
        mime, _ = mimetypes.guess_type(ruta_imagen)
        mime = mime or "image/png"
        with open(ruta_imagen, "rb") as f:
            b64 = base64.b64encode(f.read()).decode()
        return f"data:{mime};base64,{b64}"
    return None


def obtener_fecha_es():
    dias = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
    meses = [
        "enero", "febrero", "marzo", "abril", "mayo", "junio",
        "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"
    ]
    ahora = datetime.now()
    return f"{dias[ahora.weekday()]}, {ahora.day:02d} de {meses[ahora.month - 1]} de {ahora.year} — {ahora.strftime('%H:%M:%S')}"


def ir_a_merma():
    """Callback que cambia la vista y sincroniza el menú lateral"""
    st.session_state["menu_navegacion"] = "Merma"


def cargar_icono_base64(ruta_imagen):
    if os.path.exists(ruta_imagen):
        with open(ruta_imagen, "rb") as f:
            return base64.b64encode(f.read()).decode()
    return ""


def obtener_kpis_ejecutivos():
    """Calcula los KPIs gerenciales del archivo más reciente de Merma"""
    archivos = listar_archivos_resumen()
    if not archivos:
        return None

    archivo_actual = archivos[0]
    match = re.search(r'(20\d{2})', archivo_actual)
    anio = match.group(1) if match else ""

    ruta = os.path.join(CARPETA_MERMA, archivo_actual)
    df = cargar_resumen_merma(ruta)
    if df.empty:
        return None

    df["Mes"] = df["Mes"].astype(str).str.strip()
    df["$ Desperdicio"] = pd.to_numeric(df["$ Desperdicio"], errors="coerce").fillna(0)
    df["Costo Directo"] = pd.to_numeric(df["Costo Directo"], errors="coerce").fillna(0)
    df["Eventos"] = pd.to_numeric(df["Eventos"], errors="coerce").fillna(0)

    # Totales anuales
    tot_desp = df["$ Desperdicio"].sum()
    tot_costo = df["Costo Directo"].sum()
    tot_eventos = int(df["Eventos"].sum())
    pct_global = (tot_desp / tot_costo * 100) if tot_costo > 0 else 0.0

    # Orden cronológico de meses para comparar último mes vs anterior
    mapa_meses = {
        "ene": 1, "feb": 2, "mar": 3, "abr": 4, "may": 5, "jun": 6,
        "jul": 7, "ago": 8, "sep": 9, "oct": 10, "nov": 11, "dic": 12
    }

    def clave_cron(m):
        txt = str(m).lower()
        num = mapa_meses.get(txt[:3], 99)
        m_anio = re.search(r'(\d{2,4})', txt)
        return (int(m_anio.group(1)) if m_anio else 0, num)

    df_mes = df.groupby("Mes", as_index=False)[["$ Desperdicio", "Costo Directo", "Eventos"]].sum()
    df_mes["orden"] = df_mes["Mes"].apply(clave_cron)
    df_mes = df_mes.sort_values("orden").reset_index(drop=True)
    df_mes["% Merma"] = df_mes.apply(
        lambda r: (r["$ Desperdicio"] / r["Costo Directo"] * 100) if r["Costo Directo"] > 0 else 0.0,
        axis=1
    )

    ultimo_mes = df_mes.iloc[-1]["Mes"]
    pct_ultimo = df_mes.iloc[-1]["% Merma"]
    delta_pct = None
    if len(df_mes) >= 2:
        pct_anterior = df_mes.iloc[-2]["% Merma"]
        delta_pct = pct_ultimo - pct_anterior

    # Supervisor con mayor % de merma acumulado en el año
    df["Supervisor"] = df["Supervisor"].astype(str).str.strip()
    df_sup = (
        df.groupby("Supervisor", as_index=False)[["$ Desperdicio", "Costo Directo"]]
        .sum()
    )
    df_sup["% Merma Sup"] = df_sup.apply(
        lambda r: (r["$ Desperdicio"] / r["Costo Directo"] * 100) if r["Costo Directo"] > 0 else 0.0,
        axis=1
    )
    df_sup = df_sup.sort_values("% Merma Sup", ascending=False).reset_index(drop=True)

    top_sup = df_sup.iloc[0]["Supervisor"] if not df_sup.empty else "-"
    top_sup_pct = df_sup.iloc[0]["% Merma Sup"] if not df_sup.empty else 0.0

    return {
        "anio": anio,
        "pct_global": pct_global,
        "tot_desp": tot_desp,
        "tot_costo": tot_costo,
        "tot_eventos": tot_eventos,
        "ultimo_mes": ultimo_mes,
        "pct_ultimo": pct_ultimo,
        "delta_pct": delta_pct,
        "top_sup": top_sup,
        "top_sup_pct": top_sup_pct,
    }


def mostrar_pagina():
    """Renderiza la pagina de inicio / panel de control"""
    
    ruta_icono = os.path.join("recursos", "icono_merma.gif")
    data_uri = cargar_data_uri(ruta_icono)

    if data_uri:
        st.markdown(f"""
        <style>
        button[kind="secondary"] p::before {{
            content: "";
            display: block;
            width: 100px;
            height: 100px;
            margin: 0 auto 8px auto;
            background-image: url("{data_uri}");
            background-size: contain;
            background-repeat: no-repeat;
            background-position: center;
        }}
        </style>
        """, unsafe_allow_html=True)
    else:
        st.warning(f"⚠️ No se encontró la imagen en: {os.path.abspath(ruta_icono)}")


    # Estilos uniformes + animación en cascada horizontal
    st.markdown("""
    <style>
    @keyframes cascadaHorizontal {
        0% {
            opacity: 0;
            transform: translateX(-22px);
        }
        100% {
            opacity: 1;
            transform: translateX(0);
        }
    }

    /* Cascada horizontal escalonada en las columnas de KPIs y Accesos */
    div[data-testid="stHorizontalBlock"]:has(div[data-testid="stMetric"]) > div,
    div[data-testid="stHorizontalBlock"]:has(button[kind="secondary"]) > div {
        animation: cascadaHorizontal 0.45s cubic-bezier(0.22, 1, 0.36, 1) both;
    }
    div[data-testid="stHorizontalBlock"]:has(div[data-testid="stMetric"]) > div:nth-child(1),
    div[data-testid="stHorizontalBlock"]:has(button[kind="secondary"]) > div:nth-child(1) {
        animation-delay: 0.05s;
    }
    div[data-testid="stHorizontalBlock"]:has(div[data-testid="stMetric"]) > div:nth-child(2),
    div[data-testid="stHorizontalBlock"]:has(button[kind="secondary"]) > div:nth-child(2) {
        animation-delay: 0.14s;
    }
    div[data-testid="stHorizontalBlock"]:has(div[data-testid="stMetric"]) > div:nth-child(3),
    div[data-testid="stHorizontalBlock"]:has(button[kind="secondary"]) > div:nth-child(3) {
        animation-delay: 0.23s;
    }
    div[data-testid="stHorizontalBlock"]:has(div[data-testid="stMetric"]) > div:nth-child(4) {
        animation-delay: 0.32s;
    }

    /* Altura 100% uniforme en las 4 tarjetas de Resumen Ejecutivo */
    div[data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-left: 4px solid #2C4D75;
        border-radius: 10px;
        padding: 16px 18px;
        height: 138px !important;
        min-height: 138px !important;
        max-height: 138px !important;
        display: flex !important;
        flex-direction: column !important;
        justify-content: center !important;
        box-shadow: 0 2px 5px rgba(0, 0, 0, 0.04);
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    div[data-testid="stMetric"]:hover {
        transform: translateY(-2px);
        box-shadow: 0 5px 12px rgba(44, 77, 117, 0.12);
    }

    /* Altura 100% uniforme en las tarjetas de Accesos Rápidos (185px exactos) */
    div[data-testid="stHorizontalBlock"]:has(button[kind="secondary"]) > div:first-child button {
        background-color: #FFFFFF !important;
        border: 2px solid #D81E3E !important;
        border-radius: 12px !important;
        padding: 24px 20px !important;
        height: 185px !important;
        min-height: 185px !important;
        max-height: 185px !important;
        width: 100% !important;
        box-shadow: 0 3px 8px rgba(216, 30, 62, 0.1) !important;
        transition: all 0.2s ease-in-out !important;
        display: flex !important;
        flex-direction: column !important;
        align-items: center !important;
        justify-content: center !important;
    }
    div[data-testid="stHorizontalBlock"]:has(button[kind="secondary"]) > div:first-child button:hover {
        background-color: #FFF5F7 !important;
        transform: translateY(-3px) !important;
        box-shadow: 0 6px 14px rgba(216, 30, 62, 0.18) !important;
        border-color: #B51530 !important;
    }
    div[data-testid="stHorizontalBlock"]:has(button[kind="secondary"]) > div:first-child button p {
        color: #1A1A1A !important;
        font-size: 16px !important;
        line-height: 1.5 !important;
        white-space: pre-line !important;
        text-align: center !important;
        margin: 0 !important;
    }
    .tarjeta-acceso-inactiva {
        background-color: #F8F8F8;
        border: 2px solid #E5E5E5;
        border-radius: 12px;
        padding: 24px 20px;
        text-align: center;
        height: 185px;
        min-height: 185px;
        max-height: 185px;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        box-sizing: border-box;
    }

    /* Inserta tu imagen personalizada arriba del texto "Merma" */
    div[data-testid="stHorizontalBlock"]:has(button[kind="secondary"]) > div:first-child button p::before {{
        content: "";
        display: block;
        width: 46px;
        height: 46px;
        margin: 0 auto 10px auto;
        background-image: url("data:image/png;base64,{icono_b64}");
        background-size: contain;
        background-repeat: no-repeat;
        background-position: center;
    }}
    </style>
    """, unsafe_allow_html=True)

    # Encabezado y fecha en una sola franja
    col_head, col_date = st.columns([2, 1])
    with col_head:
        st.markdown("""
        <div style="padding: 5px 0;">
            <h2 style="color: #2C4D75; margin: 0;">🏠 Panel de Control</h2>
            <p style="color: #666666; font-size: 14px; margin-top: 4px;">
                Sistema de Monitoreo de Indicadores de Manufactura
            </p>
        </div>
        """, unsafe_allow_html=True)
    with col_date:
        fecha_merma = obtener_fecha_actualizacion("merma")
        st.markdown(f"""
        <div style="text-align: right; color: #666666; font-size: 13px; padding-top: 18px;">
            🔄 Actualizado: <b>{fecha_merma}</b>
        </div>
        """, unsafe_allow_html=True)

    st.divider()

    # ─── RESUMEN EJECUTIVO CON KPIs ───
    kpis = obtener_kpis_ejecutivos()
    if kpis:
        st.subheader(f"📌 Resumen De Merma {kpis['anio']}")
        k1, k2, k3, k4 = st.columns(4)

        with k1:
            st.metric(
                label="% Merma Acumulada",
                value=f"{kpis['pct_global']:.2f}%",
                delta="Promedio ponderado anual",
                delta_color="off",
                help="Suma total de Desperdicio / Suma total de Costo Directo"
            )
        with k2:
            delta_str = f"{kpis['delta_pct']:+.2f} pts vs mes ant." if kpis["delta_pct"] is not None else "Primer mes registrado"
            st.metric(
                label=f"% Merma ({kpis['ultimo_mes']})",
                value=f"{kpis['pct_ultimo']:.2f}%",
                delta=delta_str,
                delta_color="inverse"
            )
        with k3:
            st.metric(
                label="Desperdicio Acumulado",
                value=f"${kpis['tot_desp']:,.0f}",
                delta=f"Costo Dir: ${kpis['tot_costo']:,.0f}",
                delta_color="off"
            )
        with k4:
            st.metric(
                label="Mayor Promedio % Merma Anual",
                value=f"{kpis['top_sup_pct']:.2f}%",
                delta=f"Mayor impacto: {kpis['top_sup']}",
                delta_color="off"
            )


        st.divider()

    # ─── SECCIÓN DE ACCESOS RÁPIDOS ───
    st.subheader("Accesos Rápidos")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.button(
            "**Merma**\nRegistro y análisis de desperdicio",
            key="btn_acceso_merma",
            on_click=ir_a_merma,
            type="secondary",
            use_container_width=True
        )

    with col2:
        st.markdown("""
        <div class="tarjeta-acceso-inactiva">
            <span style="font-size: 36px;">📊</span>
            <h3 style="color: #888888; margin: 12px 0 6px 0; font-size: 19px;">Producción</h3>
            <p style="color: #AAAAAA; font-size: 14px; margin: 0;">Próximamente</p>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown("""
        <div class="tarjeta-acceso-inactiva">
            <span style="font-size: 36px;">✅</span>
            <h3 style="color: #888888; margin: 12px 0 6px 0; font-size: 19px;">Calidad</h3>
            <p style="color: #AAAAAA; font-size: 14px; margin: 0;">Próximamente</p>
        </div>
        """, unsafe_allow_html=True)

    st.divider()

    # Pie de página
    st.markdown("""
    <div style="text-align: center; padding: 15px 0; color: #888888; font-size: 13px;">
        <p>Etiquetas Electrónicas de Occidente S.A. de C.V. © 2026</p>
    </div>
    """, unsafe_allow_html=True)
