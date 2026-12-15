"""
Cargador de Indicadores de Manufactura
✅ Opción de salir en TODO los pasos
"""
import os
import sys
from datetime import datetime
import json

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from config import CARPETA_SALIDA, TIPOS_INDICADORES

import json


def guardar_fecha_actualizacion(tipo_indicador, anio):
    """Guarda el JSON de última actualización usando CARPETA_SALIDA y TIPOS_INDICADORES de config.py"""
    cfg_indicador = TIPOS_INDICADORES.get(tipo_indicador)
    if not cfg_indicador:
        return

    carpeta_destino = os.path.normpath(
        os.path.join(CARPETA_SALIDA, cfg_indicador["carpeta_destino"])
    )
    nombre_json = f"ultima_actualizacion_{tipo_indicador.lower()}.json"
    ruta_json = os.path.join(carpeta_destino, nombre_json)

    datos = {
        "indicador": tipo_indicador,
        "anio_actualizado": str(anio),
        "ultima_actualizacion": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

    try:
        os.makedirs(carpeta_destino, exist_ok=True)
        with open(ruta_json, "w", encoding="utf-8") as f:
            json.dump(datos, f, ensure_ascii=False, indent=2)
        print(f"🕒 Fecha registrada en: {ruta_json}")
    except Exception as e:
        print(f"⚠️ No se pudo guardar el registro de fecha: {e}")


def imprimir_titulo():
    print("\n" + "╔" + "═" * 62 + "╗")
    print("║" + " " * 18 + "🏭 INDICADORES DE MANUFACTURA" + " " * 15 + "║")
    print("╚" + "═" * 62 + "╝")


def solicitar_anio():
    print("    📌 Actualización de archivos de resumen para DASHBOARD")
    print("─" * 64 + "\n")
    
    while True:
        print("💡 Escribe:  [0] o SALIR  → para cerrar el programa\n")
        anio = input("👉 Escribe el año que deseas actualizar (ej: 2026): ").strip()
        
        if anio.upper() in ["0", "SALIR", "X", "S"]:
            print("\n👋 Programa finalizado")
            return None
        
        if anio.isdigit() and len(anio) == 4:
            return anio
        print("⚠️ Por favor, escribe un año válido de 4 dígitos o escribe SALIR para cerrar\n")


def buscar_archivos_por_anio(anio):
    archivos_encontrados = []
    
    if not os.path.exists(CARPETA_SALIDA):
        print(f"\n⚠️ No existe la carpeta: {CARPETA_SALIDA}")
        return archivos_encontrados
    
    print(f"\n🔍 Buscando archivos para el año {anio}...\n")
    
    for clave, config in TIPOS_INDICADORES.items():
        carpeta_indicador = os.path.normpath(os.path.join(CARPETA_SALIDA, config["carpeta_destino"]))
        
        if not os.path.exists(carpeta_indicador):
            continue
        
        for archivo in os.listdir(carpeta_indicador):
            if anio in archivo and archivo.lower().endswith(".xlsx"):
                if archivo.startswith("~$"):
                    continue
                
                ruta_completa = os.path.join(carpeta_indicador, archivo)
                
                archivos_encontrados.append({
                    "nombre_archivo": archivo,
                    "tipo_indicador": clave,
                    "carpeta": config["carpeta_destino"],
                    "ruta_completa": ruta_completa,
                    "config": config
                })
    
    return archivos_encontrados


def mostrar_menu_archivos(archivos):
    if not archivos:
        print(f"📭 No se encontraron archivos de resumen para este año")
        return None
    
    print("📋 ARCHIVOS DISPONIBLES:")
    print("─" * 64)
    
    for i, info_archivo in enumerate(archivos, 1):
        print(f"   {i}. 📄 {info_archivo['nombre_archivo']}")
        print(f"      📂 {info_archivo['carpeta']}")
    
    print("\n💡 Escribe:  [0] o SALIR  → para volver / cerrar\n")
    print("─" * 64)
    
    while True:
        sel = input("👉 Selecciona el archivo a actualizar: ").strip()
        
        if sel.upper() in ["0", "SALIR", "X", "S"]:
            return None
        
        if sel.isdigit():
            idx = int(sel) - 1
            if 0 <= idx < len(archivos):
                return archivos[idx]
        
        print(f"⚠️ Escribe un número entre 1 y {len(archivos)} o 0 para salir\n")


def mostrar_barra_progreso(porcentaje, mensaje, longitud=40):
    llenado = int(longitud * porcentaje)
    barra = "█" * llenado + "░" * (longitud - llenado)
    porcentaje_str = f"{int(porcentaje * 100):3d}%"
    print(f"\r  {mensaje:<45} [{barra}] {porcentaje_str}", end="", flush=True)
    if porcentaje >= 1.0:
        print()


def ejecutar_actualizacion(archivo_info, anio):
    config = archivo_info["config"]
    
    ruta_origen = config["ruta_origen"].format(anio=anio)
    nombre_origen = config["nombre_archivo_origen"].format(anio=anio)
    ruta_completa_origen = os.path.normpath(os.path.join(ruta_origen, nombre_origen))
    ruta_completa_resumen = archivo_info["ruta_completa"]
    
    print("=" * 60 + "\n")
    
    if not os.path.exists(ruta_completa_origen):
        print("❌ No se encuentra el archivo de origen")
        return False
    
    try:
        modulo = __import__(config["lector"], fromlist=["extraer_datos"])
    except Exception as e:
        print(f"❌ No se pudo cargar el lector: {e}")
        return False
    
    print("🔄 Iniciando actualización...")
    mostrar_barra_progreso(0.2, "Llamando al lector de datos...")
    
    try:
        resultado = modulo.extraer_datos(ruta_completa_origen, ruta_completa_resumen, anio)
        mostrar_barra_progreso(1.0, "Completado")
        
        if resultado:
            guardar_fecha_actualizacion(
                tipo_indicador=archivo_info["tipo_indicador"],
                anio=anio
            )
            print("\n✅ ¡ACTUALIZACIÓN COMPLETADA!")
        else:
            print("\n⚠️ Error de Actualización!!!")
        
        return True
        
    except Exception as e:
        mostrar_barra_progreso(1.0, "Error")
        print(f"\n❌ Error: {str(e)}")
        return False


def menu_final():
    print("\n" + "─" * 64)
    print("¿Qué deseas hacer ahora?")
    print("   1. 🔙 Volver al inicio")
    print("   0. ❌ Salir")
    print("─" * 64 + "\n")
    
    while True:
        opcion = input("👉 Selecciona una opción: ").strip()
        
        if opcion == "1":
            return True
        elif opcion in ["0", "SALIR", "X", "S"]:
            print("\n👋 ¡Hasta luego!")
            return False
        else:
            print("⚠️ Opción no válida. Intenta de nuevo o escribe 0 para salir\n")


# ==================================================
# PROGRAMA PRINCIPAL
# ==================================================

if __name__ == "__main__":
    while True:
        try:
            imprimir_titulo()
            
            anio = solicitar_anio()
            if not anio:
                break
            
            archivos = buscar_archivos_por_anio(anio)
            archivo_seleccionado = mostrar_menu_archivos(archivos)
            
            if not archivo_seleccionado:
                print("\n🔙 Volviendo al inicio...")
                continue
            
            ejecutar_actualizacion(archivo_seleccionado, anio)
            
            if not menu_final():
                break
                
        except KeyboardInterrupt:
            print("\n\n⏸️ Proceso interrumpido")
            break
        except Exception as e:
            print(f"\n\n❌ Error inesperado: {str(e)}")
            import traceback
            traceback.print_exc()
            print("\n💡 Escribe 0 o SALIR para cerrar el programa\n")
            input("Presiona Enter para continuar...")
    
    input("Presiona Enter para cerrar...")
