"""
Lector modular para: Defectos de Impresión
✅ Busca el encabezado "Defectos" a partir de la columna BN (col 66)
✅ Extrae 3 columnas: Defectos, Costo y Eventos hasta encontrar "TOTALES"
✅ Escribe en el mismo libro resumen (resumen merma {anio}.xlsx) junto a la tabla de desperdicio
"""
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import (
    TITULO_TABLA_DEFECTOS,
    COL_INICIO_BUSQUEDA_DEFECTOS,
    COL_FIN_BUSQUEDA_DEFECTOS,
    FILA_INICIO_DEFECTOS_DESTINO,
    COL_INICIO_DEFECTOS_DESTINO
)


def buscar_tabla_defectos(hoja_excel):
    """Busca el título 'Defectos' a partir de la columna BN (66) y devuelve (fila, columna)"""
    valor_buscar = TITULO_TABLA_DEFECTOS.strip().lower()

    for fila in range(1, 200):
        for col in range(COL_INICIO_BUSQUEDA_DEFECTOS, COL_FIN_BUSQUEDA_DEFECTOS):
            celda = hoja_excel.Cells(fila, col)
            if celda.MergeArea:
                valor = celda.MergeArea.Cells(1, 1).Value
            else:
                valor = celda.Value

            if valor and str(valor).strip().lower() == valor_buscar:
                return fila, col
    return None, None


def procesar_defectos_en_sesion(libro_origen, wb_resumen, hojas_comunes):
    """
    Reutiliza el libro de Excel ya abierto por lector_merma para extraer Defectos
    de todos los meses sin volver a pedir contraseña.
    """
    print("\n" + "─" * 50)
    print("🖨️  Iniciando extracción de Defectos de Impresión...")
    procesadas = 0

    for nombre_hoja in hojas_comunes:
        hoja_origen = libro_origen.Worksheets(nombre_hoja)
        fila_titulo, col_titulo = buscar_tabla_defectos(hoja_origen)

        if not fila_titulo or not col_titulo:
            print(f"   ⚠️ [{nombre_hoja}] Tabla 'Defectos' no encontrada desde columna BN — omitido")
            continue

        filas_datos = []
        fila_actual = fila_titulo + 1

        # Lee fila por fila hasta encontrar la palabra TOTALES (límite de seguridad 100 filas)
        while fila_actual < fila_titulo + 100:
            celda_nombre = hoja_origen.Cells(fila_actual, col_titulo)
            if celda_nombre.MergeArea:
                nombre_defecto = celda_nombre.MergeArea.Cells(1, 1).Value2
            else:
                nombre_defecto = celda_nombre.Value2

            texto_limpio = str(nombre_defecto).strip() if nombre_defecto is not None else ""

            # Detener al llegar a la fila TOTALES
            if "totales" in texto_limpio.lower():
                break

            # Extrae las 3 columnas: Defectos (col_titulo), Costo (+1), Eventos (+2)
            if texto_limpio != "":
                costo = hoja_origen.Cells(fila_actual, col_titulo + 1).Value2
                eventos = hoja_origen.Cells(fila_actual, col_titulo + 2).Value2
                filas_datos.append([texto_limpio, costo, eventos])

            fila_actual += 1

        if not filas_datos:
            print(f"   ⚠️ [{nombre_hoja}] Sin registros de defectos antes de TOTALES")
            continue

        hoja_destino = wb_resumen[nombre_hoja]

        # Limpia desde fila 2 hasta encontrar 3 filas vacías consecutivas en las 3 columnas
        f_limpiar = FILA_INICIO_DEFECTOS_DESTINO
        filas_vacias_seguidas = 0

        while filas_vacias_seguidas < 3:
            celdas_fila = [
                hoja_destino.cell(row=f_limpiar, column=COL_INICIO_DEFECTOS_DESTINO + c_offset)
                for c_offset in range(3)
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

        # Escribe los datos extraídos en el archivo de resumen
        fila_dest = FILA_INICIO_DEFECTOS_DESTINO
        for fila_valores in filas_datos:
            for col_offset, valor in enumerate(fila_valores):
                celda = hoja_destino.cell(row=fila_dest, column=COL_INICIO_DEFECTOS_DESTINO + col_offset)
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

        print(f"   ✅ [{nombre_hoja}] {len(filas_datos)} defectos copiados")
        procesadas += 1

    return procesadas > 0
