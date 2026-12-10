"""
Módulo lector de fechas de última actualización para el Dashboard
"""
import json
import os
from datetime import datetime
from config import CARPETA_MERMA

DIAS_ES = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
MESES_ES = [
    "enero", "febrero", "marzo", "abril", "mayo", "junio",
    "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"
]

CARPETAS_INDICADORES = {
    "merma": CARPETA_MERMA,
}

def obtener_fecha_actualizacion(indicador: str) -> str:
    """Lee 'ultima_actualizacion_<indicador>.json' y devuelve la fecha formateada en español."""
    clave = indicador.strip().lower()
    carpeta = CARPETAS_INDICADORES.get(clave)
    if not carpeta:
        return "Sin ruta configurada"

    ruta_json = os.path.join(carpeta, f"ultima_actualizacion_{clave}.json")
    if not os.path.exists(ruta_json):
        return "Sin registro de actualización"

    try:
        with open(ruta_json, "r", encoding="utf-8") as f:
            datos = json.load(f)

        dt = datetime.strptime(datos["ultima_actualizacion"], "%Y-%m-%d %H:%M:%S")
        return (
            f"{DIAS_ES[dt.weekday()]}, {dt.day:02d} de {MESES_ES[dt.month - 1]} "
            f"de {dt.year} — {dt.strftime('%H:%M:%S')}"
        )
    except Exception:
        return "Error al leer fecha"
