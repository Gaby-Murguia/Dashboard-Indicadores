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
