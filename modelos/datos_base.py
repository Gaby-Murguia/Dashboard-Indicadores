"""
Gestion de fuentes de datos — rutas compatibles con .exe
"""
import os
import pandas as pd
from config import RUTA_DATOS

def obtener_ruta_archivo(nombre_archivo: str) -> str:
    """Devuelve la ruta completa al archivo de datos"""
    return os.path.join(RUTA_DATOS, nombre_archivo)

def cargar_csv(nombre_archivo: str) -> pd.DataFrame:
    """Carga un archivo CSV desde la carpeta de datos"""
    ruta = obtener_ruta_archivo(nombre_archivo)
    if os.path.exists(ruta):
        return pd.read_csv(ruta, encoding="utf-8-sig")
    return pd.DataFrame()

def guardar_csv(df: pd.DataFrame, nombre_archivo: str) -> bool:
    """Guarda un DataFrame en CSV de forma segura"""
    try:
        ruta = obtener_ruta_archivo(nombre_archivo)
        df.to_csv(ruta, index=False, encoding="utf-8-sig")
        return True
    except Exception:
        return False
