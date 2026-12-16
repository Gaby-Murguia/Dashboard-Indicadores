"""
Vista: Defectos de Impresión (Subpanel de Merma)
"""
import os
import re
import openpyxl
import pandas as pd
import streamlit as st
from config import (
    CARPETA_MERMA,
    PATRON_ARCHIVO_MERMA,
    FILA_INICIO_DEFECTOS_DESTINO,
    COL_INICIO_DEFECTOS_DESTINO,
)

MAPA_MESES = {
    "ENE": 1, "FEB": 2, "MAR": 3, "ABR": 4, "MAY": 5, "JUN": 6,
    "JUL": 7, "AGO": 8, "SEP": 9, "OCT": 10, "NOV": 11, "DIC": 12
}

def listar_archivos_defectos():
    """Devuelve {anio: ruta_completa} de los libros resumen merma disponibles."""
    archivos = {}
    if not os.path.exists(CARPETA_MERMA):
        return archivos

    for nombre in os.listdir(CARPETA_MERMA):
        if nombre.startswith("~$") or not nombre.lower().endswith(".xlsx"):
            continue
        if PATRON_ARCHIVO_MERMA.lower() in nombre.lower():
            match = re.search(r"(20\d{2})", nombre)
            if match:
                archivos[match.group(1)] = os.path.join(CARPETA_MERMA, nombre)

    return dict(sorted(archivos.items(), reverse=True))

@st.cache_data(ttl=60)
def cargar_datos_defectos(ruta_archivo, marca_tiempo):
    """Lee la tabla de Defectos de Impresión de todas las hojas mensuales (ENE-26, FEB-26...)."""
    registros = []
    try:
        wb = openpyxl.load_workbook(ruta_archivo, data_only=True)
        for hoja in wb.sheetnames:
            prefijo_mes = hoja.strip().upper()[:3]
            if prefijo_mes not in MAPA_MESES:
                continue

            ws = wb[hoja]
            fila = FILA_INICIO_DEFECTOS_DESTINO
            vacias = 0

            while vacias < 3:
                defecto = ws.cell(row=fila, column=COL_INICIO_DEFECTOS_DESTINO).value
                costo = ws.cell(row=fila, column=COL_INICIO_DEFECTOS_DESTINO + 1).value
                eventos = ws.cell(row=fila, column=COL_INICIO_DEFECTOS_DESTINO + 2).value

                if defecto is None or str(defecto).strip() == "":
                    vacias += 1
                    fila += 1
                    continue

                vacias = 0
                texto_defecto = str(defecto).strip()

                if texto_defecto.lower() in ("defectos", "defecto") or "totales" in texto_defecto.lower():
                    fila += 1
                    continue

                try:
                    costo_num = float(str(costo).replace("$", "").replace(",", "")) if costo is not None else 0.0
                except (ValueError, TypeError):
                    costo_num = 0.0

                try:
                    eventos_num = int(float(str(eventos).replace(",", ""))) if eventos is not None else 0
                except (ValueError, TypeError):
                    eventos_num = 0

                registros.append({
                    "Mes": hoja.strip(),
                    "OrdenMes": MAPA_MESES[prefijo_mes],
                    "Defecto": texto_defecto,
                    "Costo": costo_num,
                    "Eventos": eventos_num
                })
                fila += 1

        wb.close()
    except Exception as e:
        st.error(f"Error al leer datos de defectos: {e}")

    return pd.DataFrame(registros)

