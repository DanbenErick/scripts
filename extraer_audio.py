#!/usr/bin/env python3
"""
🎵 Extraer Audio de Videos
Usa FFmpeg para extraer pistas de audio en MP3, AAC, WAV, etc.
"""

import subprocess
import os
import sys
import time
from pathlib import Path

VIDEO_EXTENSIONS = {'.mp4', '.mkv', '.avi', '.mov', '.wmv', '.flv', '.webm', '.m4v', '.mpeg', '.mpg', '.3gp'}

FORMATOS_AUDIO = {
    "1": ("mp3",  "MP3 (más compatible, buena calidad)", {"codec": "libmp3lame", "bitrate": "192k"}),
    "2": ("aac",  "AAC (mejor calidad, menor tamaño)",   {"codec": "aac", "bitrate": "192k"}),
    "3": ("wav",  "WAV (sin pérdida, tamaño grande)",     {"codec": "pcm_s16le", "bitrate": None}),
    "4": ("flac", "FLAC (sin pérdida, comprimido)",       {"codec": "flac", "bitrate": None}),
    "5": ("ogg",  "OGG Vorbis",                           {"codec": "libvorbis", "bitrate": "192k"}),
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


def format_time(seconds):
    if seconds <= 0:
        return "--:--"
    m = int(seconds // 60)
    s = int(seconds % 60)
    return f"{m:02d}:{s:02d}"


def extraer_audio(video_path, output_path, formato_config):
    """Extrae audio de un video."""
    codec = formato_config["codec"]
    bitrate = formato_config["bitrate"]

    cmd = [
        'ffmpeg', '-hide_banner', '-i', str(video_path),
        '-vn',  # sin video
        '-c:a', codec,
    ]
    if bitrate:
        cmd += ['-b:a', bitrate]

    cmd += ['-y', str(output_path)]

    try:
        result = subprocess.run(cmd, capture_output=True, text=True)
        return result.returncode == 0, result.stderr[-200:] if result.returncode != 0 else None
    except Exception as e:
        return False, str(e)


def main():
    print("═" * 55)
    print("  🎵 EXTRAER AUDIO DE VIDEOS")
    print("═" * 55)

    if not check_ffmpeg():
        print("\n❌ FFmpeg no está instalado.")
        print("   Descárgalo de: https://ffmpeg.org/download.html")
        return

    # Pedir ruta
    ruta = input("\n📂 Ruta del video o carpeta: ").strip().strip('"').strip("'")

    if not os.path.exists(ruta):
        print(f"❌ '{ruta}' no existe.")
        return

    # Recopilar videos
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

    print(f"\n🎬 {len(videos)} video(s) encontrado(s).")

    # Formato de salida
    print("\n🎵 FORMATO DE AUDIO:")
    print("─" * 40)
    for key, (ext, desc, _) in FORMATOS_AUDIO.items():
        print(f"  {key}. {desc} (.{ext})")
    print("─" * 40)

    formato_input = input("\n👉 Formato (1-5, default: 1): ").strip()
    if not formato_input:
        formato_input = "1"
    if formato_input not in FORMATOS_AUDIO:
        print("❌ Opción no válida.")
        return

    ext_salida, _, config = FORMATOS_AUDIO[formato_input]

    # Carpeta de salida
    if os.path.isfile(ruta):
        carpeta_salida = os.path.dirname(ruta)
    else:
        carpeta_salida = os.path.join(ruta, "AUDIO_EXTRAIDO")
        os.makedirs(carpeta_salida, exist_ok=True)

    print(f"\n💾 Salida: {carpeta_salida}")
    print(f"⏳ Extrayendo audio...\n")

    exitosos = 0
    fallidos = 0
    start = time.time()

    for i, video in enumerate(videos, 1):
        nombre_salida = f"{video.stem}.{ext_salida}"
        output_path = Path(carpeta_salida) / nombre_salida

        print(f"  [{i}/{len(videos)}] 🎬 {video.name}", end="")

        if output_path.exists():
            print(" → ⏭️ ya existe")
            continue

        success, error = extraer_audio(video, output_path, config)

        if success and output_path.exists():
            tamano = format_size(output_path.stat().st_size)
            print(f" → ✅ {nombre_salida} ({tamano})")
            exitosos += 1
        else:
            print(f" → ❌ Error")
            if error:
                print(f"       {error[:100]}")
            fallidos += 1

    elapsed = time.time() - start

    print(f"\n{'═' * 55}")
    print(f"  ⏱️  Tiempo: {format_time(elapsed)}")
    print(f"  ✅ {exitosos} extraído(s)  |  ❌ {fallidos} fallido(s)")
    print(f"{'═' * 55}")


if __name__ == "__main__":
    main()
