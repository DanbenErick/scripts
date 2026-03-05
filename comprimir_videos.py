#!/usr/bin/env python3
"""
Script de Compresión de Video - VERSIÓN OPTIMIZADA para Intel i7 11gen + Iris Xe
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Dos modos de compresión:
  🚀 RÁPIDO (Intel QSV)  → Usa la GPU Iris Xe, 3-5x más rápido, buena calidad
  💎 CALIDAD (libx265)   → Usa CPU al máximo, mejor compresión posible

Características:
  ✅ Barra de progreso funcional en tiempo real
  ✅ Todos los núcleos de CPU dedicados (modo calidad)
  ✅ Aceleración por hardware Intel QSV (modo rápido)
  ✅ Encoding 10-bit para eliminar banding
  ✅ Preserva subtítulos y metadatos
  ✅ Auto-detección de encoders disponibles
"""

import subprocess
import os
import sys
import time
import shutil
from pathlib import Path

# ═══════════════════════════════════════════════════════════════
# CONFIGURACIÓN
# ═══════════════════════════════════════════════════════════════

VIDEO_EXTENSIONS = {'.mp4', '.mkv', '.avi', '.mov', '.wmv', '.flv', '.webm', '.m4v', '.mpeg', '.mpg', '.3gp'}

# Modo CALIDAD: CPU (libx265) — Máxima compresión
CONFIG_QUALITY = {
    'codec': 'libx265',
    'crf': 23,
    'preset': 'slow',
    'pix_fmt': 'yuv420p10le',  # 10-bit: elimina banding en degradados
    'extra_params': 'aq-mode=3:rd=4:psy-rd=1.0:rdoq-level=2',  # Tuning avanzado
    'label': '💎 CALIDAD (CPU libx265)',
}

# Modo RÁPIDO: GPU Intel QSV — 3-5x más rápido
CONFIG_FAST = {
    'codec': 'hevc_qsv',
    'global_quality': 25,  # Similar a CRF 23 en libx265
    'preset': 'slower',    # QSV presets: veryfast, faster, fast, medium, slow, slower, veryslow
    'pix_fmt': 'p010le',   # 10-bit para QSV
    'label': '🚀 RÁPIDO (GPU Intel QSV)',
}

# Modo VAAPI: Alternativa GPU si QSV falla
CONFIG_VAAPI = {
    'codec': 'hevc_vaapi',
    'qp': 25,
    'label': '🖥️ GPU (VAAPI)',
}

# Audio
AUDIO_CONFIG = {
    'codec': 'aac',
    'bitrate': '192k',
}


# ═══════════════════════════════════════════════════════════════
# UTILIDADES
# ═══════════════════════════════════════════════════════════════

def check_ffmpeg():
    """Verifica si FFmpeg está instalado"""
    try:
        subprocess.run(['ffmpeg', '-version'], capture_output=True, check=True)
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False


def detect_encoders():
    """Detecta qué encoders HEVC están disponibles"""
    available = []
    try:
        result = subprocess.run(
            ['ffmpeg', '-encoders'],
            capture_output=True, text=True
        )
        output = result.stdout + result.stderr
        if 'hevc_qsv' in output:
            available.append('hevc_qsv')
        if 'hevc_vaapi' in output:
            available.append('hevc_vaapi')
        if 'libx265' in output:
            available.append('libx265')
    except Exception:
        available.append('libx265')
    return available


def test_qsv_available():
    """Verifica que QSV realmente funcione (no solo que esté listado)"""
    try:
        result = subprocess.run(
            ['ffmpeg', '-hide_banner', '-init_hw_device', 'qsv=qsv:hw',
             '-f', 'lavfi', '-i', 'nullsrc=s=256x256:d=0.1',
             '-c:v', 'hevc_qsv', '-f', 'null', '-'],
            capture_output=True, text=True, timeout=10
        )
        return result.returncode == 0
    except Exception:
        return False


def test_vaapi_available():
    """Verifica que VAAPI realmente funcione"""
    try:
        # Buscar dispositivo de render
        render_device = '/dev/dri/renderD128'
        if not os.path.exists(render_device):
            return False
        result = subprocess.run(
            ['ffmpeg', '-hide_banner',
             '-init_hw_device', f'vaapi=va:{render_device}',
             '-f', 'lavfi', '-i', 'nullsrc=s=256x256:d=0.1',
             '-vf', 'format=nv12,hwupload',
             '-c:v', 'hevc_vaapi', '-f', 'null', '-'],
            capture_output=True, text=True, timeout=10
        )
        return result.returncode == 0
    except Exception:
        return False


