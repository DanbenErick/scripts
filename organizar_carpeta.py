import os
import shutil
import sys
from collections import defaultdict
from datetime import datetime

# ============================================================
#  Organizador de Carpetas — Por Tipo y/o Fecha
#  Uso: python organizar_carpeta.py
# ============================================================

# ═══════════════════════════════════════════════════════════════
# CATEGORÍAS DETALLADAS
# ═══════════════════════════════════════════════════════════════

CATEGORIAS = {
    # 🖼️ Imágenes
    "Imagenes": {
        ".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg",
        ".webp", ".ico", ".tiff", ".tif", ".raw", ".heic", ".heif",
    },
    # 🎬 Videos
    "Videos": {
        ".mp4", ".avi", ".mkv", ".mov", ".wmv", ".flv",
        ".webm", ".m4v", ".mpg", ".mpeg", ".3gp", ".ts",
    },
    # 🎵 Audio
    "Audio": {
        ".mp3", ".wav", ".flac", ".aac", ".ogg", ".wma",
        ".m4a", ".opus", ".aiff", ".mid", ".midi",
    },

    # ── Ofimática (desglosado) ──
    # 📝 Word
    "Ofimatica/Word": {
        ".doc", ".docx", ".odt", ".rtf",
    },
    # 📊 Excel
    "Ofimatica/Excel": {
        ".xls", ".xlsx", ".ods", ".csv",
    },
    # 📽️ PowerPoint
    "Ofimatica/PowerPoint": {
        ".ppt", ".pptx", ".odp",
    },
    # 📕 PDF
    "Ofimatica/PDF": {
        ".pdf",
    },
    # 📄 Texto
    "Ofimatica/Texto": {
        ".txt", ".epub", ".md", ".log",
    },

    # 📦 Comprimidos
    "Comprimidos": {
        ".zip", ".rar", ".7z", ".tar", ".gz", ".bz2",
        ".xz", ".iso", ".cab",
    },
    # 💻 Código
    "Codigo": {
        ".py", ".js", ".ts", ".jsx", ".tsx", ".html", ".css",
        ".java", ".c", ".cpp", ".h", ".cs", ".go", ".rb",
        ".php", ".swift", ".kt", ".rs", ".sql", ".sh", ".bat",
        ".json", ".xml", ".yaml", ".yml", ".toml", ".ini", ".cfg",
    },
    # 🖋️ Fuentes
    "Fuentes": {
        ".ttf", ".otf", ".woff", ".woff2", ".eot",
    },
    # 🛠️ Ejecutables / Instaladores
    "Ejecutables": {
        ".exe", ".msi", ".apk", ".dmg", ".deb", ".rpm", ".app",
    },
    # 🎨 Diseño
    "Diseno": {
        ".psd", ".ai", ".sketch", ".fig", ".xd", ".indd",
        ".blend", ".obj", ".fbx", ".stl",
    },
    # 💾 Bases de Datos
    "Bases_de_Datos": {
        ".db", ".sqlite", ".sqlite3", ".mdb", ".accdb",
    },
}

# Modos de organización
MODOS = {
    "1": ("tipo",  "📂 Por tipo de archivo",
          "Clasifica en carpetas: Imagenes, Videos, Ofimatica/Word, etc."),
    "2": ("fecha", "📅 Por fecha de modificación",
          "Clasifica en carpetas: 2026/Enero, 2026/Febrero, etc."),
    "3": ("ambos", "📂📅 Tipo + Fecha",
          "Combina ambos: Imagenes/2026-Enero, Ofimatica/Word/2025-Marzo, etc."),
}

MESES = {
    1: "01-Enero", 2: "02-Febrero", 3: "03-Marzo", 4: "04-Abril",
    5: "05-Mayo", 6: "06-Junio", 7: "07-Julio", 8: "08-Agosto",
    9: "09-Septiembre", 10: "10-Octubre", 11: "11-Noviembre", 12: "12-Diciembre",
}


# ═══════════════════════════════════════════════════════════════
# FUNCIONES
# ═══════════════════════════════════════════════════════════════

def obtener_categoria(extension):
    """Devuelve la categoría correspondiente a la extensión del archivo."""
    ext = extension.lower()
    for categoria, extensiones in CATEGORIAS.items():
        if ext in extensiones:
            return categoria
    return "Otros"


def obtener_carpeta_fecha(ruta_archivo):
    """Devuelve la subcarpeta de fecha basada en la fecha de modificación."""
    timestamp = os.path.getmtime(ruta_archivo)
    fecha = datetime.fromtimestamp(timestamp)
    return os.path.join(str(fecha.year), MESES[fecha.month])


