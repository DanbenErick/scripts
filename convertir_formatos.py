#!/usr/bin/env python3
"""
🔄 Convertir Formatos de Archivo
Convierte entre formatos de imagen y video en lote.
"""

import os
import subprocess
import sys
from pathlib import Path

try:
    from PIL import Image
    PILLOW_DISPONIBLE = True
except ImportError:
    PILLOW_DISPONIBLE = False

IMAGE_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.bmp', '.gif', '.webp', '.tiff', '.tif', '.ico'}
VIDEO_EXTENSIONS = {'.mp4', '.mkv', '.avi', '.mov', '.wmv', '.flv', '.webm', '.m4v', '.mpeg', '.mpg', '.3gp', '.ts'}

CONVERSIONES_IMAGEN = {
    "1": (".jpg",  "JPG  — Comprimido con pérdida, universal"),
    "2": (".png",  "PNG  — Sin pérdida, soporta transparencia"),
    "3": (".webp", "WEBP — Moderno, excelente compresión"),
    "4": (".bmp",  "BMP  — Sin compresión"),
    "5": (".gif",  "GIF  — Animaciones, 256 colores"),
    "6": (".tiff", "TIFF — Alta calidad, uso profesional"),
    "7": (".ico",  "ICO  — Iconos"),
}

CONVERSIONES_VIDEO = {
    "1": (".mp4",  "MP4  — Universal, H.264",          {"codec": "libx264", "preset": "medium", "crf": "23"}),
    "2": (".mkv",  "MKV  — Flexible, múltiples streams", {"codec": "copy", "preset": None, "crf": None}),
    "3": (".avi",  "AVI  — Clásico, compatible",        {"codec": "libxvid", "preset": None, "crf": None}),
    "4": (".webm", "WEBM — Web, VP9",                   {"codec": "libvpx-vp9", "preset": None, "crf": "30"}),
    "5": (".mov",  "MOV  — Apple QuickTime",            {"codec": "libx264", "preset": "medium", "crf": "23"}),
}


def check_ffmpeg():
    try:
        subprocess.run(['ffmpeg', '-version'], capture_output=True, check=True)
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False


def format_size(size_bytes):
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.2f} TB"


def convertir_imagen(input_path, output_path, calidad=85):
    """Convierte una imagen usando Pillow."""
    img = Image.open(input_path)
    ext = output_path.suffix.lower()

    if ext in ('.jpg', '.jpeg') and img.mode in ('RGBA', 'P'):
        img = img.convert('RGB')

    save_kwargs = {}
    if ext in ('.jpg', '.jpeg', '.webp'):
        save_kwargs['quality'] = calidad
        save_kwargs['optimize'] = True
    elif ext == '.png':
        save_kwargs['optimize'] = True

    img.save(output_path, **save_kwargs)
    img.close()


def convertir_video(input_path, output_path, config):
    """Convierte un video usando FFmpeg."""
    cmd = ['ffmpeg', '-hide_banner', '-i', str(input_path)]

    if config["codec"] == "copy":
        cmd += ['-c', 'copy']
    else:
        cmd += ['-c:v', config["codec"]]
        if config.get("preset"):
            cmd += ['-preset', config["preset"]]
        if config.get("crf"):
            cmd += ['-crf', config["crf"]]
        cmd += ['-c:a', 'aac', '-b:a', '192k']

    cmd += ['-y', str(output_path)]

    result = subprocess.run(cmd, capture_output=True, text=True)
    return result.returncode == 0


