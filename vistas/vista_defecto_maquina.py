"""
Vista: Defecto por Máquina (Subpanel de Merma)
Lee columnas K:O (# MAQUINA, Producto, N. Tintas, Problema Principal, $ Desperdicio) del resumen anual.
"""
import os
import re
import openpyxl
import pandas as pd
import streamlit as st
from config import (
    CARPETA_MERMA,
    PATRON_ARCHIVO_MERMA,
    FILA_INICIO_MAQUINA_DESTINO,
    COL_INICIO_MAQUINA_DESTINO,
)

MAPA_MESES = {
    "ENE": 1, "FEB": 2, "MAR": 3, "ABR": 4, "MAY": 5, "JUN": 6,
    "JUL": 7, "AGO": 8, "SEP": 9, "OCT": 10, "NOV": 11, "DIC": 12
}

def listar_archivos_maquina():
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
def cargar_datos_defecto_maquina(ruta_archivo, marca_tiempo):
    """Lee la tabla K:O (# MAQUINA, Producto, N. Tintas, Problema Principal, $ Desperdicio) de cada hoja."""
    registros = []
    try:
        wb = openpyxl.load_workbook(ruta_archivo, data_only=True)
        for hoja in wb.sheetnames:
            prefijo_mes = hoja.strip().upper()[:3]
            if prefijo_mes not in MAPA_MESES:
                continue

            ws = wb[hoja]
            fila = FILA_INICIO_MAQUINA_DESTINO
            vacias = 0

            while vacias < 3:
                maquina = ws.cell(row=fila, column=COL_INICIO_MAQUINA_DESTINO).value
                producto = ws.cell(row=fila, column=COL_INICIO_MAQUINA_DESTINO + 1).value
                tintas = ws.cell(row=fila, column=COL_INICIO_MAQUINA_DESTINO + 2).value
                problema = ws.cell(row=fila, column=COL_INICIO_MAQUINA_DESTINO + 3).value
                desperdicio = ws.cell(row=fila, column=COL_INICIO_MAQUINA_DESTINO + 4).value

                # Reemplaza el bloque de 'vals = [...]' y 'maq_txt' por esto:
                if maquina is None or str(maquina).strip() == "":
                    vacias += 1
                    fila += 1
                    continue

                vacias = 0
                maq_txt = str(maquina).strip()
                if "dli" in maq_txt.lower():
                    maq_txt = "DLI"

                if maq_txt.lower() in ("# maquina", "maquina") or "totales" in maq_txt.lower():
                    fila += 1
                    continue

                prod_txt = str(producto).strip() if producto is not None and str(producto).strip() != "" else "No especificado"
                prob_txt = str(problema).strip() if problema is not None and str(problema).strip() != "" else "Sin especificar"

                try:
                    tintas_val = int(float(str(tintas).strip())) if tintas is not None and str(tintas).strip() != "" else 0
                except (ValueError, TypeError):
                    tintas_val = str(tintas).strip()

                try:
                    desp_val = float(desperdicio) if desperdicio is not None and str(desperdicio).strip() != "" else 0.0
                except (ValueError, TypeError):
                    desp_val = 0.0

                registros.append({
                    "Mes": hoja.strip(),
                    "OrdenMes": MAPA_MESES[prefijo_mes],
                    "Máquina": maq_txt,
                    "Producto": prod_txt,
                    "N. Tintas": tintas_val,
                    "Problema Principal": prob_txt,
                    "$ Desperdicio": desp_val,
                })
                fila += 1

        wb.close()
    except Exception as e:
        st.error(f"Error al leer datos de Defecto por Máquina: {e}")

    return pd.DataFrame(registros)