def get_video_duration(filepath):
    """Obtiene la duración del video en segundos"""
    try:
        cmd = [
            'ffprobe', '-v', 'quiet', '-print_format', 'json',
            '-show_format', str(filepath)
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode == 0:
            import json
            data = json.loads(result.stdout)
            return float(data.get('format', {}).get('duration', 0))
    except Exception:
        pass
    return 0


def get_video_info_detailed(filepath):
    """Obtiene información detallada del video"""
    try:
        cmd = [
            'ffprobe', '-v', 'quiet', '-print_format', 'json',
            '-show_format', '-show_streams', str(filepath)
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode == 0:
            import json
            data = json.loads(result.stdout)
            info = {}
            # Buscar stream de video
            for stream in data.get('streams', []):
                if stream.get('codec_type') == 'video':
                    info['width'] = stream.get('width', '?')
                    info['height'] = stream.get('height', '?')
                    info['codec'] = stream.get('codec_name', '?')
                    info['bit_depth'] = stream.get('bits_per_raw_sample', '8')
                    fps_str = stream.get('r_frame_rate', '30/1')
                    try:
                        n, d = map(int, fps_str.split('/'))
                        info['fps'] = round(n / d, 2) if d else 30
                    except:
                        info['fps'] = 30
                    break
            # Subtítulos
            info['has_subs'] = any(
                s.get('codec_type') == 'subtitle'
                for s in data.get('streams', [])
            )
            # Duración
            info['duration'] = float(data.get('format', {}).get('duration', 0))
            return info
    except Exception:
        pass
    return None


def format_size(size_bytes):
    """Formatea bytes a formato legible"""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.2f} TB"


def format_time(seconds):
    """Formatea segundos a HH:MM:SS"""
    if seconds <= 0:
        return "--:--"
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    if h > 0:
        return f"{h:02d}:{m:02d}:{s:02d}"
    return f"{m:02d}:{s:02d}"


def format_duration(seconds):
    """Formatea duración del video"""
    if seconds <= 0:
        return "desconocida"
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    if h > 0:
        return f"{h}h {m}m {s}s"
    if m > 0:
        return f"{m}m {s}s"
    return f"{s}s"


def draw_progress_bar(percentage, speed="", eta="", elapsed=""):
    """Dibuja una barra de progreso visual en la terminal"""
    term_width = shutil.get_terminal_size((80, 20)).columns
    bar_width = min(35, term_width - 45)

    filled = int(bar_width * percentage / 100)
    bar = "█" * filled + "░" * (bar_width - filled)

    # Construir línea
    parts = [f"\r  ⏳ [{bar}] {percentage:5.1f}%"]
    if speed and speed != 'N/A':
        parts.append(f"⚡{speed}")
    if eta:
        parts.append(f"ETA:{eta}")
    if elapsed:
        parts.append(f"🕐{elapsed}")

    output = "  ".join(parts)
    output = output[:term_width - 1].ljust(term_width - 1)

    sys.stdout.write(output)
    sys.stdout.flush()


# ═══════════════════════════════════════════════════════════════
# COMPRESIÓN
# ═══════════════════════════════════════════════════════════════

def build_ffmpeg_cmd(input_path, output_path, mode='quality'):
    """Construye el comando FFmpeg según el modo seleccionado"""
    cmd = ['ffmpeg', '-hide_banner']

    if mode == 'qsv':
        # ──── Intel QSV (GPU) ────
        cmd += [
            '-hwaccel', 'qsv',
            '-hwaccel_output_format', 'qsv',
            '-i', str(input_path),
            '-c:v', CONFIG_FAST['codec'],
            '-global_quality', str(CONFIG_FAST['global_quality']),
            '-preset', CONFIG_FAST['preset'],
            '-look_ahead', '1',           # Mejora calidad mirando frames adelante
            '-look_ahead_depth', '40',
        ]

    elif mode == 'vaapi':
        # ──── VAAPI (GPU alternativa) ────
        render_device = '/dev/dri/renderD128'
        cmd += [
            '-vaapi_device', render_device,
            '-i', str(input_path),
            '-vf', 'format=nv12,hwupload',
            '-c:v', CONFIG_VAAPI['codec'],
            '-qp', str(CONFIG_VAAPI['qp']),
        ]

    else:
        # ──── libx265 (CPU máxima calidad) ────
        cpu_count = os.cpu_count() or 4
        x265_params = (
            f"pools={cpu_count}:frame-threads={cpu_count}"
            f":{CONFIG_QUALITY['extra_params']}"
        )
        cmd += [
            '-i', str(input_path),
            '-c:v', CONFIG_QUALITY['codec'],
            '-crf', str(CONFIG_QUALITY['crf']),
            '-preset', CONFIG_QUALITY['preset'],
            '-pix_fmt', CONFIG_QUALITY['pix_fmt'],
            '-threads', '0',
            '-x265-params', x265_params,
        ]

    # ──── Audio ────
    cmd += [
        '-c:a', AUDIO_CONFIG['codec'],
        '-b:a', AUDIO_CONFIG['bitrate'],
    ]

    # ──── Subtítulos y metadatos ────
    cmd += [
        '-c:s', 'mov_text',          # Copiar subtítulos (formato MP4)
        '-map', '0',                   # Mapear todos los streams
        '-map_metadata', '0',          # Preservar metadatos
        '-movflags', '+faststart',     # Optimizado para streaming
        '-tag:v', 'hvc1',             # Compatibilidad Apple
        '-y',                          # Sobrescribir
        '-progress', 'pipe:1',         # Progreso a stdout
        '-nostats',
        str(output_path)
    ]

    return cmd


def compress_video_with_progress(input_path, output_path, mode='quality'):
    """Comprime un video con barra de progreso en tiempo real"""
    duration = get_video_duration(input_path)
    cmd = build_ffmpeg_cmd(input_path, output_path, mode)

    try:
        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            universal_newlines=True
        )

        start_time = time.time()
        current_time_us = 0
        speed_str = ""

        while True:
            line = process.stdout.readline()
            if not line and process.poll() is not None:
                break

            line = line.strip()

            if line.startswith('out_time_us='):
                try:
                    current_time_us = int(line.split('=')[1])
                except (ValueError, IndexError):
                    pass

            elif line.startswith('speed='):
                speed_str = line.split('=')[1].strip()

            elif line.startswith('progress='):
                if duration > 0:
                    current_seconds = current_time_us / 1_000_000
                    percentage = min((current_seconds / duration) * 100, 100.0)
                    elapsed = time.time() - start_time

                    eta_str = "--:--"
                    if percentage > 0:
                        remaining = (elapsed / (percentage / 100)) - elapsed
                        eta_str = format_time(remaining)

                    draw_progress_bar(
                        percentage,
                        speed=speed_str,
                        eta=eta_str,
                        elapsed=format_time(elapsed)
                    )

                if line == 'progress=end':
                    elapsed = time.time() - start_time
                    draw_progress_bar(100.0, speed=speed_str, eta="00:00", elapsed=format_time(elapsed))
                    print()

        process.wait()

        if duration <= 0:
            elapsed = time.time() - start_time
            print(f"  ⏳ Completado en {format_time(elapsed)}")

        # Si falló, intentar leer stderr para diagnóstico
        if process.returncode != 0:
            stderr = process.stderr.read()
            # Si modo GPU falló, reportar para retry
            if mode in ('qsv', 'vaapi') and ('Error' in stderr or 'error' in stderr):
                return False, "gpu_error"
            return False, stderr[-200:] if stderr else "desconocido"

        return True, None

    except Exception as e:
        return False, str(e)


