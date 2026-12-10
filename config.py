"""
Configuracion general del sistema
"""
import os

# Rutas base — compatibles con entorno de desarrollo y con .exe
RUTA_BASE = os.path.dirname(os.path.abspath(__file__))
RUTA_DATOS = os.path.join(RUTA_BASE, "recursos", "datos")

# Rutas específicas por indicadores
CARPETA_MERMA = os.path.join(RUTA_DATOS, "INDICADORES DE MERMA")
PATRON_ARCHIVO_MERMA = "resumen merma"

# Asegurar que la carpeta de datos exista
os.makedirs(RUTA_DATOS, exist_ok=True)

# Configuracion de la aplicacion
NOMBRE_APP = "Dashboard Operativo de Producción"
ANCHO_PAGINA = "wide"

# Indicadores del sistema — se agregan aqui al crearlos
INDICADORES = [
    "Panel de Control",
    "Merma",
    "Tiempos de Paros",
]
