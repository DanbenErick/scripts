#!/usr/bin/env python3
"""
📋 Inventario de Carpeta
Genera un reporte detallado (CSV) de todos los archivos en una carpeta.
"""

import os
import csv
import sys
from datetime import datetime
from collections import defaultdict


def format_size(size_bytes):
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.2f} TB"


def escanear_carpeta(ruta, incluir_subcarpetas=True):
    """Escanea una carpeta y devuelve info de cada archivo."""
    archivos = []

    if incluir_subcarpetas:
        for dirpath, dirnames, filenames in os.walk(ruta):
            for filename in filenames:
                filepath = os.path.join(dirpath, filename)
                try:
                    stat = os.stat(filepath)
                    _, ext = os.path.splitext(filename)
                    archivos.append({
                        "nombre": filename,
                        "extension": ext.lower() if ext else "(sin extensión)",
                        "ruta_completa": filepath,
                        "ruta_relativa": os.path.relpath(filepath, ruta),
                        "carpeta": os.path.relpath(dirpath, ruta),
                        "tamano_bytes": stat.st_size,
                        "tamano": format_size(stat.st_size),
                        "fecha_modificacion": datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M:%S"),
                        "fecha_creacion": datetime.fromtimestamp(stat.st_ctime).strftime("%Y-%m-%d %H:%M:%S"),
                    })
                except (OSError, PermissionError):
                    pass
    else:
        for filename in os.listdir(ruta):
            filepath = os.path.join(ruta, filename)
            if os.path.isfile(filepath):
                try:
                    stat = os.stat(filepath)
                    _, ext = os.path.splitext(filename)
                    archivos.append({
                        "nombre": filename,
                        "extension": ext.lower() if ext else "(sin extensión)",
                        "ruta_completa": filepath,
                        "ruta_relativa": filename,
                        "carpeta": ".",
                        "tamano_bytes": stat.st_size,
                        "tamano": format_size(stat.st_size),
                        "fecha_modificacion": datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M:%S"),
                        "fecha_creacion": datetime.fromtimestamp(stat.st_ctime).strftime("%Y-%m-%d %H:%M:%S"),
                    })
                except (OSError, PermissionError):
                    pass

    return archivos


def guardar_csv(archivos, nombre_archivo):
    """Guarda el inventario en un CSV."""
    campos = ["nombre", "extension", "carpeta", "tamano", "tamano_bytes",
              "fecha_modificacion", "fecha_creacion", "ruta_relativa"]

    with open(nombre_archivo, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=campos, extrasaction="ignore")
        writer.writeheader()
        for archivo in archivos:
            writer.writerow(archivo)


def mostrar_resumen(archivos):
    """Muestra un resumen estadístico."""
    total_size = sum(a["tamano_bytes"] for a in archivos)
    por_extension = defaultdict(lambda: {"count": 0, "size": 0})

    for a in archivos:
        ext = a["extension"]
        por_extension[ext]["count"] += 1
        por_extension[ext]["size"] += a["tamano_bytes"]

    # Top 10 extensiones por cantidad
    top_ext = sorted(por_extension.items(), key=lambda x: x[1]["count"], reverse=True)[:10]

    # Top 5 archivos más grandes
    top_grandes = sorted(archivos, key=lambda x: x["tamano_bytes"], reverse=True)[:5]

    print(f"\n{'═' * 55}")
    print("  📊 RESUMEN DEL INVENTARIO")
    print(f"{'═' * 55}")
    print(f"  📄 Total archivos: {len(archivos)}")
    print(f"  💾 Tamaño total:   {format_size(total_size)}")
    print(f"  📁 Extensiones:    {len(por_extension)}")

    print(f"\n  📈 Top extensiones:")
    print(f"  {'─' * 45}")
    for ext, info in top_ext:
        print(f"    {ext:15s} → {info['count']:5d} archivos  ({format_size(info['size'])})")

    print(f"\n  📦 Archivos más grandes:")
    print(f"  {'─' * 45}")
    for a in top_grandes:
        nombre = a["nombre"][:35] + "..." if len(a["nombre"]) > 35 else a["nombre"]
        print(f"    {nombre:38s} {a['tamano']:>10s}")

    print(f"{'═' * 55}")


def main():
    print("═" * 55)
    print("  📋 INVENTARIO DE CARPETA")
    print("═" * 55)

    ruta = input("\n📂 Ruta de la carpeta a inventariar: ").strip().strip('"').strip("'")

    if not os.path.isdir(ruta):
        print(f"❌ '{ruta}' no es una carpeta válida.")
        return

    subcarpetas = input("🔍 ¿Incluir subcarpetas? (s/n, default: s): ").strip().lower()
    incluir_sub = subcarpetas not in ("n", "no")

    print(f"\n⏳ Escaneando{'recursivamente' if incluir_sub else ''}...")
    archivos = escanear_carpeta(ruta, incluir_sub)

    if not archivos:
        print("📂 No se encontraron archivos.")
        return

    mostrar_resumen(archivos)

    # Guardar en CSV
    guardar = input("\n💾 ¿Guardar inventario en CSV? (s/n, default: s): ").strip().lower()
    if guardar in ("", "s", "si", "y", "yes"):
        nombre_default = f"inventario_{os.path.basename(ruta)}.csv"
        nombre = input(f"📄 Nombre del archivo (default: {nombre_default}): ").strip()
        if not nombre:
            nombre = nombre_default
        if not nombre.endswith(".csv"):
            nombre += ".csv"
        guardar_csv(archivos, nombre)
        print(f"\n✅ Inventario guardado en: {os.path.abspath(nombre)}")
    else:
        print("\n✅ Inventario completado.")


if __name__ == "__main__":
    main()
