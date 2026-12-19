"""
Lector modular unificado para desgloses de Merma:
1. Defectos de Impresión (Cols G:I en resumen)
2. Defecto por Máquina (Cols K:N en resumen)
"""
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import (
    TITULO_TABLA_DEFECTOS,
    COL_INICIO_BUSQUEDA_DEFECTOS,
    COL_FIN_BUSQUEDA_DEFECTOS,
    FILA_INICIO_DEFECTOS_DESTINO,
    COL_INICIO_DEFECTOS_DESTINO,
    FILA_ENCABEZADOS_MAQUINA_ORIGEN,
    COLUMNA_LIMITE_BUSQUEDA_MAQUINA,
    COLUMNAS_OBJETIVO_MAQUINA,
    FILA_INICIO_MAQUINA_DESTINO,
    COL_INICIO_MAQUINA_DESTINO,
)


def _leer_celda_origen(hoja_excel, fila, col):
    celda = hoja_excel.Cells(fila, col)
    if celda.MergeArea:
        return celda.MergeArea.Cells(1, 1).Value2
    return celda.Value2


def _limpiar_rango_destino(hoja_destino, fila_inicio, col_inicio, num_columnas):
    """Limpia un bloque de columnas desde fila_inicio hasta detectar 3 filas vacías consecutivas."""
    f_limpiar = fila_inicio
    filas_vacias_seguidas = 0

    while filas_vacias_seguidas < 3:
        celdas_fila = [
            hoja_destino.cell(row=f_limpiar, column=col_inicio + c_offset)
            for c_offset in range(num_columnas)
        ]

        if all(c.value is None or str(c.value).strip() == "" for c in celdas_fila):
            filas_vacias_seguidas += 1
        else:
            filas_vacias_seguidas = 0
            for celda_l in celdas_fila:
                if celda_l.coordinate in hoja_destino.merged_cells:
                    for rng in hoja_destino.merged_cells.ranges:
                        if celda_l.coordinate in rng:
                            celda_l = hoja_destino.cell(row=rng.min_row, column=rng.min_col)
                            break
                celda_l.value = None

        f_limpiar += 1


def _escribir_filas_destino(hoja_destino, fila_inicio, col_inicio, filas_datos):
    """Escribe las filas extraídas respetando celdas combinadas si existieran."""
    fila_dest = fila_inicio
    for fila_valores in filas_datos:
        for col_offset, valor in enumerate(fila_valores):
            celda = hoja_destino.cell(row=fila_dest, column=col_inicio + col_offset)
            try:
                if celda.coordinate in hoja_destino.merged_cells:
                    for rng in hoja_destino.merged_cells.ranges:
                        if celda.coordinate in rng:
                            celda = hoja_destino.cell(row=rng.min_row, column=rng.min_col)
                            break
                celda.value = valor
            except Exception:
                pass
        fila_dest += 1


def buscar_tabla_defectos(hoja_excel):
    """Busca el título 'Defectos' a partir de la columna BN (66) y devuelve (fila, columna)."""
    valor_buscar = TITULO_TABLA_DEFECTOS.strip().lower()

    for fila in range(1, 200):
        for col in range(COL_INICIO_BUSQUEDA_DEFECTOS, COL_FIN_BUSQUEDA_DEFECTOS):
            valor = _leer_celda_origen(hoja_excel, fila, col)
            if valor and str(valor).strip().lower() == valor_buscar:
                return fila, col
    return None, None
def procesar_defectos_en_sesion(libro_origen, wb_resumen, hojas_comunes):
    """Extrae Defectos de Impresión y los guarda en las columnas G:I del resumen."""
    print("\n" + "─" * 50)
    print("🖨️  Iniciando extracción de Defectos de Impresión...")
    procesadas = 0

    for nombre_hoja in hojas_comunes:
        hoja_origen = libro_origen.Worksheets(nombre_hoja)
        fila_titulo, col_titulo = buscar_tabla_defectos(hoja_origen)

        if not fila_titulo or not col_titulo:
            print(f"   ⚠️ [{nombre_hoja}] Tabla 'Defectos' no encontrada — omitido")
            continue

        filas_datos = []
        fila_actual = fila_titulo + 1

        while fila_actual < fila_titulo + 100:
            nombre_defecto = _leer_celda_origen(hoja_origen, fila_actual, col_titulo)
            texto_limpio = str(nombre_defecto).strip() if nombre_defecto is not None else ""

            if "totales" in texto_limpio.lower():
                break

            if texto_limpio != "":
                costo = _leer_celda_origen(hoja_origen, fila_actual, col_titulo + 1)
                eventos = _leer_celda_origen(hoja_origen, fila_actual, col_titulo + 2)
                filas_datos.append([texto_limpio, costo, eventos])

            fila_actual += 1

        if not filas_datos:
            print(f"   ⚠️ [{nombre_hoja}] Sin registros de defectos antes de TOTALES")
            continue

        hoja_destino = wb_resumen[nombre_hoja]
        _limpiar_rango_destino(hoja_destino, FILA_INICIO_DEFECTOS_DESTINO, COL_INICIO_DEFECTOS_DESTINO, 3)
        _escribir_filas_destino(hoja_destino, FILA_INICIO_DEFECTOS_DESTINO, COL_INICIO_DEFECTOS_DESTINO, filas_datos)

        print(f"   ✅ [{nombre_hoja}] {len(filas_datos)} defectos copiados")
        procesadas += 1

    return procesadas > 0