# ═══════════════════════════════════════════════════════════════
# PROCESAMIENTO
# ═══════════════════════════════════════════════════════════════

def process_folder(input_folder, output_folder=None, mode='quality'):
    """Procesa todos los videos de una carpeta"""
    input_path = Path(input_folder)

    if not input_path.exists():
        print(f"❌ La carpeta '{input_folder}' no existe")
        return

    if output_folder is None:
        output_path = input_path / "COMPRIMIDO"
    else:
        output_path = Path(output_folder)

    output_path.mkdir(exist_ok=True)

    videos = sorted([
        f for f in input_path.iterdir()
        if f.is_file() and f.suffix.lower() in VIDEO_EXTENSIONS
    ])

    if not videos:
        print(f"⚠️ No se encontraron videos en '{input_folder}'")
        return

    cpu_count = os.cpu_count() or 4
    mode_label = {
        'quality': CONFIG_QUALITY['label'],
        'qsv': CONFIG_FAST['label'],
        'vaapi': CONFIG_VAAPI['label'],
    }.get(mode, 'Desconocido')

    print(f"\n{'═' * 60}")
    print(f"  📁 Carpeta: {input_folder}")
    print(f"  📊 Videos: {len(videos)}")
    print(f"  💾 Salida: {output_path}")
    print(f"  🔧 Modo: {mode_label}")
    if mode == 'quality':
        print(f"  🖥️  CPU: {cpu_count} núcleos (todos dedicados)")
        print(f"  ⚙️  CRF: {CONFIG_QUALITY['crf']} | Preset: {CONFIG_QUALITY['preset']} | 10-bit")
    elif mode == 'qsv':
        print(f"  🖥️  GPU: Intel Iris Xe (Quick Sync)")
        print(f"  ⚙️  Quality: {CONFIG_FAST['global_quality']} | Preset: {CONFIG_FAST['preset']}")
    print(f"{'═' * 60}")

    total_original = 0
    total_compressed = 0
    processed = 0
    failed = 0
    skipped = 0

    videos_to_process = []

    for video in videos:
        output_file = output_path / f"{video.stem}_compressed.mp4"
        if output_file.exists():
            skipped += 1
            continue
        original_size = video.stat().st_size
        videos_to_process.append((video, output_file, original_size))

    if skipped > 0:
        print(f"\n⏭️  {skipped} video(s) ya comprimido(s), se omiten.")

    if not videos_to_process:
        print("\n✅ Todos los videos ya estaban comprimidos.")
        return

    total_count = len(videos_to_process)
    print(f"\n🚀 Comprimiendo {total_count} video(s)...")
    print("─" * 60)

    global_start = time.time()

    for i, (video, output_file, original_size) in enumerate(videos_to_process, 1):
        # Info del video
        info = get_video_info_detailed(video)
        print(f"\n[{i}/{total_count}] 🎬 {video.name}")
        print(f"  📦 {format_size(original_size)}", end="")
        if info:
            print(f" | {info['width']}x{info['height']} | {info['fps']}fps | {info['codec']}", end="")
            print(f" | {format_duration(info['duration'])}", end="")
            if info.get('has_subs'):
                print(f" | 📝 subs", end="")
        print()

        success, error = compress_video_with_progress(video, output_file, mode)

        # Si GPU falló, reintentar con CPU
        if not success and mode in ('qsv', 'vaapi') and error == "gpu_error":
            print(f"  ⚠️ GPU falló, reintentando con CPU (libx265)...")
            if output_file.exists():
                output_file.unlink()
            success, error = compress_video_with_progress(video, output_file, 'quality')

        if success and output_file.exists():
            compressed_size = output_file.stat().st_size
            total_original += original_size
            total_compressed += compressed_size
            reduction = ((original_size - compressed_size) / original_size) * 100

            # Color del resultado según reducción
            if reduction >= 50:
                emoji = "🔥"
            elif reduction >= 30:
                emoji = "✅"
            else:
                emoji = "👍"

            print(f"  {emoji} {format_size(original_size)} → {format_size(compressed_size)} "
                  f"(↓{reduction:.1f}%)")
            processed += 1
        else:
            print(f"  ❌ Error al comprimir")
            if error and error != "gpu_error":
                print(f"     {error[:100]}")
            if output_file.exists():
                output_file.unlink()
            failed += 1

    global_elapsed = time.time() - global_start

    # ──── Resumen final ────
    print(f"\n{'═' * 60}")
    print(f"  📊 RESUMEN")
    print(f"{'═' * 60}")
    print(f"  ⏱️  Tiempo total: {format_time(global_elapsed)}")
    print(f"  ✅ Comprimidos: {processed}")
    if skipped > 0:
        print(f"  ⏭️  Omitidos: {skipped}")
    if failed > 0:
        print(f"  ❌ Fallidos: {failed}")
    if total_original > 0 and total_compressed > 0:
        total_reduction = ((total_original - total_compressed) / total_original) * 100
        print(f"  📦 Original:   {format_size(total_original)}")
        print(f"  💾 Comprimido: {format_size(total_compressed)}")
        print(f"  📉 Reducción:  {total_reduction:.1f}%")
        print(f"  🎯 Ahorrado:   {format_size(total_original - total_compressed)}")
    print(f"{'═' * 60}")