def mostrar_pagina():
    import altair as alt
    from st_aggrid import AgGrid, GridOptionsBuilder
    from st_aggrid.shared import JsCode

    # Estilos responsivos y animación en cascada para tarjetas KPI
    st.markdown("""
        <style>
        .block-container {
            padding-top: 1rem !important;
        }
        @keyframes caidaNumerosMaquina {
            0% {
                opacity: 0;
                transform: translateY(-20px);
            }
            100% {
                opacity: 1;
                transform: translateY(0);
            }
        }
        div[data-testid="stHorizontalBlock"]:has(div[data-testid="stMetricValue"]) > div:nth-child(1) div[data-testid="stMetricValue"] {
            animation: caidaNumerosMaquina 0.45s cubic-bezier(0.22, 1, 0.36, 1) 0.05s both;
        }
        div[data-testid="stHorizontalBlock"]:has(div[data-testid="stMetricValue"]) > div:nth-child(2) div[data-testid="stMetricValue"] {
            animation: caidaNumerosMaquina 0.45s cubic-bezier(0.22, 1, 0.36, 1) 0.14s both;
        }
        div[data-testid="stHorizontalBlock"]:has(div[data-testid="stMetricValue"]) > div:nth-child(3) div[data-testid="stMetricValue"] {
            animation: caidaNumerosMaquina 0.45s cubic-bezier(0.22, 1, 0.36, 1) 0.23s both;
        }
        </style>
    """, unsafe_allow_html=True)

    st.title("⚙️ Defecto por Máquina")
    st.caption("Impacto económico de desperdicio ($ MXN) y eventos por máquina, producto y problema principal")

    archivos = listar_archivos_maquina()
    if not archivos:
        st.warning("No se encontraron archivos de resumen en la carpeta de Merma.")
        return

    # ─── FILTROS SUPERIORES RESPONSIVOS ───
    col_anio, col_mes, col_maq = st.columns([1.5, 1.5, 1.5])
    with col_anio:
        anio_sel = st.selectbox("📅 Año", list(archivos.keys()), key="maq_anio")

    ruta_sel = archivos[anio_sel]
    mtime = os.path.getmtime(ruta_sel)
    df = cargar_datos_defecto_maquina(ruta_sel, mtime)

    if df.empty:
        st.info(f"Aún no hay datos de Defecto por Máquina cargados para el año {anio_sel}.")
        return

    meses_disponibles = (
        df[["Mes", "OrdenMes"]]
        .drop_duplicates()
        .sort_values("OrdenMes")["Mes"]
        .tolist()
    )
    opciones_mes = ["Todos (Acumulado Anual)"] + meses_disponibles

    if (
        st.session_state.get("maq_anio_ref") != anio_sel
        or st.session_state.get("forzar_ultimo_mes", False)
        or "maq_mes" not in st.session_state
    ):
        st.session_state["maq_anio_ref"] = anio_sel
        st.session_state["maq_mes"] = meses_disponibles[-1]
        st.session_state["forzar_ultimo_mes"] = False

    if st.session_state["maq_mes"] not in opciones_mes:
        st.session_state["maq_mes"] = meses_disponibles[-1]

    with col_mes:
        mes_sel = st.selectbox("🗓️ Periodo / Mes", opciones_mes, key="maq_mes")

    if mes_sel == "Todos (Acumulado Anual)":
        df_periodo = df.copy()
        etiqueta_periodo = f"Acumulado {anio_sel}"
    else:
        df_periodo = df[df["Mes"] == mes_sel].copy()
        etiqueta_periodo = mes_sel

    def _orden_maquina(valor):
        s = str(valor).strip()
        return (0, int(s), "") if s.isdigit() else (1, 0, s.lower())

    maquinas_disp = ["Todas las Máquinas"] + sorted(
        df_periodo["Máquina"].unique().tolist(),
        key=_orden_maquina
    )

    with col_maq:
        maq_sel = st.selectbox("🏭 Filtrar por Máquina", maquinas_disp, key="maq_filtro_equipo")

    if maq_sel != "Todas las Máquinas":
        df_filtrado = df_periodo[df_periodo["Máquina"] == maq_sel].copy()
    else:
        df_filtrado = df_periodo.copy()

    if maq_sel != "Todas las Máquinas":
        df_filtrado = df_periodo[df_periodo["Máquina"] == maq_sel].copy()
        etiqueta_maquina = f"Máquina: {maq_sel}"
    else:
        df_filtrado = df_periodo.copy()
        etiqueta_maquina = "Todas las Máquinas"


    # ─── TARJETAS KPI (INDICADORES CLAVE DE DESEMPEÑO) POR IMPACTO DE DESPERDICIO ───
    total_desp = df_filtrado["$ Desperdicio"].sum()
    total_eventos = len(df_filtrado)

    if not df_filtrado.empty:
        agrup_maq = df_filtrado.groupby("Máquina", as_index=False).agg(Desp=("$ Desperdicio", "sum"), Ev=("$ Desperdicio", "count")).sort_values("Desp", ascending=False)
        maq_critica = agrup_maq.iloc[0]["Máquina"]
        desp_maq_critica = agrup_maq.iloc[0]["Desp"]
        ev_maq_critica = int(agrup_maq.iloc[0]["Ev"])

        agrup_prob = df_filtrado.groupby("Problema Principal", as_index=False).agg(Desp=("$ Desperdicio", "sum"), Ev=("$ Desperdicio", "count")).sort_values("Desp", ascending=False)
        prob_top = agrup_prob.iloc[0]["Problema Principal"]
        desp_prob_top = agrup_prob.iloc[0]["Desp"]
        ev_prob_top = int(agrup_prob.iloc[0]["Ev"])
    else:
        maq_critica, desp_maq_critica, ev_maq_critica = "—", 0.0, 0
        prob_top, desp_prob_top, ev_prob_top = "—", 0.0, 0

    k1, k2, k3 = st.columns(3)
    with k1:
        st.metric(
            label=f"💰 Desperdicio — {etiqueta_maquina} ({etiqueta_periodo})",
            value=f"${total_desp:,.0f}",
            delta=f"{total_eventos:,} eventos registrados",
            delta_color="off"
        )
    with k2:
        st.metric(
            label="🏭 Máquina Mayor Impacto ($)",
            value=maq_critica,
            delta=f"${desp_maq_critica:,.0f} ({ev_maq_critica} ev.)",
            delta_color="inverse"
        )
    with k3:
        st.metric(
            label="⚠️ Defecto Mayor Impacto ($)",
            value=prob_top,
            delta=f"${desp_prob_top:,.0f} ({ev_prob_top} ev.)",
            delta_color="inverse"
        )

    st.divider()
    if df_filtrado.empty:
        st.info("No hay registros que coincidan con los filtros seleccionados.")
        return

    # ─── GRÁFICAS COMPARATIVAS POR IMPACTO ECONÓMICO ($ DESPERDICIO + EVENTOS) ───
    col_g1, col_g2 = st.columns(2)

    with col_g1:
        st.markdown(f"""
            <h3 style="text-align: center; font-size: clamp(1.1rem, 1.5vw, 1.35rem); font-weight: 600; color: #1E293B; margin-bottom: 0.75rem; line-height: 1.3;">
                🏭 Desperdicio ($) por Máquina<br>
                <span style="font-size: 0.95rem; font-weight: 500; color: #475569;">General ({etiqueta_periodo})</span>
            </h3>
        """, unsafe_allow_html=True)

        df_maq_graf = (
            df_periodo.groupby("Máquina", as_index=False)
            .agg(
                Desperdicio=("$ Desperdicio", "sum"),
                Eventos=("$ Desperdicio", "count")
            )
            .sort_values("Desperdicio", ascending=False)
        )
        df_maq_graf["Etiqueta"] = df_maq_graf["Desperdicio"].apply(lambda d: f"${d:,.0f}")
        df_maq_graf["ColorBarra"] = df_maq_graf["Máquina"].apply(
            lambda m: "#E67E22" if (maq_sel != "Todas las Máquinas" and m == maq_sel) else "#2C4D75"
        )
        max_desp_maq = max(df_maq_graf["Desperdicio"].max() * 1.18, 1.0)

        barras_maq = (
            alt.Chart(df_maq_graf)
            .mark_bar(cornerRadiusTopRight=5, cornerRadiusBottomRight=5)
            .encode(
                x=alt.X(
                    "Desperdicio:Q",
                    title="Desperdicio ($ MXN)",
                    scale=alt.Scale(domain=[0, max_desp_maq]),
                    axis=alt.Axis(format="$,.0f")
                ),
                y=alt.Y("Máquina:N", sort="-x", title="Máquina"),
                color=alt.Color("ColorBarra:N", scale=None),
                tooltip=[
                    alt.Tooltip("Máquina:N", title="Máquina"),
                    alt.Tooltip("Desperdicio:Q", title="$ Desperdicio", format="$,.0f"),
                    alt.Tooltip("Eventos:Q", title="Eventos", format=",d")
                ]
            )
            .properties(height=max(290, len(df_maq_graf) * 34))
        )

        etiquetas_maq = barras_maq.mark_text(
            align="left",
            baseline="middle",
            dx=6,
            color="#1E293B",
            fontSize=12,
            fontWeight="bold"
        ).encode(
            text="Etiqueta:N"
        )

        st.altair_chart(barras_maq + etiquetas_maq, use_container_width=True)


    with col_g2:
        st.markdown(f"""
            <h3 style="text-align: center; font-size: clamp(1.1rem, 1.5vw, 1.35rem); font-weight: 600; color: #1E293B; margin-bottom: 0.75rem; line-height: 1.3;">
                ⚠️ Desperdicio ($) por Defectos<br>
                <span style="font-size: 0.95rem; font-weight: 500; color: #475569;">{etiqueta_maquina} ({etiqueta_periodo})</span>
            </h3>
        """, unsafe_allow_html=True)

        df_prob_graf = (
            df_filtrado.groupby("Problema Principal", as_index=False)
            .agg(
                Desperdicio=("$ Desperdicio", "sum"),
                Eventos=("$ Desperdicio", "count")
            )
            .sort_values("Desperdicio", ascending=False)
            .head(10)
        )
        df_prob_graf["Etiqueta"] = df_prob_graf["Desperdicio"].apply(lambda d: f"${d:,.0f}")
        max_desp_prob = max(df_prob_graf["Desperdicio"].max() * 1.18, 1.0)

        barras_prob = (
            alt.Chart(df_prob_graf)
            .mark_bar(color="#E67E22", cornerRadiusTopRight=5, cornerRadiusBottomRight=5)
            .encode(
                x=alt.X(
                    "Desperdicio:Q",
                    title="Desperdicio ($ MXN)",
                    scale=alt.Scale(domain=[0, max_desp_prob]),
                    axis=alt.Axis(format="$,.0f")
                ),
                y=alt.Y("Problema Principal:N", sort="-x", title="Defecto / Problema"),
                tooltip=[
                    alt.Tooltip("Problema Principal:N", title="Defecto"),
                    alt.Tooltip("Desperdicio:Q", title="$ Desperdicio", format="$,.0f"),
                    alt.Tooltip("Eventos:Q", title="Eventos", format=",d")
                ]
            )
            .properties(height=max(290, len(df_prob_graf) * 34))
        )

        etiquetas_prob = barras_prob.mark_text(
            align="left",
            baseline="middle",
            dx=6,
            color="#1E293B",
            fontSize=12,
            fontWeight="bold"
        ).encode(
            text="Etiqueta:N"
        )

        st.altair_chart(barras_prob + etiquetas_prob, use_container_width=True)

    st.divider()

    # ─── TABLA DETALLADA RESPONSIVA (AGGRID) CON $ DESPERDICIO ───
    st.subheader(f"📋 Detalle de Desperdicio — {etiqueta_maquina} ({etiqueta_periodo})")

    columnas_tabla = ["Mes", "Máquina", "Producto", "N. Tintas", "Problema Principal", "$ Desperdicio"]
    df_tabla = df_filtrado[columnas_tabla].sort_values("$ Desperdicio", ascending=False).copy()

    gb = GridOptionsBuilder.from_dataframe(df_tabla)
    gb.configure_default_column(filter=True, sortable=True, resizable=False)
    gb.configure_column("Mes", headerName="Mes", flex=1)
    gb.configure_column("Máquina", headerName="# Máquina", flex=1)
    gb.configure_column("Producto", headerName="Producto", flex=2)
    gb.configure_column("N. Tintas", headerName="N. Tintas", flex=1)
    gb.configure_column("Problema Principal", headerName="Problema Principal", flex=2)
    gb.configure_column(
        "$ Desperdicio",
        headerName="$ Desperdicio",
        flex=1.2,
        valueFormatter=JsCode("""
            function(p) {
                return p.value == null ? '' : '$' + Number(p.value).toLocaleString('en-US', {minimumFractionDigits: 0, maximumFractionDigits: 0});
            }
        """)
    )

    grid_options = gb.build()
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
    "group": "Agrupar por esta columna"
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

    custom_css = {
        ".ag-header-cell": {
            "display": "flex !important",
            "align-items": "center !important",
            "justify-content": "center !important"
        },
        ".ag-header-cell-text": {
            "margin": "0 auto !important"
        },
        ".ag-cell": {
            "text-align": "center !important",
            "justify-content": "center !important"
        },
        ".ag-cell[col-id='Producto'], .ag-cell[col-id='Problema Principal']": {
            "text-align": "left !important",
            "justify-content": "flex-start !important"
        }
    }

    AgGrid(
        df_tabla,
        gridOptions=grid_options,
        height=390,
        use_container_width=True,
        fit_columns_on_grid_load=False,
        allow_unsafe_jscode=True,
        custom_css=custom_css,
        locale_text=grid_options["localeText"],
        theme="alpine"
    )

