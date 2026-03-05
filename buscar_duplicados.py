#!/usr/bin/env python3
"""
🔍 Buscar Archivos Duplicados
Encuentra duplicados por hash SHA-256 y permite eliminarlos.
"""

import os
import hashlib
import sys
from collections import defaultdict


def format_size(size_bytes):
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.2f} TB"


def calcular_hash(filepath, chunk_size=8192):
    """Calcula el SHA-256 de un archivo."""
    sha256 = hashlib.sha256()
    try:
        with open(filepath, 'rb') as f:
            while True:
                chunk = f.read(chunk_size)
                if not chunk:
                    break
                sha256.update(chunk)
        return sha256.hexdigest()
    except (OSError, PermissionError):
        return None


def buscar_duplicados(ruta, incluir_subcarpetas=True):
    """Busca archivos duplicados agrupando por tamaño y luego por hash."""
    print("⏳ Fase 1: Agrupando por tamaño...")

    # Fase 1: Agrupar por tamaño (rápido)
    por_tamano = defaultdict(list)
    total_archivos = 0

    if incluir_subcarpetas:
        for dirpath, _, filenames in os.walk(ruta):
            for filename in filenames:
                filepath = os.path.join(dirpath, filename)
                try:
                    size = os.path.getsize(filepath)
                    por_tamano[size].append(filepath)
                    total_archivos += 1
                except (OSError, PermissionError):
                    pass
    else:
        for filename in os.listdir(ruta):
            filepath = os.path.join(ruta, filename)
            if os.path.isfile(filepath):
                try:
                    size = os.path.getsize(filepath)
                    por_tamano[size].append(filepath)
                    total_archivos += 1
                except (OSError, PermissionError):
                    pass

    print(f"  📄 {total_archivos} archivos escaneados.")

    # Filtrar solo los que tienen el mismo tamaño
    candidatos = {size: files for size, files in por_tamano.items() if len(files) > 1}
    archivos_a_hashear = sum(len(f) for f in candidatos.values())

    if not candidatos:
        return {}

    print(f"\n⏳ Fase 2: Verificando {archivos_a_hashear} archivos por hash SHA-256...")

    # Fase 2: Hash solo de los candidatos
    por_hash = defaultdict(list)
    procesados = 0

    for size, files in candidatos.items():
        for filepath in files:
            file_hash = calcular_hash(filepath)
            if file_hash:
                por_hash[file_hash].append(filepath)
            procesados += 1
            if procesados % 100 == 0:
                print(f"  ⏳ {procesados}/{archivos_a_hashear}...", end="\r")

    # Filtrar solo duplicados reales
    duplicados = {h: files for h, files in por_hash.items() if len(files) > 1}

    return duplicados


def main():
    print("═" * 55)
    print("  🔍 BUSCAR ARCHIVOS DUPLICADOS")
    print("═" * 55)

    ruta = input("\n📂 Ruta de la carpeta a escanear: ").strip().strip('"').strip("'")

    if not os.path.isdir(ruta):
        print(f"❌ '{ruta}' no es una carpeta válida.")
        return

    subcarpetas = input("🔍 ¿Incluir subcarpetas? (s/n, default: s): ").strip().lower()
    incluir_sub = subcarpetas not in ("n", "no")

    duplicados = buscar_duplicados(ruta, incluir_sub)

    if not duplicados:
        print("\n✅ ¡No se encontraron archivos duplicados!")
        return

    # Mostrar resultados
    total_grupos = len(duplicados)
    total_duplicados = sum(len(files) - 1 for files in duplicados.values())
    espacio_recuperable = sum(
        os.path.getsize(f) * (len(files) - 1)
        for files in duplicados.values()
        for f in files[:1]
        if os.path.exists(f)
    )

    print(f"\n{'═' * 55}")
    print(f"  📊 RESULTADOS")
    print(f"{'═' * 55}")
    print(f"  🔄 Grupos de duplicados: {total_grupos}")
    print(f"  📄 Archivos duplicados:  {total_duplicados}")
    print(f"  💾 Espacio recuperable:  {format_size(espacio_recuperable)}")
    print(f"{'═' * 55}")

    # Mostrar detalle
    for i, (file_hash, files) in enumerate(duplicados.items(), 1):
        size = format_size(os.path.getsize(files[0])) if os.path.exists(files[0]) else "?"
        print(f"\n  📁 Grupo {i} ({size}):")
        for j, filepath in enumerate(files):
            rel_path = os.path.relpath(filepath, ruta)
            marker = "🟢 Original" if j == 0 else "🔴 Duplicado"
            print(f"    {marker}: {rel_path}")

        if i >= 20:
            restantes = total_grupos - 20
            if restantes > 0:
                print(f"\n  ... y {restantes} grupos más.")
            break

    # Preguntar si eliminar
    print(f"\n{'─' * 55}")
    eliminar = input("🗑️  ¿Eliminar los duplicados? (conserva el primero de cada grupo) (s/n): ").strip().lower()

    if eliminar in ("s", "si", "y", "yes"):
        confirmar = input("⚠️  ¿Estás seguro? Esta acción no se puede deshacer (s/n): ").strip().lower()
        if confirmar in ("s", "si", "y", "yes"):
            eliminados = 0
            espacio = 0
            for files in duplicados.values():
                for filepath in files[1:]:  # conservar el primero
                    try:
                        size = os.path.getsize(filepath)
                        os.remove(filepath)
                        eliminados += 1
                        espacio += size
                    except (OSError, PermissionError) as e:
                        print(f"  ❌ No se pudo eliminar: {filepath} ({e})")

            print(f"\n✅ {eliminados} archivo(s) eliminado(s). Espacio liberado: {format_size(espacio)}")
        else:
            print("❌ Operación cancelada.")
    else:
        print("✅ No se eliminó ningún archivo.")


if __name__ == "__main__":
    main()