def mostrar_pagina():
    # Carga perezosa de librerías gráficas pesadas
    import altair as alt
    from st_aggrid import AgGrid, GridOptionsBuilder
    from st_aggrid.shared import JsCode

    st.title("🗑️ Defectos de Impresión")
    st.caption("Desglose operativo por causa de defecto, impacto económico y frecuencia de eventos")

    archivos = listar_archivos_defectos()
    if not archivos:
        st.warning("No se encontraron archivos de resumen en la carpeta de Merma.")
        return

    # ─── FILTROS SUPERIORES (AÑO Y MES) ───
    col_anio, col_mes, col_vista = st.columns([1, 1.5, 1.5])
    with col_anio:
        anio_sel = st.selectbox("📅 Año", list(archivos.keys()), key="def_anio")

    ruta_sel = archivos[anio_sel]
    mtime = os.path.getmtime(ruta_sel)
    df = cargar_datos_defectos(ruta_sel, mtime)

    if df.empty:
        st.info(f"Aún no hay datos de Defectos de Impresión cargados para el año {anio_sel}.")
        return

    meses_disponibles = (
        df[["Mes", "OrdenMes"]]
        .drop_duplicates()
        .sort_values("OrdenMes")["Mes"]
        .tolist()
    )
    opciones_mes = ["Todos (Acumulado Anual)"] + meses_disponibles

    if st.session_state.get("forzar_ultimo_mes", False) or "def_mes" not in st.session_state:
        st.session_state["def_mes"] = meses_disponibles[-1]
        st.session_state["forzar_ultimo_mes"] = False

    if st.session_state["def_mes"] not in opciones_mes:
        st.session_state["def_mes"] = meses_disponibles[-1]

    with col_mes:
        mes_sel = st.selectbox("🗓️ Periodo / Mes", opciones_mes, key="def_mes")

    with col_vista:
        top_n = st.selectbox("📊 Mostrar en gráfica", ["Top 10 Defectos", "Top 15 Defectos", "Todos"], key="def_top")

    # Filtrar dataframe según periodo
    if mes_sel == "Todos (Acumulado Anual)":
        df_filtrado = (
            df.groupby("Defecto", as_index=False)
            .agg({"Costo": "sum", "Eventos": "sum"})
        )
        etiqueta_periodo = f"Acumulado {anio_sel}"
    else:
        df_filtrado = df[df["Mes"] == mes_sel][["Defecto", "Costo", "Eventos"]].copy()
        etiqueta_periodo = f"{mes_sel}"

    df_filtrado = df_filtrado.sort_values("Costo", ascending=False).reset_index(drop=True)

    # ─── TARJETAS KPI SUPERIORES ───
    total_costo = df_filtrado["Costo"].sum()
    total_eventos = int(df_filtrado["Eventos"].sum())
    defecto_top = df_filtrado.iloc[0]["Defecto"] if not df_filtrado.empty else "—"
    pct_top = (df_filtrado.iloc[0]["Costo"] / total_costo * 100) if total_costo > 0 else 0.0

    k1, k2, k3 = st.columns(3)
    with k1:
        st.metric(
            label=f"💰 Costo Total Defectos ({etiqueta_periodo})",
            value=f"${total_costo:,.2f}"
        )
    with k2:
        st.metric(
            label=f"🔢 Total de Eventos ({etiqueta_periodo})",
            value=f"{total_eventos:,}"
        )
    with k3:
        st.metric(
            label="⚠️ Principal Causa de Defecto",
            value=defecto_top,
            delta=f"{pct_top:.1f}% del costo total",
            delta_color="inverse"
        )

    st.divider()

    # ─── GRÁFICA PRINCIPAL: PARETO / RANKING DE DEFECTOS POR COSTO ───
    df_graf = df_filtrado.copy()
    if top_n == "Top 10 Defectos":
        df_graf = df_graf.head(10)
    elif top_n == "Top 15 Defectos":
        df_graf = df_graf.head(15)

    st.subheader(f"📊 Ranking de Defectos por Costo — {etiqueta_periodo}")

    barras = (
        alt.Chart(df_graf)
        .mark_bar(cornerRadiusTopRight=5, cornerRadiusBottomRight=5)
        .encode(
            x=alt.X("Costo:Q", title="Costo ($ MXN)", axis=alt.Axis(format="$,.0f")),
            y=alt.Y("Defecto:N", sort="-x", title="Tipo de Defecto"),
            color=alt.Color(
                "Costo:Q",
                scale=alt.Scale(scheme="blues"),
                legend=None
            ),
            tooltip=[
                alt.Tooltip("Defecto:N", title="Defecto"),
                alt.Tooltip("Costo:Q", title="Costo ($)", format="$,.2f"),
                alt.Tooltip("Eventos:Q", title="Eventos", format=",d")
            ]
        )
        .properties(height=max(320, len(df_graf) * 32))
    )

    etiquetas = barras.mark_text(
        align="left",
        baseline="middle",
        dx=6,
        color="#1E293B",
        fontSize=12,
        fontWeight="bold"
    ).encode(
        text=alt.Text("Costo:Q", format="$,.0f")
    )

    st.altair_chart(barras + etiquetas, use_container_width=True)

    # ─── GRÁFICA SECUNDARIA: TENDENCIA MENSUAL DEL AÑO ───
    st.subheader(f"📈 Evolución Mensual de Defectos ({anio_sel})")
    df_mensual = (
        df.groupby(["Mes", "OrdenMes"], as_index=False)
        .agg({"Costo": "sum", "Eventos": "sum"})
        .sort_values("OrdenMes")
    )
    orden_cronologico = df_mensual["Mes"].tolist()

    col_g1, col_g2 = st.columns(2)
    with col_g1:
        chart_costo_mes = (
            alt.Chart(df_mensual)
            .mark_bar(color="#2C4D75", cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
            .encode(
                x=alt.X("Mes:N", sort=orden_cronologico, title="Mes"),
                y=alt.Y("Costo:Q", title="Costo ($)", axis=alt.Axis(format="$,.0f")),
                tooltip=[
                    alt.Tooltip("Mes:N"),
                    alt.Tooltip("Costo:Q", title="Costo ($)", format="$,.2f"),
                    alt.Tooltip("Eventos:Q", title="Eventos", format=",d")
                ]
            )
            .properties(title="Costo Mensual por Defectos ($)", height=280)
        )
        st.altair_chart(chart_costo_mes, use_container_width=True)

    with col_g2:
        chart_eventos_mes = (
            alt.Chart(df_mensual)
            .mark_line(point=alt.OverlayMarkDef(size=70, color="#E67E22"), color="#E67E22", strokeWidth=3)
            .encode(
                x=alt.X("Mes:N", sort=orden_cronologico, title="Mes"),
                y=alt.Y("Eventos:Q", title="Cantidad de Eventos"),
                tooltip=[
                    alt.Tooltip("Mes:N"),
                    alt.Tooltip("Eventos:Q", title="Eventos", format=",d"),
                    alt.Tooltip("Costo:Q", title="Costo ($)", format="$,.2f")
                ]
            )
            .properties(title="Frecuencia Mensual de Eventos", height=280)
        )
        st.altair_chart(chart_eventos_mes, use_container_width=True)

    # ─── TABLA DETALLADA INTERACTIVA (AGGRID) ───
    st.subheader(f"📋 Detalle de Defectos — {etiqueta_periodo}")

    df_tabla = df_filtrado.copy()
    df_tabla["% Participación"] = (
        (df_tabla["Costo"] / total_costo * 100).round(2) if total_costo > 0 else 0.0
    )

    gb = GridOptionsBuilder.from_dataframe(df_tabla)
    gb.configure_default_column(filter=True, sortable=True, resizable=True)
    gb.configure_column("Defecto", headerName="Tipo de Defecto", flex=2)
    gb.configure_column(
        "Costo",
        headerName="Costo ($)",
        flex=1,
        type=["numericColumn"],
        valueFormatter=JsCode("function(params) { return '$' + Number(params.value).toLocaleString('en-US', {minimumFractionDigits: 2, maximumFractionDigits: 2}); }")
    )
    gb.configure_column(
        "Eventos",
        headerName="Eventos",
        flex=1,
        type=["numericColumn"],
        valueFormatter=JsCode("function(params) { return Number(params.value).toLocaleString('en-US'); }")
    )
    gb.configure_column(
        "% Participación",
        headerName="% del Costo",
        flex=1,
        type=["numericColumn"],
        valueFormatter=JsCode("function(params) { return Number(params.value).toFixed(1) + '%'; }")
    )

    AgGrid(
        df_tabla,
        gridOptions=gb.build(),
        height=360,
        fit_columns_on_grid_load=True,
        allow_unsafe_jscode=True,
        theme="alpine"
    )
