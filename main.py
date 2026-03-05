#!/usr/bin/env python3
"""
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  🧰  CENTRO DE HERRAMIENTAS — Scripts de Erick
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  Centraliza todos los scripts en un solo lugar.
  Ejecuta: python main.py
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""

import os
import sys
import importlib.util

# Directorio donde están los scripts
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

# ═══════════════════════════════════════════════════════════════
# REGISTRO DE HERRAMIENTAS
# ═══════════════════════════════════════════════════════════════

HERRAMIENTAS = [
    # ── 📁 ARCHIVOS Y CARPETAS ──
    {"nombre": "📂 Organizar Carpeta",       "descripcion": "Organiza archivos por tipo y/o fecha",               "archivo": "organizar_carpeta.py",      "categoria": "ARCHIVOS"},
    {"nombre": "🔍 Buscar Duplicados",       "descripcion": "Encuentra archivos duplicados por hash SHA-256",     "archivo": "buscar_duplicados.py",      "categoria": "ARCHIVOS"},
    {"nombre": "📛 Renombrar en Lote",       "descripcion": "Renombra archivos con 8 patrones diferentes",        "archivo": "renombrar_lote.py",         "categoria": "ARCHIVOS"},
    {"nombre": "📋 Inventario de Carpeta",   "descripcion": "Genera reporte CSV detallado de archivos",           "archivo": "inventario_carpeta.py",     "categoria": "ARCHIVOS"},
    {"nombre": "🔐 Encriptar/Desencriptar",  "descripcion": "Encripta archivos con contraseña (AES-256)",         "archivo": "encriptar.py",              "categoria": "ARCHIVOS"},
    # ── 🎬 MULTIMEDIA ──
    {"nombre": "🎥 Comprimir Videos",        "descripcion": "Comprime con H.265 (CPU o GPU Intel QSV)",           "archivo": "comprimir_videos.py",       "categoria": "MULTIMEDIA"},
    {"nombre": "✂️  Recortar Videos",         "descripcion": "Recorta a 9:16, 1:1, 4:5 (TikTok, Reels)",          "archivo": "recortar.py",               "categoria": "MULTIMEDIA"},
    {"nombre": "🎵 Extraer Audio",           "descripcion": "Extrae audio de videos (MP3, AAC, WAV, FLAC)",       "archivo": "extraer_audio.py",          "categoria": "MULTIMEDIA"},
    {"nombre": "🖼️  Redimensionar Imágenes",  "descripcion": "Redimensiona en lote con calidad configurable",      "archivo": "redimensionar_imagenes.py", "categoria": "MULTIMEDIA"},
    {"nombre": "🔄 Convertir Formatos",      "descripcion": "Convierte imágenes y videos entre formatos",         "archivo": "convertir_formatos.py",     "categoria": "MULTIMEDIA"},
    # ── 📄 OFIMÁTICA ──
    {"nombre": "📊 Excel a PDF",             "descripcion": "Convierte Excel/ODS a PDF (Office o LibreOffice)",   "archivo": "excel_a_pdf.py",            "categoria": "OFIMATICA"},
    {"nombre": "🔗 Unir/Dividir PDFs",       "descripcion": "Combina o divide archivos PDF",                      "archivo": "unir_dividir_pdfs.py",      "categoria": "OFIMATICA"},
    # ── 🧪 GENERADORES ──
    {"nombre": "🪪 Generar DNIs",            "descripcion": "Genera DNIs aleatorios y exporta a CSV",             "archivo": "generar_dni.py",            "categoria": "GENERADORES"},
    {"nombre": "👤 Generar Nombres",         "descripcion": "Genera nombres en formato APELLIDO Nombre a CSV",    "archivo": "generar_nombres.py",        "categoria": "GENERADORES"},
]


# ═══════════════════════════════════════════════════════════════
# FUNCIONES
# ═══════════════════════════════════════════════════════════════

def limpiar_pantalla():
    """Limpia la terminal"""
    os.system('cls' if os.name == 'nt' else 'clear')


def cargar_y_ejecutar(nombre_archivo):
    """Carga un script dinámicamente y ejecuta su función main()"""
    ruta = os.path.join(SCRIPT_DIR, nombre_archivo)

    if not os.path.exists(ruta):
        print(f"\n❌ No se encontró el archivo: {nombre_archivo}")
        print(f"   Ruta esperada: {ruta}")
        return

    try:
        # Cargar el módulo dinámicamente
        nombre_modulo = nombre_archivo.replace(".py", "")
        spec = importlib.util.spec_from_file_location(nombre_modulo, ruta)
        modulo = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(modulo)

        # Ejecutar la función main() del módulo
        if hasattr(modulo, 'main'):
            print(f"\n{'━' * 60}")
            print(f"  ▶️  Ejecutando: {nombre_archivo}")
            print(f"{'━' * 60}\n")
            modulo.main()
        else:
            print(f"\n⚠️ El archivo '{nombre_archivo}' no tiene función main()")

    except KeyboardInterrupt:
        print("\n\n⚠️ Script interrumpido por el usuario.")
    except Exception as e:
        print(f"\n❌ Error al ejecutar '{nombre_archivo}': {e}")


def mostrar_menu():
    """Muestra el menú principal organizado por categorías"""
    limpiar_pantalla()
    print(f"{'═' * 60}")
    print(f"  🧰  CENTRO DE HERRAMIENTAS")
    print(f"{'═' * 60}")

    categorias_labels = {
        "ARCHIVOS":    "📁 ARCHIVOS Y CARPETAS",
        "MULTIMEDIA":  "🎬 MULTIMEDIA",
        "OFIMATICA":   "📄 OFIMÁTICA",
        "GENERADORES": "🧪 GENERADORES",
    }

    categoria_actual = None
    for i, herramienta in enumerate(HERRAMIENTAS, 1):
        cat = herramienta.get("categoria", "")
        if cat != categoria_actual:
            categoria_actual = cat
            label = categorias_labels.get(cat, cat)
            print(f"\n  {'─' * 45}")
            print(f"  {label}")
            print(f"  {'─' * 45}")

        num = f"{i:2d}"
        print(f"  {num}. {herramienta['nombre']}")
        print(f"      {herramienta['descripcion']}")

    print(f"\n  {'─' * 45}")
    print(f"   0. ❌ Salir")
    print(f"{'═' * 60}")


# ═══════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════

def main():
    while True:
        mostrar_menu()

        try:
            total = len(HERRAMIENTAS)
            opcion = input(f"\n👉 Selecciona una herramienta (0-{total}): ").strip()

            if opcion == '0':
                limpiar_pantalla()
                print("\n👋 ¡Hasta luego!\n")
                break

            if opcion.isdigit() and 1 <= int(opcion) <= len(HERRAMIENTAS):
                herramienta = HERRAMIENTAS[int(opcion) - 1]
                cargar_y_ejecutar(herramienta['archivo'])
            else:
                print("\n⚠️ Opción no válida. Intenta de nuevo.")

        except KeyboardInterrupt:
            limpiar_pantalla()
            print("\n👋 ¡Hasta luego!\n")
            break

        # Pausa antes de volver al menú
        print()
        input("🔙 Presiona Enter para volver al menú...")


if __name__ == "__main__":
    main()
