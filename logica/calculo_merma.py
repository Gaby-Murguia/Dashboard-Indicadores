"""
Calculos y metricas para el indicador de Merma
"""
import pandas as pd

def calcular_totales(df: pd.DataFrame) -> dict:
    """Calcula valores totales del conjunto de datos"""
    if df.empty:
        return {
            "registros": 0,
            "kg_total": 0.0,
            "costo_total": 0.0,
            "promedio_kg": 0.0
        }
    
    return {
        "registros": len(df),
        "kg_total": round(df["cantidad_kg"].sum(), 2),
        "costo_total": round((df["cantidad_kg"] * df["costo_unitario"]).sum(), 2),
        "promedio_kg": round(df["cantidad_kg"].mean(), 2)
    }

def agrupar_por_tipo(df: pd.DataFrame) -> pd.DataFrame:
    """Agrupa merma por tipo de desperdicio"""
    if df.empty:
        return pd.DataFrame(columns=["tipo_merma", "cantidad_kg"])
    return df.groupby("tipo_merma")["cantidad_kg"].sum().reset_index()

def agrupar_por_linea(df: pd.DataFrame) -> pd.DataFrame:
    """Agrupa merma por linea de produccion"""
    if df.empty:
        return pd.DataFrame(columns=["linea", "cantidad_kg"])
    return df.groupby("linea")["cantidad_kg"].sum().reset_index()