def main():
    print("═" * 55)
    print("  🔄 CONVERTIR FORMATOS DE ARCHIVO")
    print("═" * 55)

    # Tipo de conversión
    print("\n  1. 🖼️  Convertir imágenes")
    print("  2. 🎬 Convertir videos")
    print("─" * 40)

    tipo = input("\n👉 Tipo (1 o 2): ").strip()

    if tipo == "1":
        # ── IMÁGENES ──
        if not PILLOW_DISPONIBLE:
            print("\n❌ Librería 'Pillow' no instalada. pip install Pillow")
            return

        ruta = input("\n📂 Ruta del archivo o carpeta: ").strip().strip('"').strip("'")
        if not os.path.exists(ruta):
            print(f"❌ '{ruta}' no existe.")
            return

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

        print(f"\n🖼️  {len(imagenes)} imagen(es).")

        print("\n📄 FORMATO DE SALIDA:")
        print("─" * 40)
        for key, (ext, desc) in CONVERSIONES_IMAGEN.items():
            print(f"  {key}. {desc}")
        print("─" * 40)

        fmt = input("\n👉 Formato: ").strip()
        if fmt not in CONVERSIONES_IMAGEN:
            print("❌ Opción no válida.")
            return

        ext_salida = CONVERSIONES_IMAGEN[fmt][0]
        calidad_str = input("🎨 Calidad (1-100, default: 85): ").strip()
        calidad = int(calidad_str) if calidad_str.isdigit() else 85

        if os.path.isfile(ruta):
            carpeta_salida = os.path.dirname(ruta)
        else:
            carpeta_salida = os.path.join(ruta, f"CONVERTIDO_{ext_salida[1:].upper()}")
            os.makedirs(carpeta_salida, exist_ok=True)

        print(f"\n⏳ Convirtiendo a {ext_salida.upper()}...\n")
        exitosos = 0
        fallidos = 0

        for i, img in enumerate(imagenes, 1):
            output = Path(carpeta_salida) / f"{img.stem}{ext_salida}"
            try:
                convertir_imagen(img, output, calidad)
                size = format_size(output.stat().st_size)
                print(f"  [{i}/{len(imagenes)}] ✅ {img.name} → {output.name} ({size})")
                exitosos += 1
            except Exception as e:
                print(f"  [{i}/{len(imagenes)}] ❌ {img.name} — {e}")
                fallidos += 1

        print(f"\n{'═' * 55}")
        print(f"  ✅ {exitosos} convertida(s)  |  ❌ {fallidos} fallida(s)")
        print(f"{'═' * 55}")

    elif tipo == "2":
        # ── VIDEOS ──
        if not check_ffmpeg():
            print("\n❌ FFmpeg no está instalado.")
            return

        ruta = input("\n📂 Ruta del video o carpeta: ").strip().strip('"').strip("'")
        if not os.path.exists(ruta):
            print(f"❌ '{ruta}' no existe.")
            return

        if os.path.isfile(ruta):
            videos = [Path(ruta)]
        else:
            videos = sorted([
                f for f in Path(ruta).iterdir()
                if f.is_file() and f.suffix.lower() in VIDEO_EXTENSIONS
            ])

        if not videos:
            print("⚠️ No se encontraron videos.")
            return

        print(f"\n🎬 {len(videos)} video(s).")

        print("\n📄 FORMATO DE SALIDA:")
        print("─" * 40)
        for key, (ext, desc, _) in CONVERSIONES_VIDEO.items():
            print(f"  {key}. {desc}")
        print("─" * 40)

        fmt = input("\n👉 Formato: ").strip()
        if fmt not in CONVERSIONES_VIDEO:
            print("❌ Opción no válida.")
            return

        ext_salida, _, config = CONVERSIONES_VIDEO[fmt]

        if os.path.isfile(ruta):
            carpeta_salida = os.path.dirname(ruta)
        else:
            carpeta_salida = os.path.join(ruta, f"CONVERTIDO_{ext_salida[1:].upper()}")
            os.makedirs(carpeta_salida, exist_ok=True)

        print(f"\n⏳ Convirtiendo a {ext_salida.upper()}...\n")
        exitosos = 0
        fallidos = 0

        for i, video in enumerate(videos, 1):
            output = Path(carpeta_salida) / f"{video.stem}{ext_salida}"
            print(f"  [{i}/{len(videos)}] 🎬 {video.name}...", end=" ", flush=True)

            if output.exists():
                print("⏭️ ya existe")
                continue

            if convertir_video(video, output, config):
                size = format_size(output.stat().st_size)
                print(f"✅ ({size})")
                exitosos += 1
            else:
                print("❌ Error")
                fallidos += 1

        print(f"\n{'═' * 55}")
        print(f"  ✅ {exitosos} convertido(s)  |  ❌ {fallidos} fallido(s)")
        print(f"{'═' * 55}")

    else:
        print("❌ Opción no válida.")


if __name__ == "__main__":
    main()
