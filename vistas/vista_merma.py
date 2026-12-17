import streamlit as st
import pandas as pd
import openpyxl
import os
import sys
import re
import unicodedata

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import CARPETA_MERMA, PATRON_ARCHIVO_MERMA


@st.cache_data(ttl=60)
def cargar_resumen_merma(ruta_archivo, marca_tiempo=None):
    datos_completos = []
    try:
        wb = openpyxl.load_workbook(ruta_archivo, data_only=True)
        for nombre_hoja in wb.sheetnames:
            hoja = wb[nombre_hoja]
            for fila in range(3, hoja.max_row + 1):
                supervisor = hoja.cell(row=fila, column=1).value
                desperdicio = hoja.cell(row=fila, column=2).value
                eventos = hoja.cell(row=fila, column=3).value
                porcentaje = hoja.cell(row=fila, column=4).value
                costo = hoja.cell(row=fila, column=5).value
                if supervisor or eventos:
                    datos_completos.append({
                        "Mes": str(nombre_hoja).strip(),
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
    if not os.path.exists(CARPETA_MERMA):
        return []
    archivos = [
        archivo for archivo in os.listdir(CARPETA_MERMA)
        if not archivo.startswith("~$")
        and archivo.lower().startswith(PATRON_ARCHIVO_MERMA)
        and archivo.lower().endswith(".xlsx")
    ]
    return sorted(archivos, reverse=True)


def formatear_opcion(nombre_archivo):
    match = re.search(r'(20\d{2})', nombre_archivo)
    return f"{match.group(1)}" if match else nombre_archivo


def mostrar_pagina():
    import altair as alt
    from st_aggrid import AgGrid, GridOptionsBuilder
    from st_aggrid.shared import JsCode

    """ Estilos de vista de indicador de merma """
    st.markdown("""
        <style>
        /* Compactar margen superior */
        .block-container {
            padding-top: 1rem !important;
        }

        /* Animación exclusiva para la caída de los números en Resumen General */
        @keyframes caidaNumerosMerma {
            0% {
                opacity: 0;
                transform: translateY(-20px);
            }
            100% {
                opacity: 1;
                transform: translateY(0);
            }
        }

        /* Aplica la caída en cascada solo al número dentro de cada tarjeta KPI */
        div[data-testid="stHorizontalBlock"]:has(div[data-testid="stMetricValue"]) > div:nth-child(1) div[data-testid="stMetricValue"] {
            animation: caidaNumerosMerma 0.45s cubic-bezier(0.22, 1, 0.36, 1) 0.05s both;
        }
        div[data-testid="stHorizontalBlock"]:has(div[data-testid="stMetricValue"]) > div:nth-child(2) div[data-testid="stMetricValue"] {
            animation: caidaNumerosMerma 0.45s cubic-bezier(0.22, 1, 0.36, 1) 0.14s both;
        }
        div[data-testid="stHorizontalBlock"]:has(div[data-testid="stMetricValue"]) > div:nth-child(3) div[data-testid="stMetricValue"] {
            animation: caidaNumerosMerma 0.45s cubic-bezier(0.22, 1, 0.36, 1) 0.23s both;
        }
        div[data-testid="stHorizontalBlock"]:has(div[data-testid="stMetricValue"]) > div:nth-child(4) div[data-testid="stMetricValue"] {
            animation: caidaNumerosMerma 0.45s cubic-bezier(0.22, 1, 0.36, 1) 0.32s both;
        }
        </style>
    """, unsafe_allow_html=True)

    st.title("📉 Datos de Merma")

    archivos = listar_archivos_resumen()

    if not archivos:
        st.subheader("📊 Resumen General")
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Eventos", "-")
        with col2:
            st.metric("$ Desperdicio", "-")
        with col3:
            st.metric("Costo Directo", "-")
        with col4:
            st.metric("Promedio %", "-")
        st.divider()
        st.warning("⚠️ No se encontraron archivos de resumen")
        st.info(f"Buscando en: {CARPETA_MERMA}")
        return

    # ─── MAPA DE ARCHIVOS POR AÑO Y SELECTORES SUPERIORES ───
    mapa_archivos = {formatear_opcion(a): a for a in archivos}
    anios_disponibles = list(mapa_archivos.keys())

    col_anio, col_mes = st.columns([1.5, 1.5])
    with col_anio:
        anio_sel = st.selectbox("📅 Año", anios_disponibles, key="merma_anio")

    archivo_sel = mapa_archivos[anio_sel]
    ruta_archivo = os.path.join(CARPETA_MERMA, archivo_sel)
    mtime = os.path.getmtime(ruta_archivo)
    df = cargar_resumen_merma(ruta_archivo, mtime)

    if df.empty:
        st.divider()
        st.info("📭 Sin datos para mostrar en este año")
        return

    mapa_meses = {
        "ene": 1, "feb": 2, "mar": 3, "abr": 4, "may": 5, "jun": 6,
        "jul": 7, "ago": 8, "sep": 9, "oct": 10, "nov": 11, "dic": 12
    }

    def clave_cronologica(mes_str):
        texto = str(mes_str).strip().lower()
        num_mes = mapa_meses.get(texto[:3], 99)
        match_anio = re.search(r'(\d{2,4})', texto)
        anio = int(match_anio.group(1)) if match_anio else 0
        return (anio, num_mes)

    meses_ord = sorted(df["Mes"].dropna().unique(), key=clave_cronologica)
    opciones_mes = ["Todos (Acumulado Anual)"] + meses_ord

    # Reinicia al último mes disponible si cambió el año o al entrar a la vista
    if (
        st.session_state.get("merma_anio_ref") != anio_sel
        or st.session_state.get("forzar_ultimo_mes", False)
        or "merma_mes" not in st.session_state
    ):
        st.session_state["merma_anio_ref"] = anio_sel
        st.session_state["merma_mes"] = meses_ord[-1]
        st.session_state["forzar_ultimo_mes"] = False

    if st.session_state["merma_mes"] not in opciones_mes:
        st.session_state["merma_mes"] = meses_ord[-1]

    with col_mes:
        mes_sel = st.selectbox("🗓️ Periodo / Mes", opciones_mes, key="merma_mes")

    # Filtrado dinámico del DataFrame según el periodo seleccionado
    if mes_sel == "Todos (Acumulado Anual)":
        df_periodo = df.copy()
        etiqueta_periodo = f"Acumulado {anio_sel}"
    else:
        df_periodo = df[df["Mes"] == mes_sel].copy()
        etiqueta_periodo = mes_sel

    st.divider()

    # ─── ENCABEZADO Y TARJETAS DE RESUMEN GENERAL ───
    st.subheader(f"📊 Resumen General — {etiqueta_periodo}")

    total_eventos = pd.to_numeric(df_periodo["Eventos"], errors="coerce").sum()
    total_desperdicio = pd.to_numeric(df_periodo["$ Desperdicio"], errors="coerce").sum()
    total_costo = pd.to_numeric(df_periodo["Costo Directo"], errors="coerce").sum()
    prom_pct = pd.to_numeric(df_periodo["%"], errors="coerce").mean()

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Eventos", f"{int(total_eventos):,}")
    with col2:
        st.metric("$ Desperdicio", f"${total_desperdicio:,.0f}")
    with col3:
        st.metric("Costo Directo", f"${total_costo:,.0f}")
    with col4:
        st.metric("Promedio %", f"{prom_pct * 100:.1f}%")

    st.divider()
    # ─── GRÁFICA 3D: % DE MERMA POR SUPERVISOR (SINCRONIZADA CON EL PERIODO) ───
    def quitar_acentos(texto):
        return "".join(
            c for c in unicodedata.normalize("NFD", str(texto).lower())
            if unicodedata.category(c) != "Mn"
        )

    df_sup_act = df_periodo.copy()
    df_sup_act["Supervisor"] = df_sup_act["Supervisor"].astype(str).str.strip()
    df_sup_act["SupNorm"] = df_sup_act["Supervisor"].apply(quitar_acentos)
    df_sup_act["$ Desperdicio"] = pd.to_numeric(df_sup_act["$ Desperdicio"], errors="coerce").fillna(0)
    df_sup_act["Costo Directo"] = pd.to_numeric(df_sup_act["Costo Directo"], errors="coerce").fillna(0)

    st.subheader(f"⚠️ % de Merma por Supervisor — {etiqueta_periodo}")

    supervisores_cfg = [
        {"clave": "jose luis", "etiqueta": "José Luis (A)", "frente": "#2e9e5b", "lado": "#1e6e3e", "tope": "#52c47f"},
        {"clave": "osbaldo",   "etiqueta": "Osbaldo (B)",   "frente": "#7f8c8d", "lado": "#566162", "tope": "#a3b0b1"},
        {"clave": "polo",      "etiqueta": "Polo (C)",      "frente": "#1e6bcb", "lado": "#13478a", "tope": "#4c94eb"},
    ]

    filas_3d = []
    for idx, cfg in enumerate(supervisores_cfg):
        sub = df_sup_act[df_sup_act["SupNorm"].str.contains(cfg["clave"], na=False)]
        desp = sub["$ Desperdicio"].sum()
        costo = sub["Costo Directo"].sum()
        pct = (desp / costo * 100) if costo > 0 else 0.0
        filas_3d.append({
            "Orden": idx,
            "Supervisor": cfg["etiqueta"],
            "Porcentaje": pct,
            "EtiquetaPct": f"{pct:.1f}%",
            "Desperdicio": desp,
            "CostoDirecto": costo,
            "ColorFrente": cfg["frente"],
            "ColorLado": cfg["lado"],
            "ColorTope": cfg["tope"]
        })

    df_3d = pd.DataFrame(filas_3d)
    orden_etiquetas = [c["etiqueta"] for c in supervisores_cfg]
    max_y = max(df_3d["Porcentaje"].max() * 1.25, 1.0)

    base = alt.Chart(df_3d).encode(
        x=alt.X("Supervisor:N", sort=orden_etiquetas, title=None, axis=alt.Axis(labelAngle=0, labelFontSize=13, labelFontWeight="bold"))
    )

    cara_lateral = base.mark_bar(
        width=68,
        dx=10,
        dy=-6,
        cornerRadiusTopRight=4
    ).encode(
        y=alt.Y("Porcentaje:Q", scale=alt.Scale(domain=[0, max_y]), title="% Merma"),
        color=alt.Color("ColorLado:N", scale=None)
    )

    cara_frontal = base.mark_bar(
        width=68,
        cornerRadiusTopLeft=3,
        cornerRadiusTopRight=3
    ).encode(
        y=alt.Y("Porcentaje:Q", scale=alt.Scale(domain=[0, max_y])),
        color=alt.Color("ColorFrente:N", scale=None),
        tooltip=[
            alt.Tooltip("Supervisor:N", title="Supervisor"),
            alt.Tooltip("Porcentaje:Q", title="% Merma", format=".2f"),
            alt.Tooltip("Desperdicio:Q", title="$ Desperdicio", format="$,.0f"),
            alt.Tooltip("CostoDirecto:Q", title="Costo Directo", format="$,.0f")
        ]
    )

    bisel_superior = base.mark_tick(
        width=68,
        thickness=5,
        dy=-2
    ).encode(
        y=alt.Y("Porcentaje:Q", scale=alt.Scale(domain=[0, max_y])),
        color=alt.Color("ColorTope:N", scale=None)
    )

    etiquetas_valor = base.mark_text(
        dy=-16,
        dx=4,
        fontSize=14,
        fontWeight="bold",
        color="#1e293b"
    ).encode(
        y=alt.Y("Porcentaje:Q", scale=alt.Scale(domain=[0, max_y])),
        text="EtiquetaPct:N"
    )

    chart_3d = (cara_lateral + cara_frontal + bisel_superior + etiquetas_valor).properties(height=310)
    st.altair_chart(chart_3d, use_container_width=True)

    st.divider()

    # ─── TABLA AGGRID (FILTRADA POR EL PERIODO SELECCIONADO) ───
    st.subheader(f"📋 Datos por Supervisor — {etiqueta_periodo}")

    df_display = df_periodo.copy()
    df_display["$ Desperdicio"] = pd.to_numeric(df_display["$ Desperdicio"], errors="coerce")
    df_display["Costo Directo"] = pd.to_numeric(df_display["Costo Directo"], errors="coerce")
    df_display["%"] = pd.to_numeric(df_display["%"], errors="coerce") * 100

    gb = GridOptionsBuilder.from_dataframe(df_display)

    gb.configure_column("Mes", filter=True, sortable=True, resizable=False, flex=1, cellStyle={"textAlign": "center"})
    gb.configure_column("Supervisor", filter=True, sortable=True, resizable=False, flex=2, cellStyle={"textAlign": "center"})
    gb.configure_column(
        "$ Desperdicio", filter=True, sortable=True, resizable=False, flex=1, cellStyle={"textAlign": "center"},
        valueFormatter=JsCode("""
            function(p) { return p.value == null ? '' : new Intl.NumberFormat('es-MX', { style: 'currency', currency: 'MXN', maximumFractionDigits: 0 }).format(p.value); }
        """)
    )
    gb.configure_column("Eventos", filter=True, sortable=True, resizable=False, flex=1, cellStyle={"textAlign": "center"})
    gb.configure_column(
        "%", filter=True, sortable=True, resizable=False, flex=1, cellStyle={"textAlign": "center"},
        valueFormatter=JsCode("""
            function(p) { return p.value == null ? '' : p.value.toFixed(1) + '%'; }
        """)
    )
    gb.configure_column(
        "Costo Directo", filter=True, sortable=True, resizable=False, flex=1, cellStyle={"textAlign": "center"},
        valueFormatter=JsCode("""
            function(p) { return p.value == null ? '' : new Intl.NumberFormat('es-MX', { style: 'currency', currency: 'MXN', maximumFractionDigits: 0 }).format(p.value); }
        """)
    )
    grid_options = gb.build()

    grid_options["icons"] = {
        "filter": "🔍",
        "filterActive": "🔍"
    }
    grid_options["suppressColumnResize"] = True

    grid_options["onGridSizeChanged"] = JsCode("""
        function(params) {
            params.api.sizeColumnsToFit();
        }
    """)
    grid_options["onFirstDataRendered"] = JsCode("""
        function(params) {
            params.api.sizeColumnsToFit();
        }
    """)

    grid_options["localeText"] = {
        "equals": "Igual a",
        "notEqual": "Distinto de",
        "lessThan": "Menor que",
        "greaterThan": "Mayor que",
        "lessThanOrEqual": "Menor o igual que",
        "greaterThanOrEqual": "Mayor o igual que",
        "contains": "Contiene",
        "notContains": "No contiene",
        "startsWith": "Comienza con",
        "endsWith": "Termina con",
        "andCondition": "Y",
        "orCondition": "O",
        "applyFilter": "Aplicar filtro",
        "resetFilter": "Restablecer",
        "filterOoo": "Buscar...",
        "noMatches": "Sin coincidencias",
        "selectAll": "Seleccionar todo",
        "searchOoo": "Buscar...",
        "loadingOoo": "Cargando...",
        "blanks": "Valores vacíos",
        "filter": "Filtrar",
        "columns": "Columnas",
        "pinColumn": "Anclar columna",
        "autosizeThisColumn": "Ajustar esta columna",
        "autosizeAllColumns": "Ajustar todas las columnas",
        "resetColumns": "Restablecer columnas",
        "pinLeft": "Anclar a la izquierda",
        "pinRight": "Anclar a la derecha",
        "unpin": "Desanclar",
        "group": "Agrupar por esta columna",
        "rowGroupColumns": "Columnas de agrupación",
        "pivot": "Pivotar por esta columna",
        "valueColumns": "Columnas de valores",
        "pivotMode": "Modo de pivote",
        "addGroupColumns": "Añadir columnas de agrupación",
        "addValueColumns": "Añadir columnas de valores",
        "addPivotColumns": "Añadir columnas de pivote",
        "removeGroupColumns": "Eliminar columnas de agrupación",
        "removeValueColumns": "Eliminar columnas de valores",
        "removePivotColumns": "Eliminar columnas de pivote",
        "toolPanel": "Panel de herramientas",
        "sideBar": "Barra lateral",
        "columnsToolPanel": "Columnas",
        "filtersToolPanel": "Filtros",
        "valueColumnsToolPanel": "Valores",
        "pivotColumnsToolPanel": "Pivotes",
        "groupColumnsToolPanel": "Grupos",
        "rowGroupsToolPanel": "Grupos de filas",
        "totalRows": "Filas totales",
        "grandTotal": "Total general",
        "pivotModePanelTitle": "Modo de pivote",
        "pivotModePanelDescription": "Arrastra columnas aquí para crear informes de pivote",
        "rowGroupColumnsPanelTitle": "Grupos de filas",
        "rowGroupColumnsPanelGroup": "Grupos de filas",
        "pivotColumnsPanelTitle": "Columnas de pivote",
        "pivotColumnsPanelGroup": "Columnas de pivote",
        "valueColumnsPanelTitle": "Valores",
        "valueColumnsPanelGroup": "Valores",
        "groupSelectChildren": "Seleccionar hijos",
        "groupSelectAllChildren": "Seleccionar todos los hijos",
        "groupDesctruct": "Desagrupar",
        "groupDescAll": "Desagrupar todo",
        "rowGroupPanelAddToGroup": "Añadir al grupo",
        "rowGroupPanelRemoveFromGroup": "Quitar del grupo",
        "rowGroupPanelMoveToTop": "Mover al inicio",
        "rowGroupPanelMoveUp": "Subir",
        "rowGroupPanelMoveDown": "Bajar",
        "rowGroupPanelMoveToBottom": "Mover al final",
        "rowGroupPanelPivotMode": "Modo de pivote",
        "expandAll": "Expandir todo",
        "collapseAll": "Contraer todo",
        "toolPanelPivotMode": "Modo de pivote",
        "toolPanelPivotModeSection": "Modo de pivote",
        "toolPanelFields": "Campos",
        "toolPanelFieldsSection": "Campos",
        "toolPanelFilters": "Filtros",
        "toolPanelFiltersSection": "Filtros",
        "toolPanelColumns": "Columnas",
        "toolPanelColumnsSection": "Columnas",
        "toolPanelValues": "Valores",
        "toolPanelValuesSection": "Valores",
        "toolPanelRowGroups": "Grupos de filas",
        "toolPanelRowGroupsSection": "Grupos de filas",
        "panelPivotMode": "Modo de pivote",
        "panelPivotModeDescription": "Activar modo de pivote para crear informes de pivote",
        "panelFields": "Campos",
        "panelFieldsDescription": "Arrastra campos aquí para agregarlos a la tabla",
        "panelFilters": "Filtros",
        "panelFiltersDescription": "Arrastra campos aquí para filtrar datos",
        "panelColumns": "Columnas",
        "panelColumnsDescription": "Arrastra campos aquí para cambiar el orden de las columnas",
        "panelValues": "Valores",
        "panelValuesDescription": "Arrastra campos aquí para calcular valores",
        "panelRowGroups": "Grupos de filas",
        "panelRowGroupsDescription": "Arrastra campos aquí para agrupar filas"
    }

    custom_css = {
        ".ag-header": {"background-color": "#1e6bcb !important"},
        ".ag-header-cell": {"color": "#ffffff !important", "font-weight": "bold", "border-right": "1px solid #cce0f5", "display": "flex !important", "align-items": "center !important", "justify-content": "center !important"},
        ".ag-header-cell-text": {"margin": "0 auto !important"},
        ".ag-header-icon.ag-header-cell-menu-button": {"display": "none !important"},
        ".ag-header-icon.ag-filter-icon": {"order": "2 !important", "margin-left": "8px !important"},
        ".ag-header-cell-resize": {"display": "none !important"},
        ".ag-row:nth-child(even)": {"background-color": "#f0f6fc !important"},
        ".ag-row:nth-child(odd)": {"background-color": "#ffffff !important"},
        ".ag-cell": {"border-bottom": "1px solid #d4e3f5", "color": "#333333"},
        ".ag-row-hover": {"background-color": "#4a90e2 !important", "color": "#ffffff !important"},
        ".ag-row-hover .ag-cell": {"border-bottom-color": "#2e74d4 !important"}
    }

    AgGrid(
        df_display,
        gridOptions=grid_options,
        height=400,
        use_container_width=True,
        allow_unsafe_jscode=True,
        custom_css=custom_css,
        theme="balham",
        enable_enterprise_modules=False,
        fit_columns_on_grid_load=False,
        locale_text=grid_options["localeText"]
    )

    st.divider()

    # ─── GRÁFICOS DE DESGLOSE ANUAL ───
    st.subheader(f"📈 Desglose Anual ({anio_sel})")

    df_graf = df.copy()
    df_graf["$ Desperdicio"] = pd.to_numeric(df_graf["$ Desperdicio"], errors="coerce").fillna(0)
    df_graf["Costo Directo"] = pd.to_numeric(df_graf["Costo Directo"], errors="coerce").fillna(0)

    orden_meses = sorted(df_graf["Mes"].dropna().unique(), key=clave_cronologica)

    df_mensual = (
        df_graf.groupby("Mes", as_index=False)[["$ Desperdicio", "Costo Directo"]]
        .sum()
    )
    df_mensual["% Merma"] = df_mensual.apply(
        lambda row: (row["$ Desperdicio"] / row["Costo Directo"]) if row["Costo Directo"] != 0 else 0,
        axis=1
    )

    st.write("% Merma Mensual (Desperdicio / Costo Directo)")
    chart_pct = (
        alt.Chart(df_mensual)
        .mark_bar(color="#154c96", cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
        .encode(
            x=alt.X("Mes:N", sort=orden_meses, title=None, axis=alt.Axis(labelAngle=-45)),
            y=alt.Y("% Merma:Q", title=None, axis=alt.Axis(format=".1%")),
            tooltip=[
                alt.Tooltip("Mes:N", title="Mes"),
                alt.Tooltip("% Merma:Q", title="% Merma", format=".2%"),
                alt.Tooltip("$ Desperdicio:Q", title="Total Desperdicio", format="$,.0f"),
                alt.Tooltip("Costo Directo:Q", title="Total Costo Directo", format="$,.0f")
            ]
        )
        .properties(height=300)
    )
    st.altair_chart(chart_pct, use_container_width=True)

    col_a, col_b = st.columns(2)
    with col_a:
        st.write("$ Desperdicio por Mes")
        chart_desp = (
            alt.Chart(df_mensual)
            .mark_bar(color="#1e6bcb", cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
            .encode(
                x=alt.X("Mes:N", sort=orden_meses, title=None, axis=alt.Axis(labelAngle=-45)),
                y=alt.Y("$ Desperdicio:Q", title=None, axis=alt.Axis(format="$,.0f")),
                tooltip=[
                    alt.Tooltip("Mes:N", title="Mes"),
                    alt.Tooltip("$ Desperdicio:Q", title="$ Desperdicio", format="$,.0f")
                ]
            )
            .properties(height=320)
        )
        st.altair_chart(chart_desp, use_container_width=True)

    with col_b:
        st.write("Costo Directo por Mes")
        chart_costo = (
            alt.Chart(df_mensual)
            .mark_bar(color="#5a9cf0", cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
            .encode(
                x=alt.X("Mes:N", sort=orden_meses, title=None, axis=alt.Axis(labelAngle=-45)),
                y=alt.Y("Costo Directo:Q", title=None, axis=alt.Axis(format="$,.0f")),
                tooltip=[
                    alt.Tooltip("Mes:N", title="Mes"),
                    alt.Tooltip("Costo Directo:Q", title="Costo Directo", format="$,.0f")
                ]
            )
            .properties(height=320)
        )
        st.altair_chart(chart_costo, use_container_width=True)