# ═══════════════════════════════════════════════════════════════
# MENÚ PRINCIPAL
# ═══════════════════════════════════════════════════════════════

def main():
    cpu_count = os.cpu_count() or 4

    print(f"{'═' * 60}")
    print(f"  🎥 COMPRESOR DE VIDEO — Intel i7 + Iris Xe Optimizado")
    print(f"  CPU: {cpu_count} núcleos | Codec: H.265/HEVC | 10-bit")
    print(f"{'═' * 60}")

    if not check_ffmpeg():
        print("\n❌ FFmpeg no está instalado")
        print("   Instala con: sudo apt install ffmpeg")
        input("\nPresiona Enter para salir...")
        sys.exit(1)

    print("✅ FFmpeg detectado")

    # Detectar encoders disponibles
    print("\n🔍 Detectando encoders de hardware...")
    encoders = detect_encoders()

    qsv_works = False
    vaapi_works = False

    if 'hevc_qsv' in encoders:
        print("  ⏳ Probando Intel QSV...", end=" ", flush=True)
        qsv_works = test_qsv_available()
        print("✅ Disponible" if qsv_works else "❌ No funcional")

    if 'hevc_vaapi' in encoders and not qsv_works:
        print("  ⏳ Probando VAAPI...", end=" ", flush=True)
        vaapi_works = test_vaapi_available()
        print("✅ Disponible" if vaapi_works else "❌ No funcional")

    if 'libx265' in encoders:
        print("  ✅ libx265 (CPU) — Siempre disponible")

    # ──── Selección de modo ────
    print("\n🎯 MODO DE COMPRESIÓN:")
    print("─" * 40)

    modes = []
    modes.append(('quality', f"💎 CALIDAD MÁXIMA (CPU x265)\n"
                              f"     Mejor compresión, más lento\n"
                              f"     CRF 23 | preset slow | 10-bit"))
    if qsv_works:
        modes.append(('qsv', f"🚀 RÁPIDO (GPU Intel QSV)\n"
                              f"     3-5x más rápido, buena calidad\n"
                              f"     Usa Iris Xe, libera la CPU"))
    if vaapi_works and not qsv_works:
        modes.append(('vaapi', f"🖥️ GPU (VAAPI)\n"
                                f"     Aceleración por hardware"))

    for i, (_, label) in enumerate(modes, 1):
        print(f"  {i}. {label}")

    print(f"  0. ❌ Salir")
    print("─" * 40)

    try:
        mode_choice = input("\n👉 Modo de compresión: ").strip()

        if mode_choice == '0':
            print("👋 ¡Hasta luego!")
            return

        if mode_choice.isdigit() and 1 <= int(mode_choice) <= len(modes):
            selected_mode = modes[int(mode_choice) - 1][0]
        else:
            print("❌ Opción no válida")
            return

        # ──── Selección de carpeta ────
        default_folders = [
            os.path.expanduser("~/Vídeos/video_1"),
        ]

        print("\n📂 CARPETAS:")
        print("─" * 40)

        for i, folder in enumerate(default_folders, 1):
            if os.path.exists(folder):
                videos_count = len([
                    f for f in Path(folder).iterdir()
                    if f.is_file() and f.suffix.lower() in VIDEO_EXTENSIONS
                ])
                total_size = sum(
                    f.stat().st_size for f in Path(folder).iterdir()
                    if f.is_file() and f.suffix.lower() in VIDEO_EXTENSIONS
                )
                print(f"  {i}. {folder}")
                print(f"     {videos_count} videos | {format_size(total_size)}")
            else:
                print(f"  {i}. {folder} (no existe)")

        print(f"  {len(default_folders) + 1}. 📁 Ingresar ruta personalizada")
        print(f"  0. ❌ Salir")
        print("─" * 40)

        choice = input("\n👉 Carpeta: ").strip()

        if choice == '0':
            print("👋 ¡Hasta luego!")
            return

        if choice == str(len(default_folders) + 1):
            folder = input("📁 Ruta: ").strip().strip('"')
        elif choice.isdigit() and 1 <= int(choice) <= len(default_folders):
            folder = default_folders[int(choice) - 1]
        else:
            print("❌ Opción no válida")
            return

        if not os.path.exists(folder):
            print(f"❌ La carpeta '{folder}' no existe")
            return

        # Carpeta de salida
        print("\n📤 SALIDA:")
        print("  1. Subcarpeta 'COMPRIMIDO' (dentro del origen)")
        print("  2. Otra carpeta")

        output_choice = input("\n👉 Salida (1 o 2): ").strip()
        output_folder = None
        if output_choice == '2':
            output_folder = input("📁 Ruta de salida: ").strip().strip('"')

        # Confirmar
        mode_name = dict(modes)[selected_mode].split('\n')[0].strip()
        print(f"\n{'─' * 40}")
        print(f"  📁 Carpeta: {folder}")
        print(f"  🔧 Modo: {mode_name}")
        print(f"{'─' * 40}")
        confirm = input("👉 ¿Iniciar compresión? (s/n): ").strip().lower()

        if confirm in ['s', 'si', 'yes', 'y']:
            process_folder(folder, output_folder, selected_mode)
        else:
            print("❌ Operación cancelada")

    except KeyboardInterrupt:
        print("\n\n❌ Cancelado por el usuario")


if __name__ == "__main__":
    main()
    input("\n\nPresiona Enter para salir...")