def procesar_defecto_maquina_en_sesion(libro_origen, wb_resumen, hojas_comunes):
    """
    Busca los encabezados ['# MAQUINA', 'Producto', 'N. Tintas', 'Problema Principal']
    en la Fila 1 desde A1 hasta 'Supervisores' (pueden estar separados por otras columnas),
    extrae sus filas desde A2 hasta detectar 3 filas vacías consecutivas y las guarda en K:N.
    """
    print("\n" + "─" * 50)
    print("⚙️  Iniciando extracción de Defecto por Máquina...")
    procesadas = 0

    objetivos_norm = [col.strip().lower() for col in COLUMNAS_OBJETIVO_MAQUINA]
    limite_norm = COLUMNA_LIMITE_BUSQUEDA_MAQUINA.strip().lower()

    for nombre_hoja in hojas_comunes:
        hoja_origen = libro_origen.Worksheets(nombre_hoja)
        rango_usado = hoja_origen.UsedRange
        fila_base = rango_usado.Row
        col_base = rango_usado.Column
        matriz = rango_usado.Value2

        if not matriz or not isinstance(matriz, tuple):
            print(f"   ⚠️ [{nombre_hoja}] Hoja vacía — omitido")
            continue

        # Localizar el índice de la Fila 1 dentro de la matriz UsedRange
        idx_fila_enc = FILA_ENCABEZADOS_MAQUINA_ORIGEN - fila_base
        if idx_fila_enc < 0 or idx_fila_enc >= len(matriz):
            print(f"   ⚠️ [{nombre_hoja}] Fila de encabezados no encontrada — omitido")
            continue

        fila_encabezados = matriz[idx_fila_enc]
        if not isinstance(fila_encabezados, tuple):
            fila_encabezados = (fila_encabezados,)

        # Buscar columnas desde A1 hasta encontrar la columna 'Supervisores'
        indices_columnas = {}
        for idx_c, val in enumerate(fila_encabezados):
            col_real = col_base + idx_c
            if col_real < 1 or val is None:
                continue

            texto_enc = str(val).strip().lower()
            if texto_enc in objetivos_norm and texto_enc not in indices_columnas:
                indices_columnas[texto_enc] = idx_c

            if limite_norm in texto_enc:
                break

        faltantes = [c for c in COLUMNAS_OBJETIVO_MAQUINA if c.strip().lower() not in indices_columnas]
        if faltantes:
            print(f"   ⚠️ [{nombre_hoja}] Faltan columnas en A1..{COLUMNA_LIMITE_BUSQUEDA_MAQUINA}: {', '.join(faltantes)}")
            continue

        # Extraer filas desde la fila 2 (idx_fila_enc + 1) hasta detectar 3 filas vacías consecutivas
        filas_datos = []
        filas_vacias = 0
        idx_datos_inicio = idx_fila_enc + 1

        for idx_f in range(idx_datos_inicio, len(matriz)):
            fila_vals = matriz[idx_f]
            if not isinstance(fila_vals, tuple):
                fila_vals = (fila_vals,)

            vals_extraidos = []
            for obj_norm in objetivos_norm:
                idx_col = indices_columnas[obj_norm]
                val_celda = fila_vals[idx_col] if idx_col < len(fila_vals) else None
                vals_extraidos.append(val_celda)

            if all(v is None or str(v).strip() == "" for v in vals_extraidos):
                filas_vacias += 1
                if filas_vacias >= 3:
                    break
            else:
                filas_vacias = 0
                maquina_txt = str(vals_extraidos[0]).strip() if vals_extraidos[0] is not None else ""
                if "totales" not in maquina_txt.lower():
                    filas_datos.append(vals_extraidos)

        hoja_destino = wb_resumen[nombre_hoja]
        _limpiar_rango_destino(hoja_destino, FILA_INICIO_MAQUINA_DESTINO, COL_INICIO_MAQUINA_DESTINO, 4)

        if not filas_datos:
            print(f"   ⚠️ [{nombre_hoja}] Sin registros de Defecto por Máquina")
            continue

        _escribir_filas_destino(hoja_destino, FILA_INICIO_MAQUINA_DESTINO, COL_INICIO_MAQUINA_DESTINO, filas_datos)
        print(f"   ✅ [{nombre_hoja}] {len(filas_datos)} registros de máquina copiados")
        procesadas += 1

    return procesadas > 0
