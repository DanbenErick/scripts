#!/usr/bin/env python3
"""
🧰 Centro de Herramientas — Web UI
Flask backend que expone cada herramienta como API REST.
Ejecuta: python app.py
"""

import os
import sys
import json
import hashlib
import threading
import tkinter as tk
from tkinter import filedialog
from pathlib import Path
from datetime import datetime
from collections import defaultdict
from flask import Flask, render_template, request, jsonify

# Directorio base de scripts
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(__name__)


# ═══════════════════════════════════════════════════════════════
# UTILIDADES
# ═══════════════════════════════════════════════════════════════

def format_size(size_bytes):
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.2f} TB"


def seleccionar_carpeta_dialog():
    """Abre diálogo nativo de selección de carpeta en un hilo separado."""
    result = {"path": ""}

    def _dialog():
        root = tk.Tk()
        root.withdraw()
        root.attributes('-topmost', True)
        path = filedialog.askdirectory(title="Seleccionar carpeta")
        result["path"] = path if path else ""
        root.destroy()

    thread = threading.Thread(target=_dialog)
    thread.start()
    thread.join(timeout=60)
    return result["path"]


def seleccionar_archivo_dialog(filetypes=None):
    """Abre diálogo nativo de selección de archivo."""
    result = {"path": ""}

    def _dialog():
        root = tk.Tk()
        root.withdraw()
        root.attributes('-topmost', True)
        ft = filetypes or [("Todos", "*.*")]
        path = filedialog.askopenfilename(title="Seleccionar archivo", filetypes=ft)
        result["path"] = path if path else ""
        root.destroy()

    thread = threading.Thread(target=_dialog)
    thread.start()
    thread.join(timeout=60)
    return result["path"]


# ═══════════════════════════════════════════════════════════════
# RUTAS PRINCIPALES
# ═══════════════════════════════════════════════════════════════

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/seleccionar-carpeta", methods=["POST"])
def api_seleccionar_carpeta():
    path = seleccionar_carpeta_dialog()
    return jsonify({"path": path})


@app.route("/api/seleccionar-archivo", methods=["POST"])
def api_seleccionar_archivo():
    data = request.json or {}
    tipos = data.get("filetypes", None)
    ft = None
    if tipos:
        ft = [(t.get("label", ""), t.get("pattern", "*.*")) for t in tipos]
    path = seleccionar_archivo_dialog(ft)
    return jsonify({"path": path})


# ═══════════════════════════════════════════════════════════════
# 1. ORGANIZAR CARPETA
# ═══════════════════════════════════════════════════════════════