def obtener_destino(ruta_carpeta, archivo, modo):
    """Calcula la carpeta destino según el modo de organización."""
    ruta_archivo = os.path.join(ruta_carpeta, archivo)
    _, extension = os.path.splitext(archivo)
    categoria = obtener_categoria(extension) if extension else "Otros"

    if modo == "tipo":
        return os.path.join(ruta_carpeta, categoria)
    elif modo == "fecha":
        carpeta_fecha = obtener_carpeta_fecha(ruta_archivo)
        return os.path.join(ruta_carpeta, carpeta_fecha)
    else:  # ambos
        carpeta_fecha = obtener_carpeta_fecha(ruta_archivo)
        return os.path.join(ruta_carpeta, categoria, carpeta_fecha)


def organizar_carpeta(ruta_carpeta, modo="tipo"):
    """Organiza los archivos de la carpeta dada según el modo elegido."""

    if not os.path.exists(ruta_carpeta):
        print(f"❌ Error: La ruta '{ruta_carpeta}' no existe.")
        return
    if not os.path.isdir(ruta_carpeta):
        print(f"❌ Error: '{ruta_carpeta}' no es una carpeta.")
        return

    # Obtener solo los archivos del directorio raíz (sin subcarpetas)
    archivos = [
        f for f in os.listdir(ruta_carpeta)
        if os.path.isfile(os.path.join(ruta_carpeta, f))
    ]

    if not archivos:
        print("📂 La carpeta no contiene archivos sueltos para organizar.")
        return

    modo_label = dict((v[0], v[1]) for v in MODOS.values()).get(modo, modo)
    print(f"\n{'═' * 55}")
    print(f"  📁 Carpeta:  {ruta_carpeta}")
    print(f"  📄 Archivos: {len(archivos)}")
    print(f"  🔧 Modo:     {modo_label}")
    print(f"{'═' * 55}\n")

    resumen = defaultdict(int)
    errores = []

    for archivo in archivos:
        carpeta_destino = obtener_destino(ruta_carpeta, archivo, modo)
        os.makedirs(carpeta_destino, exist_ok=True)

        origen = os.path.join(ruta_carpeta, archivo)
        destino = os.path.join(carpeta_destino, archivo)

        # Si ya existe un archivo con el mismo nombre, renombrar
        if os.path.exists(destino):
            nombre, ext = os.path.splitext(archivo)
            contador = 1
            while os.path.exists(destino):
                nuevo_nombre = f"{nombre} ({contador}){ext}"
                destino = os.path.join(carpeta_destino, nuevo_nombre)
                contador += 1

        try:
            shutil.move(origen, destino)
            # Para el resumen, mostrar la carpeta relativa
            carpeta_rel = os.path.relpath(carpeta_destino, ruta_carpeta)
            resumen[carpeta_rel] += 1
            print(f"  ✅ {archivo}  →  {carpeta_rel}/")
        except Exception as e:
            errores.append((archivo, str(e)))
            print(f"  ❌ Error moviendo '{archivo}': {e}")

    # ── Resumen final ──
    print(f"\n{'═' * 55}")
    print("  📊 RESUMEN DE ORGANIZACIÓN")
    print(f"{'═' * 55}")
    for carpeta, cantidad in sorted(resumen.items()):
        print(f"  📂 {carpeta}: {cantidad} archivo(s)")
    print(f"\n  ✅ Total movidos: {sum(resumen.values())}")
    if errores:
        print(f"  ❌ Errores: {len(errores)}")
    print("═" * 55)


def main():
    print("═" * 55)
    print("  📂 ORGANIZADOR DE CARPETAS")
    print("═" * 55)

    # Pedir ruta
    if len(sys.argv) > 1:
        ruta = sys.argv[1]
    else:
        ruta = input("\n📂 Ruta de la carpeta a organizar: ").strip()
        ruta = ruta.strip('"').strip("'")

    if not os.path.isdir(ruta):
        print(f"\n❌ '{ruta}' no es una carpeta válida.")
        return

    # Pedir modo
    print("\n🔧 MODO DE ORGANIZACIÓN:")
    print("─" * 40)
    for key, (_, label, desc) in MODOS.items():
        print(f"  {key}. {label}")
        print(f"     {desc}")
    print("─" * 40)

    modo_input = input("\n👉 Modo (1-3, default: 1): ").strip()
    if not modo_input:
        modo_input = "1"

    if modo_input not in MODOS:
        print("❌ Opción no válida.")
        return

    modo = MODOS[modo_input][0]

    # Vista previa
    archivos = [f for f in os.listdir(ruta) if os.path.isfile(os.path.join(ruta, f))]
    print(f"\n📋 {len(archivos)} archivos serán organizados.")

    confirmar = input("👉 ¿Continuar? (s/n, default: s): ").strip().lower()
    if confirmar not in ["", "s", "si", "y", "yes"]:
        print("❌ Operación cancelada.")
        return

    organizar_carpeta(ruta, modo)


if __name__ == "__main__":
    main()
