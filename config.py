"""
Configuración general unificada — Dashboard Operativo y Cargador de Datos
"""
import os
import sys

# Rutas base — compatibles con entorno de desarrollo (Python) y con .exe
if getattr(sys, "frozen", False):
    RUTA_BASE = os.path.dirname(sys.executable)
else:
    RUTA_BASE = os.path.dirname(os.path.abspath(__file__))

RUTA_DATOS = os.path.join(RUTA_BASE, "recursos", "datos")

# Asegurar que la carpeta de datos exista
os.makedirs(RUTA_DATOS, exist_ok=True)

# ==================================================
# CONFIGURACIÓN — DASHBOARD OPERATIVO
# ==================================================
CARPETA_MERMA = os.path.join(RUTA_DATOS, "INDICADORES DE MERMA")
PATRON_ARCHIVO_MERMA = "resumen merma"

os.makedirs(CARPETA_MERMA, exist_ok=True)

NOMBRE_APP = "Dashboard Operativo de Producción"
ANCHO_PAGINA = "wide"

INDICADORES = [
    "Panel de Control",
    "Merma",
    "Defectos de Impresión",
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
COL_INICIO_BUSQUEDA_DEFECTOS = 66   # Columna BN = 66 en Excel
COL_FIN_BUSQUEDA_DEFECTOS = 85      # Rango seguro a partir de BN
FILA_INICIO_DEFECTOS_DESTINO = 2    # Fila donde empiezan los datos en resumen merma
COL_INICIO_DEFECTOS_DESTINO = 7     # Columna G = 7 (ajusta a 6 si empieza en F, o 8 si en H)