CATEGORIAS_ARCHIVOS = {
    "Imagenes": {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp", ".ico", ".tiff", ".tif", ".raw", ".heic", ".heif"},
    "Videos": {".mp4", ".avi", ".mkv", ".mov", ".wmv", ".flv", ".webm", ".m4v", ".mpg", ".mpeg", ".3gp", ".ts"},
    "Audio": {".mp3", ".wav", ".flac", ".aac", ".ogg", ".wma", ".m4a", ".opus", ".aiff", ".mid", ".midi"},
    "Ofimatica/Word": {".doc", ".docx", ".odt", ".rtf"},
    "Ofimatica/Excel": {".xls", ".xlsx", ".ods", ".csv"},
    "Ofimatica/PowerPoint": {".ppt", ".pptx", ".odp"},
    "Ofimatica/PDF": {".pdf"},
    "Ofimatica/Texto": {".txt", ".epub", ".md", ".log"},
    "Comprimidos": {".zip", ".rar", ".7z", ".tar", ".gz", ".bz2", ".xz", ".iso", ".cab"},
    "Codigo": {".py", ".js", ".ts", ".jsx", ".tsx", ".html", ".css", ".java", ".c", ".cpp", ".h", ".cs", ".go", ".rb", ".php", ".swift", ".kt", ".rs", ".sql", ".sh", ".bat", ".json", ".xml", ".yaml", ".yml", ".toml", ".ini", ".cfg"},
    "Fuentes": {".ttf", ".otf", ".woff", ".woff2", ".eot"},
    "Ejecutables": {".exe", ".msi", ".apk", ".dmg", ".deb", ".rpm", ".app"},
    "Diseno": {".psd", ".ai", ".sketch", ".fig", ".xd", ".indd", ".blend", ".obj", ".fbx", ".stl"},
    "Bases_de_Datos": {".db", ".sqlite", ".sqlite3", ".mdb", ".accdb"},
}

MESES = {1: "01-Enero", 2: "02-Febrero", 3: "03-Marzo", 4: "04-Abril", 5: "05-Mayo", 6: "06-Junio",
         7: "07-Julio", 8: "08-Agosto", 9: "09-Septiembre", 10: "10-Octubre", 11: "11-Noviembre", 12: "12-Diciembre"}


def obtener_categoria(ext):
    ext = ext.lower()
    for cat, exts in CATEGORIAS_ARCHIVOS.items():
        if ext in exts:
            return cat
    return "Otros"


@app.route("/api/organizar", methods=["POST"])
def api_organizar():
    import shutil
    data = request.json
    ruta = data.get("ruta", "")
    modo = data.get("modo", "tipo")

    if not os.path.isdir(ruta):
        return jsonify({"error": f"'{ruta}' no es una carpeta válida."}), 400

    archivos = [f for f in os.listdir(ruta) if os.path.isfile(os.path.join(ruta, f))]
    if not archivos:
        return jsonify({"error": "La carpeta no contiene archivos sueltos."}), 400

    resumen = defaultdict(int)
    logs = []

    for archivo in archivos:
        ruta_archivo = os.path.join(ruta, archivo)
        _, ext = os.path.splitext(archivo)
        categoria = obtener_categoria(ext) if ext else "Otros"

        if modo == "tipo":
            carpeta_dest = os.path.join(ruta, categoria)
        elif modo == "fecha":
            ts = os.path.getmtime(ruta_archivo)
            fecha = datetime.fromtimestamp(ts)
            carpeta_dest = os.path.join(ruta, str(fecha.year), MESES[fecha.month])
        else:
            ts = os.path.getmtime(ruta_archivo)
            fecha = datetime.fromtimestamp(ts)
            carpeta_dest = os.path.join(ruta, categoria, str(fecha.year), MESES[fecha.month])

        os.makedirs(carpeta_dest, exist_ok=True)
        destino = os.path.join(carpeta_dest, archivo)

        if os.path.exists(destino):
            nombre, ext2 = os.path.splitext(archivo)
            c = 1
            while os.path.exists(destino):
                destino = os.path.join(carpeta_dest, f"{nombre} ({c}){ext2}")
                c += 1

        try:
            shutil.move(ruta_archivo, destino)
            rel = os.path.relpath(carpeta_dest, ruta)
            resumen[rel] += 1
            logs.append({"file": archivo, "dest": rel, "status": "ok"})
        except Exception as e:
            logs.append({"file": archivo, "dest": "", "status": "error", "error": str(e)})

    return jsonify({
        "total": sum(resumen.values()),
        "resumen": dict(sorted(resumen.items())),
        "logs": logs
    })


# ═══════════════════════════════════════════════════════════════
# 2. BUSCAR DUPLICADOS
# ═══════════════════════════════════════════════════════════════

@app.route("/api/duplicados", methods=["POST"])
def api_duplicados():
    data = request.json
    ruta = data.get("ruta", "")
    incluir_sub = data.get("incluir_subcarpetas", True)

    if not os.path.isdir(ruta):
        return jsonify({"error": "Carpeta no válida."}), 400

    # Fase 1: agrupar por tamaño
    por_tamano = defaultdict(list)
    if incluir_sub:
        for dirpath, _, filenames in os.walk(ruta):
            for fn in filenames:
                fp = os.path.join(dirpath, fn)
                try:
                    por_tamano[os.path.getsize(fp)].append(fp)
                except OSError:
                    pass
    else:
        for fn in os.listdir(ruta):
            fp = os.path.join(ruta, fn)
            if os.path.isfile(fp):
                try:
                    por_tamano[os.path.getsize(fp)].append(fp)
                except OSError:
                    pass

    # Fase 2: hash de candidatos
    por_hash = defaultdict(list)
    for size, files in por_tamano.items():
        if len(files) > 1:
            for fp in files:
                try:
                    h = hashlib.sha256()
                    with open(fp, 'rb') as f:
                        for chunk in iter(lambda: f.read(8192), b''):
                            h.update(chunk)
                    por_hash[h.hexdigest()].append(fp)
                except OSError:
                    pass

    duplicados = {h: files for h, files in por_hash.items() if len(files) > 1}

    grupos = []
    espacio_total = 0
    for h, files in duplicados.items():
        size = 0
        try:
            size = os.path.getsize(files[0])
        except OSError:
            pass
        espacio = size * (len(files) - 1)
        espacio_total += espacio
        grupos.append({
            "size": format_size(size),
            "files": [{"path": f, "rel": os.path.relpath(f, ruta)} for f in files],
            "duplicados": len(files) - 1,
        })

    return jsonify({
        "total_grupos": len(grupos),
        "total_duplicados": sum(g["duplicados"] for g in grupos),
        "espacio_recuperable": format_size(espacio_total),
        "grupos": grupos[:50],
    })


# ═══════════════════════════════════════════════════════════════
# 3. RENOMBRAR EN LOTE
# ═══════════════════════════════════════════════════════════════

@app.route("/api/renombrar/preview", methods=["POST"])
def api_renombrar_preview():
    data = request.json
    ruta = data.get("ruta", "")
    modo = data.get("modo", "numerar")
    params = data.get("params", {})
    filtro_ext = data.get("filtro_ext", "")

    if not os.path.isdir(ruta):
        return jsonify({"error": "Carpeta no válida."}), 400

    archivos = sorted([f for f in os.listdir(ruta) if os.path.isfile(os.path.join(ruta, f))])
    if filtro_ext:
        archivos = [f for f in archivos if os.path.splitext(f)[1].lower() == filtro_ext.lower()]

    cambios = []
    for i, archivo in enumerate(archivos, 1):
        nombre, ext = os.path.splitext(archivo)
        nuevo = archivo

        if modo == "numerar":
            base = params.get("base", "archivo")
            digitos = int(params.get("digitos", 3))
            nuevo = f"{base}_{str(i).zfill(digitos)}{ext}"
        elif modo == "prefijo":
            nuevo = f"{params.get('texto', '')}{params.get('sep', '_')}{archivo}"
        elif modo == "sufijo":
            nuevo = f"{nombre}{params.get('sep', '_')}{params.get('texto', '')}{ext}"
        elif modo == "reemplazar":
            nuevo = f"{nombre.replace(params.get('buscar', ''), params.get('reemplazo', ''))}{ext}"
        elif modo == "minusculas":
            nuevo = archivo.lower()
        elif modo == "espacios":
            nuevo = f"{nombre.replace(' ', params.get('reemplazo', '_'))}{ext}"
        elif modo == "fecha":
            fecha = datetime.now().strftime("%Y-%m-%d")
            sep = params.get("sep", "_")
            if params.get("posicion", "prefijo") == "prefijo":
                nuevo = f"{fecha}{sep}{archivo}"
            else:
                nuevo = f"{nombre}{sep}{fecha}{ext}"
        elif modo == "extension":
            new_ext = params.get("extension", ext)
            if not new_ext.startswith("."):
                new_ext = "." + new_ext
            nuevo = f"{nombre}{new_ext}"

        if nuevo != archivo:
            cambios.append({"original": archivo, "nuevo": nuevo})

    return jsonify({"cambios": cambios, "total": len(cambios)})


@app.route("/api/renombrar/aplicar", methods=["POST"])
def api_renombrar_aplicar():
    data = request.json
    ruta = data.get("ruta", "")
    cambios = data.get("cambios", [])

    exitosos = 0
    fallidos = 0
    for c in cambios:
        try:
            os.rename(os.path.join(ruta, c["original"]), os.path.join(ruta, c["nuevo"]))
            exitosos += 1
        except Exception:
            fallidos += 1

    return jsonify({"exitosos": exitosos, "fallidos": fallidos})


# ═══════════════════════════════════════════════════════════════
# 4. INVENTARIO DE CARPETA
# ═══════════════════════════════════════════════════════════════

@app.route("/api/inventario", methods=["POST"])
def api_inventario():
    import csv as csv_mod
    data = request.json
    ruta = data.get("ruta", "")
    incluir_sub = data.get("incluir_subcarpetas", True)
    guardar_csv = data.get("guardar_csv", False)
    nombre_csv = data.get("nombre_csv", "inventario.csv")

    if not os.path.isdir(ruta):
        return jsonify({"error": "Carpeta no válida."}), 400

    archivos = []
    walker = os.walk(ruta) if incluir_sub else [(ruta, [], os.listdir(ruta))]

    for dirpath, _, filenames in walker:
        for fn in filenames:
            fp = os.path.join(dirpath, fn)
            if not os.path.isfile(fp):
                continue
            try:
                stat = os.stat(fp)
                _, ext = os.path.splitext(fn)
                archivos.append({
                    "nombre": fn,
                    "extension": ext.lower() if ext else "(sin ext)",
                    "carpeta": os.path.relpath(dirpath, ruta),
                    "tamano_bytes": stat.st_size,
                    "tamano": format_size(stat.st_size),
                    "fecha_mod": datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M"),
                })
            except OSError:
                pass

    # Estadísticas
    total_size = sum(a["tamano_bytes"] for a in archivos)
    por_ext = defaultdict(lambda: {"count": 0, "size": 0})
    for a in archivos:
        por_ext[a["extension"]]["count"] += 1
        por_ext[a["extension"]]["size"] += a["tamano_bytes"]

    top_ext = sorted(por_ext.items(), key=lambda x: x[1]["count"], reverse=True)[:10]
    top_grandes = sorted(archivos, key=lambda x: x["tamano_bytes"], reverse=True)[:5]

    # Guardar CSV
    csv_path = None
    if guardar_csv:
        csv_path = os.path.join(ruta, nombre_csv)
        with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv_mod.DictWriter(f, fieldnames=["nombre", "extension", "carpeta", "tamano", "fecha_mod"], extrasaction="ignore")
            writer.writeheader()
            for a in archivos:
                writer.writerow(a)

    return jsonify({
        "total_archivos": len(archivos),
        "total_tamano": format_size(total_size),
        "top_extensiones": [{"ext": e, "count": d["count"], "size": format_size(d["size"])} for e, d in top_ext],
        "top_grandes": [{"nombre": a["nombre"], "tamano": a["tamano"]} for a in top_grandes],
        "csv_path": csv_path,
    })


# ═══════════════════════════════════════════════════════════════
# 5. ENCRIPTAR / DESENCRIPTAR
# ═══════════════════════════════════════════════════════════════

@app.route("/api/encriptar", methods=["POST"])
def api_encriptar():
    import base64
    try:
        from cryptography.fernet import Fernet
    except ImportError:
        return jsonify({"error": "Librería 'cryptography' no instalada. pip install cryptography"}), 400

    data = request.json
    ruta = data.get("ruta", "")
    password = data.get("password", "")
    accion = data.get("accion", "encriptar")
    borrar_original = data.get("borrar_original", False)

    if not os.path.exists(ruta):
        return jsonify({"error": "Ruta no existe."}), 400

    key = base64.urlsafe_b64encode(hashlib.sha256(password.encode()).digest())
    fernet = Fernet(key)

    if os.path.isfile(ruta):
        archivos = [ruta]
    else:
        if accion == "encriptar":
            archivos = [os.path.join(ruta, f) for f in os.listdir(ruta)
                        if os.path.isfile(os.path.join(ruta, f)) and not f.endswith(".enc")]
        else:
            archivos = [os.path.join(ruta, f) for f in os.listdir(ruta)
                        if os.path.isfile(os.path.join(ruta, f)) and f.endswith(".enc")]

    logs = []
    for filepath in archivos:
        nombre = os.path.basename(filepath)
        try:
            with open(filepath, 'rb') as f:
                datos = f.read()

            if accion == "encriptar":
                resultado = fernet.encrypt(datos)
                out_path = filepath + ".enc"
            else:
                resultado = fernet.decrypt(datos)
                out_path = filepath[:-4] if filepath.endswith(".enc") else filepath + ".dec"

            with open(out_path, 'wb') as f:
                f.write(resultado)

            size = format_size(os.path.getsize(out_path))
            logs.append({"file": nombre, "output": os.path.basename(out_path), "size": size, "status": "ok"})

            if borrar_original:
                os.remove(filepath)
        except Exception as e:
            msg = "Contraseña incorrecta" if "InvalidToken" in str(type(e).__name__) else str(e)
            logs.append({"file": nombre, "status": "error", "error": msg})

    exitosos = sum(1 for l in logs if l["status"] == "ok")
    fallidos = sum(1 for l in logs if l["status"] == "error")
    return jsonify({"exitosos": exitosos, "fallidos": fallidos, "logs": logs})


# ═══════════════════════════════════════════════════════════════
# 6-7. COMPRIMIR / RECORTAR VIDEOS (delegan al script original)
# ═══════════════════════════════════════════════════════════════

@app.route("/api/comprimir", methods=["POST"])
def api_comprimir():
    import subprocess
    data = request.json
    ruta = data.get("ruta", "")
    modo = data.get("modo", "quality")

    if not os.path.isdir(ruta):
        return jsonify({"error": "Carpeta no válida."}), 400

    VIDEO_EXT = {'.mp4', '.mkv', '.avi', '.mov', '.wmv', '.flv', '.webm', '.m4v', '.mpeg', '.mpg', '.3gp'}
    videos = [f for f in Path(ruta).iterdir() if f.is_file() and f.suffix.lower() in VIDEO_EXT]

    if not videos:
        return jsonify({"error": "No se encontraron videos."}), 400

    output_dir = Path(ruta) / "COMPRIMIDO"
    output_dir.mkdir(exist_ok=True)

    logs = []
    for video in sorted(videos):
        out = output_dir / f"{video.stem}_compressed.mp4"
        if out.exists():
            logs.append({"file": video.name, "status": "skipped"})
            continue

        original_size = video.stat().st_size

        # Construir comando según modo
        if modo == "fast":
            # GPU Intel QSV
            cmd = ['ffmpeg', '-hide_banner', '-hwaccel', 'qsv', '-i', str(video),
                   '-c:v', 'hevc_qsv', '-global_quality', '25', '-preset', 'slower',
                   '-pix_fmt', 'p010le',
                   '-c:a', 'aac', '-b:a', '192k', '-tag:v', 'hvc1',
                   '-movflags', '+faststart', '-y', str(out)]
        elif modo == "vaapi":
            # GPU VAAPI
            cmd = ['ffmpeg', '-hide_banner', '-hwaccel', 'vaapi',
                   '-hwaccel_output_format', 'vaapi',
                   '-i', str(video),
                   '-c:v', 'hevc_vaapi', '-qp', '25',
                   '-c:a', 'aac', '-b:a', '192k', '-tag:v', 'hvc1',
                   '-movflags', '+faststart', '-y', str(out)]
        else:
            # CPU libx265 (quality)
            cmd = ['ffmpeg', '-hide_banner', '-i', str(video),
                   '-c:v', 'libx265', '-crf', '23', '-preset', 'slow',
                   '-pix_fmt', 'yuv420p10le',
                   '-x265-params', 'aq-mode=3:rd=4:psy-rd=1.0:rdoq-level=2',
                   '-c:a', 'aac', '-b:a', '192k', '-tag:v', 'hvc1',
                   '-movflags', '+faststart', '-y', str(out)]

        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode == 0 and out.exists():
            new_size = out.stat().st_size
            reduction = ((original_size - new_size) / original_size) * 100
            logs.append({"file": video.name, "status": "ok",
                         "original": format_size(original_size),
                         "compressed": format_size(new_size),
                         "reduction": f"{reduction:.1f}%"})
        else:
            logs.append({"file": video.name, "status": "error"})

    return jsonify({"logs": logs, "output_dir": str(output_dir)})


@app.route("/api/recortar", methods=["POST"])
def api_recortar():
    import subprocess
    data = request.json
    ruta = data.get("ruta", "")
    ratio = data.get("ratio", "9:16")

    if not os.path.isdir(ruta):
        return jsonify({"error": "Carpeta no válida."}), 400

    ratios = {"9:16": (9, 16), "1:1": (1, 1), "4:5": (4, 5), "16:9": (16, 9), "4:3": (4, 3)}
    target = ratios.get(ratio, (9, 16))

    VIDEO_EXT = {'.mp4', '.mkv', '.avi', '.mov', '.wmv', '.flv', '.webm'}
    videos = [f for f in Path(ruta).iterdir() if f.is_file() and f.suffix.lower() in VIDEO_EXT]

    if not videos:
        return jsonify({"error": "No se encontraron videos."}), 400

    out_dir = Path(ruta) / f"RECORTADO_{ratio.replace(':', 'x')}"
    out_dir.mkdir(exist_ok=True)

    logs = []
    for video in sorted(videos):
        out = out_dir / f"{video.stem}_recortado.mp4"
        if out.exists():
            logs.append({"file": video.name, "status": "skipped"})
            continue

        # Obtener dimensiones
        probe = subprocess.run(['ffprobe', '-v', 'quiet', '-print_format', 'json', '-show_streams', str(video)],
                               capture_output=True, text=True)
        if probe.returncode != 0:
            logs.append({"file": video.name, "status": "error"})
            continue

        info = json.loads(probe.stdout)
        w = h = 0
        for s in info.get("streams", []):
            if s.get("codec_type") == "video":
                w, h = int(s.get("width", 0)), int(s.get("height", 0))
                break

        if w == 0 or h == 0:
            logs.append({"file": video.name, "status": "error"})
            continue

        tw, th = target
        ta = tw / th
        if w / h > ta:
            nw, nh = int(h * ta), h
        else:
            nw, nh = w, int(w / ta)
        nw -= nw % 2
        nh -= nh % 2
        x, y = (w - nw) // 2, (h - nh) // 2

        cmd = ['ffmpeg', '-hide_banner', '-i', str(video),
               '-vf', f'crop={nw}:{nh}:{x}:{y}',
               '-c:v', 'libx264', '-preset', 'ultrafast', '-crf', '18',
               '-c:a', 'copy', '-y', str(out)]

        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode == 0:
            logs.append({"file": video.name, "status": "ok", "dims": f"{w}x{h} → {nw}x{nh}"})
        else:
            logs.append({"file": video.name, "status": "error"})

    return jsonify({"logs": logs, "output_dir": str(out_dir)})


# ═══════════════════════════════════════════════════════════════
# 8. EXTRAER AUDIO
# ═══════════════════════════════════════════════════════════════

@app.route("/api/extraer-audio", methods=["POST"])
def api_extraer_audio():
    import subprocess
    data = request.json
    ruta = data.get("ruta", "")
    formato = data.get("formato", "mp3")

    codecs = {"mp3": "libmp3lame", "aac": "aac", "wav": "pcm_s16le", "flac": "flac", "ogg": "libvorbis"}
    codec = codecs.get(formato, "libmp3lame")

    if not os.path.exists(ruta):
        return jsonify({"error": "Ruta no existe."}), 400

    VIDEO_EXT = {'.mp4', '.mkv', '.avi', '.mov', '.wmv', '.flv', '.webm', '.m4v'}

    if os.path.isfile(ruta):
        videos = [Path(ruta)]
        out_dir = Path(ruta).parent
    else:
        videos = sorted([f for f in Path(ruta).iterdir() if f.is_file() and f.suffix.lower() in VIDEO_EXT])
        out_dir = Path(ruta) / "AUDIO_EXTRAIDO"
        out_dir.mkdir(exist_ok=True)

    if not videos:
        return jsonify({"error": "No se encontraron videos."}), 400

    logs = []
    for video in videos:
        out = out_dir / f"{video.stem}.{formato}"
        if out.exists():
            logs.append({"file": video.name, "status": "skipped"})
            continue

        cmd = ['ffmpeg', '-hide_banner', '-i', str(video), '-vn', '-c:a', codec]
        if formato in ('mp3', 'aac', 'ogg'):
            cmd += ['-b:a', '192k']
        cmd += ['-y', str(out)]

        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode == 0 and out.exists():
            logs.append({"file": video.name, "output": out.name, "size": format_size(out.stat().st_size), "status": "ok"})
        else:
            logs.append({"file": video.name, "status": "error"})

    return jsonify({"logs": logs, "output_dir": str(out_dir)})


# ═══════════════════════════════════════════════════════════════
# 9. REDIMENSIONAR IMÁGENES
# ═══════════════════════════════════════════════════════════════

@app.route("/api/redimensionar", methods=["POST"])
def api_redimensionar():
    try:
        from PIL import Image
    except ImportError:
        return jsonify({"error": "Pillow no instalada. pip install Pillow"}), 400

    data = request.json
    ruta = data.get("ruta", "")
    modo = data.get("modo", "ancho")
    valor = data.get("valor", 800)
    calidad = data.get("calidad", 85)

    IMG_EXT = {'.jpg', '.jpeg', '.png', '.bmp', '.gif', '.webp', '.tiff', '.tif'}

    if os.path.isfile(ruta):
        imagenes = [Path(ruta)]
        out_dir = Path(ruta).parent
    else:
        imagenes = sorted([f for f in Path(ruta).iterdir() if f.is_file() and f.suffix.lower() in IMG_EXT])
        out_dir = Path(ruta) / "REDIMENSIONADO"
        out_dir.mkdir(exist_ok=True)

    if not imagenes:
        return jsonify({"error": "No se encontraron imágenes."}), 400

    logs = []
    for img_path in imagenes:
        try:
            img = Image.open(img_path)
            w, h = img.size

            if modo == "ancho":
                nw, nh = int(valor), int(h * (int(valor) / w))
            elif modo == "alto":
                nw, nh = int(w * (int(valor) / h)), int(valor)
            elif modo == "porcentaje":
                p = int(valor) / 100
                nw, nh = int(w * p), int(h * p)
            else:
                nw, nh = w, h

            resized = img.resize((nw, nh), Image.LANCZOS)
            out = out_dir / img_path.name

            if img_path.suffix.lower() in ('.jpg', '.jpeg') and resized.mode in ('RGBA', 'P'):
                resized = resized.convert('RGB')

            save_kwargs = {}
            if img_path.suffix.lower() in ('.jpg', '.jpeg', '.webp'):
                save_kwargs = {'quality': calidad, 'optimize': True}

            resized.save(out, **save_kwargs)
            img.close()

            logs.append({"file": img_path.name, "status": "ok",
                         "dims": f"{w}x{h} → {nw}x{nh}", "size": format_size(out.stat().st_size)})
        except Exception as e:
            logs.append({"file": img_path.name, "status": "error", "error": str(e)})

    return jsonify({"logs": logs, "output_dir": str(out_dir)})


# ═══════════════════════════════════════════════════════════════
# 10. CONVERTIR FORMATOS
# ═══════════════════════════════════════════════════════════════

@app.route("/api/convertir", methods=["POST"])
def api_convertir():
    data = request.json
    tipo = data.get("tipo", "imagen")
    ruta = data.get("ruta", "")
    formato = data.get("formato", ".jpg")
    calidad = data.get("calidad", 85)

    if not os.path.exists(ruta):
        return jsonify({"error": "Ruta no existe."}), 400

    if tipo == "imagen":
        try:
            from PIL import Image
        except ImportError:
            return jsonify({"error": "Pillow no instalada."}), 400

        IMG_EXT = {'.jpg', '.jpeg', '.png', '.bmp', '.gif', '.webp', '.tiff', '.tif'}
        if os.path.isfile(ruta):
            files = [Path(ruta)]
            out_dir = Path(ruta).parent
        else:
            files = sorted([f for f in Path(ruta).iterdir() if f.is_file() and f.suffix.lower() in IMG_EXT])
            out_dir = Path(ruta) / f"CONVERTIDO_{formato[1:].upper()}"
            out_dir.mkdir(exist_ok=True)

        logs = []
        for f in files:
            try:
                img = Image.open(f)
                if formato in ('.jpg', '.jpeg') and img.mode in ('RGBA', 'P'):
                    img = img.convert('RGB')
                out = out_dir / f"{f.stem}{formato}"
                kwargs = {'quality': calidad, 'optimize': True} if formato in ('.jpg', '.jpeg', '.webp') else {}
                img.save(out, **kwargs)
                img.close()
                logs.append({"file": f.name, "output": out.name, "size": format_size(out.stat().st_size), "status": "ok"})
            except Exception as e:
                logs.append({"file": f.name, "status": "error", "error": str(e)})

        return jsonify({"logs": logs})

    else:
        import subprocess
        VIDEO_EXT = {'.mp4', '.mkv', '.avi', '.mov', '.wmv', '.flv', '.webm', '.m4v'}
        video_codecs = {".mp4": "libx264", ".mkv": "copy", ".avi": "libxvid", ".webm": "libvpx-vp9", ".mov": "libx264"}

        if os.path.isfile(ruta):
            files = [Path(ruta)]
            out_dir = Path(ruta).parent
        else:
            files = sorted([f for f in Path(ruta).iterdir() if f.is_file() and f.suffix.lower() in VIDEO_EXT])
            out_dir = Path(ruta) / f"CONVERTIDO_{formato[1:].upper()}"
            out_dir.mkdir(exist_ok=True)

        codec = video_codecs.get(formato, "libx264")
        logs = []
        for f in files:
            out = out_dir / f"{f.stem}{formato}"
            if out.exists():
                logs.append({"file": f.name, "status": "skipped"})
                continue
            cmd = ['ffmpeg', '-hide_banner', '-i', str(f)]
            if codec == "copy":
                cmd += ['-c', 'copy']
            else:
                cmd += ['-c:v', codec, '-c:a', 'aac', '-b:a', '192k']
            cmd += ['-y', str(out)]
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode == 0:
                logs.append({"file": f.name, "output": out.name, "size": format_size(out.stat().st_size), "status": "ok"})
            else:
                logs.append({"file": f.name, "status": "error"})

        return jsonify({"logs": logs})


# ═══════════════════════════════════════════════════════════════
# 11. EXCEL A PDF
# ═══════════════════════════════════════════════════════════════

@app.route("/api/excel-pdf", methods=["POST"])
def api_excel_pdf():
    import subprocess
    data = request.json
    ruta = data.get("ruta", "")

    if not os.path.exists(ruta):
        return jsonify({"error": "Ruta no existe."}), 400

    EXCEL_EXT = {'.xlsx', '.xls', '.ods'}

    if os.path.isfile(ruta):
        archivos = [Path(ruta)]
        out_dir = Path(ruta).parent
    else:
        archivos = sorted([f for f in Path(ruta).iterdir() if f.is_file() and f.suffix.lower() in EXCEL_EXT])
        out_dir = Path(ruta) / "PDF_CONVERTIDO"
        out_dir.mkdir(exist_ok=True)

    if not archivos:
        return jsonify({"error": "No se encontraron archivos Excel."}), 400

    # Intentar con LibreOffice
    lo_paths = [r"C:\Program Files\LibreOffice\program\soffice.exe",
                r"C:\Program Files (x86)\LibreOffice\program\soffice.exe", "libreoffice", "soffice"]
    lo_cmd = None
    for p in lo_paths:
        try:
            subprocess.run([p, '--version'], capture_output=True, check=True, timeout=5)
            lo_cmd = p
            break
        except Exception:
            continue

    if not lo_cmd:
        # Intentar win32com
        try:
            import win32com.client
            logs = []
            for f in archivos:
                out = out_dir / f"{f.stem}.pdf"
                try:
                    excel = win32com.client.Dispatch("Excel.Application")
                    excel.Visible = False
                    wb = excel.Workbooks.Open(str(f.resolve()))
                    wb.ExportAsFixedFormat(0, str(out.resolve()))
                    wb.Close(False)
                    excel.Quit()
                    logs.append({"file": f.name, "output": out.name, "size": format_size(out.stat().st_size), "status": "ok"})
                except Exception as e:
                    logs.append({"file": f.name, "status": "error", "error": str(e)})
            return jsonify({"logs": logs})
        except ImportError:
            return jsonify({"error": "Se necesita LibreOffice o Microsoft Excel + pywin32."}), 400

    logs = []
    for f in archivos:
        result = subprocess.run([lo_cmd, '--headless', '--convert-to', 'pdf', '--outdir', str(out_dir), str(f)],
                                capture_output=True, text=True, timeout=120)
        pdf = out_dir / f"{f.stem}.pdf"
        if result.returncode == 0 and pdf.exists():
            logs.append({"file": f.name, "output": pdf.name, "size": format_size(pdf.stat().st_size), "status": "ok"})
        else:
            logs.append({"file": f.name, "status": "error"})

    return jsonify({"logs": logs})


# ═══════════════════════════════════════════════════════════════
# 12. UNIR / DIVIDIR PDFS
# ═══════════════════════════════════════════════════════════════

@app.route("/api/pdfs", methods=["POST"])
def api_pdfs():
    try:
        from pypdf import PdfReader, PdfWriter, PdfMerger
    except ImportError:
        try:
            from PyPDF2 import PdfReader, PdfWriter, PdfMerger
        except ImportError:
            return jsonify({"error": "Se necesita pypdf. pip install pypdf"}), 400

    data = request.json
    accion = data.get("accion", "unir")
    ruta = data.get("ruta", "")

    if accion == "unir":
        if not os.path.isdir(ruta):
            return jsonify({"error": "Carpeta no válida."}), 400

        pdfs = sorted([f for f in Path(ruta).iterdir() if f.is_file() and f.suffix.lower() == '.pdf'])
        if len(pdfs) < 2:
            return jsonify({"error": "Se necesitan al menos 2 PDFs."}), 400

        nombre = data.get("nombre", "combinado.pdf")
        output = Path(ruta) / nombre

        merger = PdfMerger()
        for pdf in pdfs:
            merger.append(str(pdf))
        merger.write(str(output))
        merger.close()

        reader = PdfReader(str(output))
        return jsonify({
            "output": nombre,
            "paginas": len(reader.pages),
            "tamano": format_size(output.stat().st_size),
            "archivos_unidos": len(pdfs)
        })

    elif accion == "dividir":
        if not os.path.isfile(ruta):
            return jsonify({"error": "Archivo no válido."}), 400

        modo = data.get("modo", "paginas")
        reader = PdfReader(ruta)
        total = len(reader.pages)
        base = Path(ruta).stem
        out_dir = Path(ruta).parent / f"{base}_DIVIDIDO"
        out_dir.mkdir(exist_ok=True)

        resultados = []

        if modo == "paginas":
            for i, page in enumerate(reader.pages, 1):
                writer = PdfWriter()
                writer.add_page(page)
                out = out_dir / f"{base}_pagina_{i:03d}.pdf"
                with open(out, 'wb') as f:
                    writer.write(f)
                resultados.append({"nombre": out.name, "tamano": format_size(out.stat().st_size)})

        elif modo == "rango":
            paginas = data.get("paginas", [])
            writer = PdfWriter()
            for num in paginas:
                if 1 <= num <= total:
                    writer.add_page(reader.pages[num - 1])
            out = out_dir / f"{base}_seleccion.pdf"
            with open(out, 'wb') as f:
                writer.write(f)
            resultados.append({"nombre": out.name, "tamano": format_size(out.stat().st_size)})

        elif modo == "cada_n":
            n = data.get("n", 5)
            parte = 1
            for start in range(0, total, n):
                writer = PdfWriter()
                for i in range(start, min(start + n, total)):
                    writer.add_page(reader.pages[i])
                out = out_dir / f"{base}_parte{parte:02d}.pdf"
                with open(out, 'wb') as f:
                    writer.write(f)
                resultados.append({"nombre": out.name, "tamano": format_size(out.stat().st_size)})
                parte += 1

        return jsonify({"resultados": resultados, "output_dir": str(out_dir)})


# ═══════════════════════════════════════════════════════════════
# 13-14. GENERADORES
# ═══════════════════════════════════════════════════════════════

@app.route("/api/generar-dni", methods=["POST"])
def api_generar_dni():
    import random
    import csv as csv_mod
    data = request.json
    cantidad = min(int(data.get("cantidad", 100)), 100000)
    guardar = data.get("guardar_csv", False)
    nombre_csv = data.get("nombre_csv", "dnis_generados.csv")

    dnis = [random.randint(10_000_000, 99_999_999) for _ in range(cantidad)]

    csv_path = None
    if guardar:
        csv_path = os.path.join(SCRIPT_DIR, nombre_csv)
        with open(csv_path, "w", newline="", encoding="utf-8") as f:
            writer = csv_mod.writer(f)
            writer.writerow(["DNI"])
            for dni in dnis:
                writer.writerow([dni])

    return jsonify({
        "cantidad": cantidad,
        "preview": dnis[:20],
        "csv_path": csv_path,
    })


@app.route("/api/generar-nombres", methods=["POST"])
def api_generar_nombres():
    import csv as csv_mod
    try:
        from faker import Faker
    except ImportError:
        return jsonify({"error": "Librería 'faker' no instalada. pip install faker"}), 400

    fake = Faker("es_ES")
    data = request.json
    cantidad = min(int(data.get("cantidad", 100)), 100000)
    guardar = data.get("guardar_csv", False)
    nombre_csv = data.get("nombre_csv", "nombres_formato.csv")

    nombres = []
    for _ in range(cantidad):
        a1 = fake.last_name().upper()
        a2 = fake.last_name().upper()
        n = fake.first_name() + " " + fake.first_name()
        nombres.append(f"{a1} {a2} {n}")

    csv_path = None
    if guardar:
        csv_path = os.path.join(SCRIPT_DIR, nombre_csv)
        with open(csv_path, "w", newline="", encoding="utf-8") as f:
            writer = csv_mod.writer(f)
            writer.writerow(["Formato_Nombre"])
            for nombre in nombres:
                writer.writerow([nombre])

    return jsonify({
        "cantidad": cantidad,
        "preview": nombres[:20],
        "csv_path": csv_path,
    })


# ═══════════════════════════════════════════════════════════════
# INICIO
# ═══════════════════════════════════════════════════════════════

if __name__ == "__main__":
    import webbrowser
    port = 5000
    print(f"\n🧰 Centro de Herramientas")
    print(f"🌐 Abriendo http://localhost:{port}")
    print(f"   Presiona Ctrl+C para detener\n")
    webbrowser.open(f"http://localhost:{port}")
    app.run(debug=False, port=port)
