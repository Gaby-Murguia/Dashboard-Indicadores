"""
Configuración general unificada — Dashboard Operativo y Cargador de Datos
"""
import os
import sys

# Rutas base del código fuente
if getattr(sys, "frozen", False):
    RUTA_BASE = os.path.dirname(sys.executable)
else:
    RUTA_BASE = os.path.dirname(os.path.abspath(__file__))

# 📁 Carpeta centralizada de datos en el servidor de archivos
RUTA_DATOS = r"\\192.168.64.2\Usuarios\Eeo\Manufactura\Indicadores\Analisis de eficiencia\Data_Dashboard_Prod"

try:
    os.makedirs(RUTA_DATOS, exist_ok=True)
except Exception:
    pass

# ==================================================
# CONFIGURACIÓN — DASHBOARD OPERATIVO
# ==================================================
CARPETA_MERMA = os.path.join(RUTA_DATOS, "INDICADORES DE MERMA")
PATRON_ARCHIVO_MERMA = "resumen merma"

try:
    os.makedirs(CARPETA_MERMA, exist_ok=True)
except Exception:
    pass

NOMBRE_APP = "Dashboard Operativo de Producción"
ANCHO_PAGINA = "wide"

INDICADORES = [
    "Panel de Control",
    "Merma",
    "Defectos de Impresión",
    "Defecto por Maquina",
    "Tiempos de Paros",
]

# ==================================================
# CONFIGURACIÓN — CARGA DE INDICADORES DE MANUFACTURA
# ==================================================
CARPETA_SALIDA = RUTA_DATOS

TIPOS_INDICADORES = {
    "MERMA": {
        "nombre_completo": "INDICADORES MERMA",
        "ruta_origen": r"\\192.168.64.2\Usuarios\Eeo\Manufactura\Indicadores\Analisis de eficiencia\Analisis de Eficiencia",
        "nombre_archivo_origen": "{anio}.xlsx",
        "carpeta_destino": "INDICADORES DE MERMA",
        "prefijo_archivo": "resumen merma {anio}",
        "lector": "lectores.lector_merma"
    }
}

# ==================================================
# CONFIGURACIÓN — LECTOR DE MERMA
# ==================================================
TITULO_TABLA_MERMA = "$ Desperdicio supervisor"

COLUMNAS_MERMA = [
    "Supervisor",
    "Desperdicio",
    "Eventos",
    "Porcentaje",
    "CostoDirecto"
]

CELDA_INICIO_RESUMEN = "A3"

NOMBRES_HOJAS_MESES = {
    "01": "ENE",
    "02": "FEB",
    "03": "MAR",
    "04": "ABR",
    "05": "MAY",
    "06": "JUN",
    "07": "JUL",
    "08": "AGO",
    "09": "SEP",
    "10": "OCT",
    "11": "NOV",
    "12": "DIC"
}

# ==================================================
# CONFIGURACIÓN — LECTOR DE DEFECTOS DE IMPRESIÓN
# ==================================================
TITULO_TABLA_DEFECTOS = "Defectos"
COL_INICIO_BUSQUEDA_DEFECTOS = 66   # Columna BN = 66
COL_FIN_BUSQUEDA_DEFECTOS = 85
FILA_INICIO_DEFECTOS_DESTINO = 2    # Fila 2 (debajo de encabezados en Fila 1)
COL_INICIO_DEFECTOS_DESTINO = 7     # Columna G = 7 (G=Defecto, H=Costo, I=Eventos)

# ==================================================
# CONFIGURACIÓN — LECTOR DE DEFECTO POR MÁQUINA
# ==================================================
FILA_ENCABEZADOS_MAQUINA_ORIGEN = 1
COLUMNA_LIMITE_BUSQUEDA_MAQUINA = "Supervisores"
COLUMNAS_OBJETIVO_MAQUINA = [
    "# MAQUINA",
    "Producto",
    "N. Tintas",
    "Problema Principal",
    "$ Desperdicio"
]
FILA_INICIO_MAQUINA_DESTINO = 2     # Fila 2 en resumen (debajo de K1:N1)
COL_INICIO_MAQUINA_DESTINO = 11     # Columna K = 11 (K=# MAQUINA, L=Producto, M=N. Tintas, N=Problema Principal)

