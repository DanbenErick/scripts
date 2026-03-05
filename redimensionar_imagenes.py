#!/usr/bin/env python3
"""
🖼️ Redimensionar Imágenes en Lote
Usa Pillow para redimensionar, comprimir, y convertir imágenes.
"""

import os
import sys
from pathlib import Path

try:
    from PIL import Image
    PILLOW_DISPONIBLE = True
except ImportError:
    PILLOW_DISPONIBLE = False

IMAGE_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.bmp', '.gif', '.webp', '.tiff', '.tif'}

PRESETS = {
    "1": ("ancho",  "📐 Por ancho (mantener proporción)",  "Ej: 1920px, 1080px, 800px"),
    "2": ("alto",   "📐 Por alto (mantener proporción)",   "Ej: 1080px, 720px"),
    "3": ("fijo",   "📐 Dimensiones fijas",                "Ej: 1920x1080, 800x600"),
    "4": ("porcen", "📐 Por porcentaje",                   "Ej: 50%, 75%"),
}


def format_size(size_bytes):
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.2f} TB"


def redimensionar(img, modo, valor):
    """Redimensiona una imagen según el modo."""
    w, h = img.size

    if modo == "ancho":
        new_w = valor
        new_h = int(h * (valor / w))
    elif modo == "alto":
        new_h = valor
        new_w = int(w * (valor / h))
    elif modo == "fijo":
        new_w, new_h = valor
    elif modo == "porcen":
        new_w = int(w * valor / 100)
        new_h = int(h * valor / 100)
    else:
        return img

    return img.resize((new_w, new_h), Image.LANCZOS)


def main():
    print("═" * 55)
    print("  🖼️  REDIMENSIONAR IMÁGENES EN LOTE")
    print("═" * 55)

    if not PILLOW_DISPONIBLE:
        print("\n❌ La librería 'Pillow' no está instalada.")
        print("   Instálala con: pip install Pillow")
        return

    ruta = input("\n📂 Ruta del archivo o carpeta: ").strip().strip('"').strip("'")

    if not os.path.exists(ruta):
        print(f"❌ '{ruta}' no existe.")
        return

    # Recopilar imágenes
    if os.path.isfile(ruta):
        imagenes = [Path(ruta)]
    else:
        imagenes = sorted([
            f for f in Path(ruta).iterdir()
            if f.is_file() and f.suffix.lower() in IMAGE_EXTENSIONS
        ])

    if not imagenes:
        print("⚠️ No se encontraron imágenes.")
        return

    print(f"\n🖼️  {len(imagenes)} imagen(es) encontrada(s).")

    # Modo de redimensión
    print("\n📐 MODO DE REDIMENSIÓN:")
    print("─" * 40)
    for key, (_, label, ejemplo) in PRESETS.items():
        print(f"  {key}. {label}")
        print(f"     {ejemplo}")
    print("─" * 40)

    modo_input = input("\n👉 Modo (1-4): ").strip()
    if modo_input not in PRESETS:
        print("❌ Opción no válida.")
        return

    modo = PRESETS[modo_input][0]

    # Pedir valor
    try:
        if modo == "ancho":
            valor = int(input("📐 Ancho en píxeles: ").strip())
        elif modo == "alto":
            valor = int(input("📐 Alto en píxeles: ").strip())
        elif modo == "fijo":
            dims = input("📐 Dimensiones (ej: 1920x1080): ").strip()
            parts = dims.lower().split("x")
            valor = (int(parts[0]), int(parts[1]))
        elif modo == "porcen":
            valor = int(input("📐 Porcentaje (ej: 50): ").strip())
    except (ValueError, IndexError):
        print("❌ Valor no válido.")
        return

    # Calidad JPEG
    calidad = input("🎨 Calidad JPEG/WEBP (1-100, default: 85): ").strip()
    calidad = int(calidad) if calidad.isdigit() else 85

    # Formato de salida
    print("\n📄 FORMATO DE SALIDA:")
    print("  1. Mantener original")
    print("  2. JPG")
    print("  3. PNG")
    print("  4. WEBP")
    fmt_input = input("👉 Formato (default: 1): ").strip()
    formato_salida = {
        "2": ".jpg", "3": ".png", "4": ".webp"
    }.get(fmt_input, None)

    # Carpeta de salida
    if os.path.isfile(ruta):
        carpeta_salida = os.path.dirname(ruta)
    else:
        carpeta_salida = os.path.join(ruta, "REDIMENSIONADO")
        os.makedirs(carpeta_salida, exist_ok=True)

    print(f"\n💾 Salida: {carpeta_salida}")
    print(f"⏳ Procesando...\n")

    exitosos = 0
    fallidos = 0

    for i, img_path in enumerate(imagenes, 1):
        nombre = img_path.name
        try:
            img = Image.open(img_path)
            original_size = img.size

            img_resized = redimensionar(img, modo, valor)
            new_size = img_resized.size

            # Determinar extensión de salida
            ext = formato_salida if formato_salida else img_path.suffix.lower()
            nombre_salida = f"{img_path.stem}{ext}"
            output_path = Path(carpeta_salida) / nombre_salida

            # Convertir modo si es necesario
            if ext in ('.jpg', '.jpeg') and img_resized.mode in ('RGBA', 'P'):
                img_resized = img_resized.convert('RGB')

            # Guardar
            save_kwargs = {}
            if ext in ('.jpg', '.jpeg', '.webp'):
                save_kwargs['quality'] = calidad
                save_kwargs['optimize'] = True
            elif ext == '.png':
                save_kwargs['optimize'] = True

            img_resized.save(output_path, **save_kwargs)
            img.close()

            file_size = format_size(output_path.stat().st_size)
            print(f"  [{i}/{len(imagenes)}] ✅ {nombre} "
                  f"({original_size[0]}x{original_size[1]} → {new_size[0]}x{new_size[1]}) "
                  f"— {file_size}")
            exitosos += 1

        except Exception as e:
            print(f"  [{i}/{len(imagenes)}] ❌ {nombre} — {e}")
            fallidos += 1

    print(f"\n{'═' * 55}")
    print(f"  ✅ {exitosos} procesada(s)  |  ❌ {fallidos} fallida(s)")
    print(f"{'═' * 55}")


if __name__ == "__main__":
    main()
