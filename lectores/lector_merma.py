"""
Lector para: $ Desperdicio Supervisor
✅ Excel nativo pide la contraseña — nosotros no la tocamos
✅ Destino: openpyxl — sin cambios
✅ Lee 5 columnas consecutivas a partir del título encontrado
"""
import os
import sys
import openpyxl
import win32com.client as win32
from lectores.lector_desglose_merma import (
    procesar_defectos_en_sesion,
    procesar_defecto_maquina_en_sesion,
)



sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import TITULO_TABLA_MERMA


def buscar_tabla_en_hoja(hoja_excel):
    """Busca el título de la tabla y devuelve la fila donde está"""
    valor_buscar = TITULO_TABLA_MERMA.strip().lower()
    
    for fila in range(25, 200):
        for col in range(64, 80):
            celda = hoja_excel.Cells(fila, col)
            if celda.MergeArea:
                valor = celda.MergeArea.Cells(1, 1).Value
            else:
                valor = celda.Value
            if valor and valor_buscar in str(valor).strip().lower():
                return fila, col
    return None, None


def extraer_datos(ruta_origen, ruta_salida, anio=None):
    print(f"📖 Archivo origen: {ruta_origen}")
    print(f"📄 Archivo destino: {ruta_salida}")
    
    if not os.path.exists(ruta_origen):
        print(f"❌ No encontrado: {ruta_origen}")
        return False
    if not os.path.exists(ruta_salida):
        print(f"❌ Archivo resumen no encontrado: {ruta_salida}")
        return False
    
    excel = None
    libro_origen = None
    
    try:
        print("🔓 Abriendo archivo de origen... Excel pedirá la contraseña")
        excel = win32.Dispatch("Excel.Application")
        excel.Visible = False
        excel.DisplayAlerts = False
        
        libro_origen = excel.Workbooks.Open(
            ruta_origen,
            ReadOnly=True
        )
        print("✅ Archivo de origen abierto correctamente")
        
        hojas_origen = [hoja.Name for hoja in libro_origen.Worksheets]
        
        print("📖 Cargando archivo de destino...")
        wb_resumen = openpyxl.load_workbook(ruta_salida)
        hojas_destino = set(wb_resumen.sheetnames)
        
        hojas_comunes = sorted(set(hojas_origen) & hojas_destino)
        
        if not hojas_comunes:
            print("⚠️ No hay hojas con nombres coincidentes")
            wb_resumen.close()
            libro_origen.Close(SaveChanges=False)
            excel.Quit()
            return False
        
        print(f"✅ Meses a procesar: {', '.join(hojas_comunes)}")
        procesadas = 0
        
        for nombre_hoja in hojas_comunes:
            print(f"\n🔄 Procesando: {nombre_hoja}")
            
            hoja_origen = libro_origen.Worksheets(nombre_hoja)
            
            fila_titulo, columna_titulo = buscar_tabla_en_hoja(hoja_origen)
            
            if not fila_titulo or not columna_titulo:
                print(f"   ⚠️ Tabla no encontrada — omitido")
                continue
            
            filas_datos = []
            for fila_offset in range(1, 4):
                fila_actual = fila_titulo + fila_offset
                fila_valores = []
                for desp in range(5):
                    valor = hoja_origen.Cells(fila_actual, columna_titulo + desp).Value2
                    fila_valores.append(valor)
                filas_datos.append(fila_valores)
            
            hoja_destino = wb_resumen[nombre_hoja]
            fila_dest_actual = 3
            
            for fila_valores in filas_datos:
                for col, valor in enumerate(fila_valores):
                    celda = hoja_destino.cell(row=fila_dest_actual, column=col + 1)
                    try:
                        if celda.coordinate in hoja_destino.merged_cells:
                            for rng in hoja_destino.merged_cells.ranges:
                                if celda.coordinate in rng:
                                    celda = hoja_destino.cell(row=rng.min_row, column=rng.min_col)
                                    break
                        celda.value = valor
                    except Exception:
                        pass
                fila_dest_actual += 1
            
            print(f"   ✅ {len(filas_datos)} filas copiadas")
            procesadas += 1
            
        # 1. Disparar automáticamente la actualización de Defectos de Impresión en el mismo archivo
        procesar_defectos_en_sesion(libro_origen, wb_resumen, hojas_comunes)

        # 2. Segunda tabla en cadena: Defectos de Impresión (Cols G:I)
        procesar_defectos_en_sesion(libro_origen, wb_resumen, hojas_comunes)

        # 3. Tercera tabla en cadena: Defecto por Máquina (Cols K:N)
        procesar_defecto_maquina_en_sesion(libro_origen, wb_resumen, hojas_comunes)
        
        print("\n💾 Guardando cambios...")
        wb_resumen.save(ruta_salida)
        wb_resumen.close()
        
        return procesadas > 0
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        if libro_origen:
            try:
                libro_origen.Close(SaveChanges=False)
            except:
                pass
        if excel:
            try:
                excel.Quit()
            except:
                pass
        print("🔌 Conexión cerrada")
