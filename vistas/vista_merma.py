"""
Página del indicador de Merma
✅ Hover azul más intenso y resaltante
✅ Menús de filtrado en español
✅ Datos centrados
✅ Columnas bloqueadas y responsivas
✅ Lupa funcional 🔍
✅ Selector de año integrado en el título sin bordes ni fondo
"""
import streamlit as st
import pandas as pd
import openpyxl
import os
import sys
import re

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import CARPETA_MERMA, PATRON_ARCHIVO_MERMA


@st.cache_data(ttl=60)
def cargar_resumen_merma(ruta_archivo):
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
    if not os.path.exists(CARPETA_MERMA):
        return []
    archivos = [
        archivo for archivo in os.listdir(CARPETA_MERMA)
        if archivo.lower().startswith(PATRON_ARCHIVO_MERMA) and archivo.lower().endswith(".xlsx")
    ]
    return sorted(archivos, reverse=True)


def formatear_opcion(nombre_archivo):
    match = re.search(r'(20\d{2})', nombre_archivo)
    return f"{match.group(1)}" if match else nombre_archivo


def mostrar_pagina():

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

    st.divider()
    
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

    # ─── ESTADO PARA ALTERNAR EL ARCHIVO AL HACER CLIC ───
    if "idx_archivo_merma" not in st.session_state or st.session_state.idx_archivo_merma >= len(archivos):
        st.session_state.idx_archivo_merma = 0

    archivo_sel = archivos[st.session_state.idx_archivo_merma]
    etiqueta_anio = formatear_opcion(archivo_sel)

    # ─── CSS EXCLUSIVO PARA INTEGRAR EL SELECTOR EN EL TÍTULO ───
    st.markdown("""
        <style>
        div[data-testid="stHorizontalBlock"]:has(button[kind="secondary"]) {
            display: flex !important;
            flex-direction: row !important;
            align-items: left !important;
            justify-content: flex-start !important;
            gap: 0px !important;
            margin-bottom: 12px !important;
        }
        div[data-testid="stHorizontalBlock"]:has(button[kind="secondary"]) > div {
            width: auto !important;
            flex: 0 0 auto !important;
            min-width: auto !important;
            padding-right: -2px !important;
        }
        button[kind="secondary"] {
            background: transparent !important;
            background-color: transparent !important;
            border: none !important;
            box-shadow: none !important;
            padding: 0 !important;
            margin: 0 !important;
            min-height: 0 !important;
            height: auto !important;
        }
        button[kind="secondary"]:hover,
        button[kind="secondary"]:focus,
        button[kind="secondary"]:active {
            background: transparent !important;
            border: none !important;
            box-shadow: none !important;
        }
        button[kind="secondary"] p {
            font-size: 1.45rem !important;
            font-weight: 600 !important;
            line-height: 1.2 !important;
            color: #3b5998 !important;
            margin: 0 !important;
            padding: 0 !important;
        }
        button[kind="secondary"]:hover p {
            opacity: 0.75 !important;
        }
        </style>
    """, unsafe_allow_html=True)

    # ─── ENCABEZADO EN UNA MISMA LÍNEA ───
    col_titulo, col_anio = st.columns([1, 4])
    
    with col_titulo:
        st.markdown("""
            <h3 style="margin: 0; padding: 0; font-size: 1.45rem; font-weight: 600; line-height: 1.2; color: #1e293b; white-space: nowrap;">
                📊 Resumen General:
            </h3>
        """, unsafe_allow_html=True)
        
    with col_anio:
        if st.button(etiqueta_anio, help="Haz clic para cambiar de año", type="secondary"):
            st.session_state.idx_archivo_merma = (st.session_state.idx_archivo_merma + 1) % len(archivos)
            st.rerun()

    # ─── CARGAR DATOS DEL ARCHIVO SELECCIONADO ───
    ruta_archivo = os.path.join(CARPETA_MERMA, archivo_sel)
    df = cargar_resumen_merma(ruta_archivo)

    # ─── TARJETAS DE RESUMEN GENERAL ───
    if not df.empty:
        total_eventos = pd.to_numeric(df["Eventos"], errors="coerce").sum()
        total_desperdicio = pd.to_numeric(df["$ Desperdicio"], errors="coerce").sum()
        total_costo = pd.to_numeric(df["Costo Directo"], errors="coerce").sum()
        prom_pct = pd.to_numeric(df["%"], errors="coerce").mean()
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Eventos", f"{int(total_eventos):,}")
        with col2:
            st.metric("$ Desperdicio", f"${total_desperdicio:,.0f}")
        with col3:
            st.metric("Costo Directo", f"${total_costo:,.0f}")
        with col4:
            st.metric("Promedio %", f"{prom_pct * 100:.1f}%")
    else:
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

    # ─── GRÁFICA 3D: % DE MERMA POR SUPERVISOR (MES INTERACTIVO) ───
    if not df.empty:
        import altair as alt
        import unicodedata

        def quitar_acentos(texto):
            return "".join(
                c for c in unicodedata.normalize("NFD", str(texto).lower())
                if unicodedata.category(c) != "Mn"
            )

        mapa_meses = {
            "ene": 1, "feb": 2, "mar": 3, "abr": 4, "may": 5, "jun": 6,
            "jul": 7, "ago": 8, "sep": 9, "oct": 10, "nov": 11, "dic": 12
        }

        def clave_cron_mes(m):
            txt = str(m).strip().lower()
            num = mapa_meses.get(txt[:3], 99)
            m_anio = re.search(r'(\d{2,4})', txt)
            return (int(m_anio.group(1)) if m_anio else 0, num)

        df_mes_act = df.copy()
        df_mes_act["Mes"] = df_mes_act["Mes"].astype(str).str.strip()
        df_mes_act["Supervisor"] = df_mes_act["Supervisor"].astype(str).str.strip()
        df_mes_act["SupNorm"] = df_mes_act["Supervisor"].apply(quitar_acentos)
        df_mes_act["$ Desperdicio"] = pd.to_numeric(df_mes_act["$ Desperdicio"], errors="coerce").fillna(0)
        df_mes_act["Costo Directo"] = pd.to_numeric(df_mes_act["Costo Directo"], errors="coerce").fillna(0)

        meses_ord = sorted(df_mes_act["Mes"].dropna().unique(), key=clave_cron_mes)

        # Reinicia al último mes si cambia el archivo/año seleccionado
        if st.session_state.get("archivo_mes_3d_ref") != archivo_sel:
            st.session_state["archivo_mes_3d_ref"] = archivo_sel
            st.session_state["idx_mes_3d"] = len(meses_ord) - 1

        if "idx_mes_3d" not in st.session_state or st.session_state["idx_mes_3d"] >= len(meses_ord):
            st.session_state["idx_mes_3d"] = len(meses_ord) - 1

        mes_sel = meses_ord[st.session_state["idx_mes_3d"]]
        df_ultimo = df_mes_act[df_mes_act["Mes"] == mes_sel]

        # ─── ENCABEZADO INTERACTIVO DEL MES EN UNA MISMA LÍNEA ───
        col_tit_3d, col_mes_3d = st.columns([1, 4])
        with col_tit_3d:
            st.markdown("""
                <h3 style="margin: 0; padding: 0; font-size: 1.45rem; font-weight: 600; line-height: 1.2; color: #1e293b; white-space: nowrap;">
                    ⚠️ % de Merma por Supervisor:
                </h3>
            """, unsafe_allow_html=True)

        with col_mes_3d:
            if st.button(mes_sel, key="btn_cambiar_mes_3d", help="Haz clic para cambiar de mes", type="secondary"):
                st.session_state["idx_mes_3d"] = (st.session_state["idx_mes_3d"] + 1) % len(meses_ord)
                st.rerun()

        # Configuración fija en el orden y colores solicitados
        supervisores_cfg = [
            {"clave": "jose luis", "etiqueta": "José Luis (A)", "frente": "#2e9e5b", "lado": "#1e6e3e", "tope": "#52c47f"},
            {"clave": "osbaldo",   "etiqueta": "Osbaldo (B)",   "frente": "#7f8c8d", "lado": "#566162", "tope": "#a3b0b1"},
            {"clave": "polo",      "etiqueta": "Polo (C)",      "frente": "#1e6bcb", "lado": "#13478a", "tope": "#4c94eb"},
        ]

        filas_3d = []
        for idx, cfg in enumerate(supervisores_cfg):
            sub = df_ultimo[df_ultimo["SupNorm"].str.contains(cfg["clave"], na=False)]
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

        # 1. Cara lateral 3D
        cara_lateral = base.mark_bar(
            width=68,
            dx=10,
            dy=-6,
            cornerRadiusTopRight=4
        ).encode(
            y=alt.Y("Porcentaje:Q", scale=alt.Scale(domain=[0, max_y]), title="% Merma"),
            color=alt.Color("ColorLado:N", scale=None)
        )

        # 2. Cara frontal principal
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

        # 3. Bisel superior iluminado
        bisel_superior = base.mark_tick(
            width=68,
            thickness=5,
            dy=-2
        ).encode(
            y=alt.Y("Porcentaje:Q", scale=alt.Scale(domain=[0, max_y])),
            color=alt.Color("ColorTope:N", scale=None)
        )

        # 4. Etiqueta numérica flotando encima de cada barra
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


    st.subheader("📋 Datos Mensuales por Supervisor")
    
    if df.empty:
        st.info("📭 Sin datos para mostrar")
        return
    
    # ─── PREPARAR DATOS ───
    df_display = df.copy()
    df_display["$ Desperdicio"] = pd.to_numeric(df_display["$ Desperdicio"], errors="coerce")
    df_display["Costo Directo"] = pd.to_numeric(df_display["Costo Directo"], errors="coerce")
    df_display["%"] = pd.to_numeric(df_display["%"], errors="coerce") * 100
    # ─── CONFIGURAR AGRID ───
    gb = GridOptionsBuilder.from_dataframe(df_display)
    
    # Columnas centradas, sin redimensionamiento, ancho automático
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
    
    # Íconos y bloqueo de redimensionamiento
    grid_options["icons"] = {
        "filter": "🔍",
        "filterActive": "🔍"
    }
    grid_options["suppressColumnResize"] = True

        # ─── AJUSTE AUTOMÁTICO AL CONTRAER/EXPANDIR LA BARRA LATERAL ───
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
    
    # ✅ TRADUCCIÓN DEL MENÚ DE FILTROS AL ESPAÑOL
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
    
    # ─── ESTILO: Hover MUCHO más intenso ───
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
    
    # ─── RENDERIZAR ───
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
    
    # ─── GRÁFICOS ───
    import altair as alt

    st.subheader("📈 Desglose Anual")

    mapa_meses = {
        "ene": 1, "feb": 2, "mar": 3, "abr": 4, "may": 5, "jun": 6,
        "jul": 7, "ago": 8, "sep": 9, "oct": 10, "nov": 11, "dic": 12
    }

    def clave_cronologica(mes_str):
        texto = str(mes_str).strip().lower()
        abrev = texto[:3]
        num_mes = mapa_meses.get(abrev, 99)
        match_anio = re.search(r'(\d{2,4})', texto)
        anio = int(match_anio.group(1)) if match_anio else 0
        return (anio, num_mes)

    # Preparar datos numéricos limpios
    df_graf = df.copy()
    df_graf["Mes"] = df_graf["Mes"].astype(str).str.strip()
    df_graf["$ Desperdicio"] = pd.to_numeric(df_graf["$ Desperdicio"], errors="coerce").fillna(0)
    df_graf["Costo Directo"] = pd.to_numeric(df_graf["Costo Directo"], errors="coerce").fillna(0)

    orden_meses = sorted(df_graf["Mes"].dropna().unique(), key=clave_cronologica)

    # Agrupar sumas mensuales para las 3 gráficas
    df_mensual = (
        df_graf.groupby("Mes", as_index=False)[["$ Desperdicio", "Costo Directo"]]
        .sum()
    )
    # Cálculo ponderado: Suma($ Desperdicio) / Suma(Costo Directo)
    df_mensual["% Merma"] = df_mensual.apply(
        lambda row: (row["$ Desperdicio"] / row["Costo Directo"]) if row["Costo Directo"] != 0 else 0,
        axis=1
    )

    # ─── 1. GRÁFICA SUPERIOR: PROMEDIO MENSUAL DE MERMA (%) ───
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

    # ─── 2. GRÁFICAS INFERIORES: DESPERDICIO Y COSTO DIRECTO ───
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
