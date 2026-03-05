#!/usr/bin/env python3
"""
📛 Renombrar Archivos en Lote
Renombra archivos masivamente con múltiples patrones.
"""

import os
import sys
import re
from datetime import datetime


MODOS = {
    "1": ("numerar",   "🔢 Numeración secuencial",     "archivo_001, archivo_002, ..."),
    "2": ("prefijo",   "➡️  Agregar prefijo",            "PREFIJO_archivo.txt"),
    "3": ("sufijo",    "⬅️  Agregar sufijo",             "archivo_SUFIJO.txt"),
    "4": ("reemplazar","🔄 Buscar y reemplazar texto",  "Reemplaza texto en el nombre"),
    "5": ("minusculas","🔡 Convertir a minúsculas",     "MI ARCHIVO.TXT → mi archivo.txt"),
    "6": ("espacios",  "🔗 Quitar/reemplazar espacios", "mi archivo.txt → mi_archivo.txt"),
    "7": ("fecha",     "📅 Agregar fecha",              "2026-03-02_archivo.txt"),
    "8": ("extension", "📄 Cambiar extensión",          ".jpeg → .jpg"),
}


def vista_previa(cambios):
    """Muestra vista previa de los cambios."""
    print(f"\n📋 Vista previa ({len(cambios)} archivos):")
    print("─" * 55)
    for original, nuevo in cambios[:15]:
        print(f"  {original}")
        print(f"  → {nuevo}")
        print()
    if len(cambios) > 15:
        print(f"  ... y {len(cambios) - 15} más.")
    print("─" * 55)


def generar_cambios(archivos, modo, params):
    """Genera la lista de (nombre_original, nombre_nuevo)."""
    cambios = []

    for i, archivo in enumerate(archivos, 1):
        nombre, ext = os.path.splitext(archivo)

        if modo == "numerar":
            base = params.get("base", "archivo")
            digitos = params.get("digitos", 3)
            nuevo = f"{base}_{str(i).zfill(digitos)}{ext}"

        elif modo == "prefijo":
            prefijo = params["texto"]
            separador = params.get("sep", "_")
            nuevo = f"{prefijo}{separador}{archivo}"

        elif modo == "sufijo":
            sufijo = params["texto"]
            separador = params.get("sep", "_")
            nuevo = f"{nombre}{separador}{sufijo}{ext}"

        elif modo == "reemplazar":
            buscar = params["buscar"]
            reemplazo = params["reemplazo"]
            nuevo_nombre = nombre.replace(buscar, reemplazo)
            nuevo = f"{nuevo_nombre}{ext}"

        elif modo == "minusculas":
            nuevo = archivo.lower()

        elif modo == "espacios":
            reemplazo = params.get("reemplazo", "_")
            nuevo_nombre = nombre.replace(" ", reemplazo)
            nuevo = f"{nuevo_nombre}{ext}"

        elif modo == "fecha":
            fecha = datetime.now().strftime("%Y-%m-%d")
            posicion = params.get("posicion", "prefijo")
            sep = params.get("sep", "_")
            if posicion == "prefijo":
                nuevo = f"{fecha}{sep}{archivo}"
            else:
                nuevo = f"{nombre}{sep}{fecha}{ext}"

        elif modo == "extension":
            nueva_ext = params["extension"]
            if not nueva_ext.startswith("."):
                nueva_ext = "." + nueva_ext
            nuevo = f"{nombre}{nueva_ext}"

        else:
            nuevo = archivo

        if nuevo != archivo:
            cambios.append((archivo, nuevo))

    return cambios


def main():
    print("═" * 55)
    print("  📛 RENOMBRAR ARCHIVOS EN LOTE")
    print("═" * 55)

    ruta = input("\n📂 Ruta de la carpeta: ").strip().strip('"').strip("'")

    if not os.path.isdir(ruta):
        print(f"❌ '{ruta}' no es una carpeta válida.")
        return

    archivos = sorted([
        f for f in os.listdir(ruta)
        if os.path.isfile(os.path.join(ruta, f))
    ])

    if not archivos:
        print("📂 No hay archivos en la carpeta.")
        return

    print(f"\n📄 {len(archivos)} archivos encontrados.")

    # Filtrar por extensión (opcional)
    filtrar = input("🔍 ¿Filtrar por extensión? (ej: .jpg, .pdf, dejar vacío para todos): ").strip().lower()
    if filtrar:
        archivos = [f for f in archivos if os.path.splitext(f)[1].lower() == filtrar]
        if not archivos:
            print(f"⚠️ No hay archivos con extensión '{filtrar}'.")
            return
        print(f"  📄 {len(archivos)} archivos con '{filtrar}'.")

    # Modo
    print("\n🔧 MODO DE RENOMBRADO:")
    print("─" * 50)
    for key, (_, label, desc) in MODOS.items():
        print(f"  {key}. {label}")
        print(f"     {desc}")
    print("─" * 50)

    modo_input = input("\n👉 Modo (1-8): ").strip()
    if modo_input not in MODOS:
        print("❌ Opción no válida.")
        return

    modo = MODOS[modo_input][0]
    params = {}

    # Pedir parámetros según modo
    if modo == "numerar":
        params["base"] = input("📝 Nombre base (default: archivo): ").strip() or "archivo"
        dig = input("🔢 Dígitos (default: 3): ").strip()
        params["digitos"] = int(dig) if dig.isdigit() else 3

    elif modo == "prefijo":
        params["texto"] = input("📝 Prefijo: ").strip()
        if not params["texto"]:
            print("❌ El prefijo no puede estar vacío.")
            return
        params["sep"] = input("🔗 Separador (default: _): ").strip() or "_"

    elif modo == "sufijo":
        params["texto"] = input("📝 Sufijo: ").strip()
        if not params["texto"]:
            print("❌ El sufijo no puede estar vacío.")
            return
        params["sep"] = input("🔗 Separador (default: _): ").strip() or "_"

    elif modo == "reemplazar":
        params["buscar"] = input("🔍 Texto a buscar: ").strip()
        params["reemplazo"] = input("🔄 Reemplazar por: ").strip()
        if not params["buscar"]:
            print("❌ El texto a buscar no puede estar vacío.")
            return

    elif modo == "espacios":
        params["reemplazo"] = input("🔗 Reemplazar espacios por (default: _): ").strip() or "_"

    elif modo == "fecha":
        pos = input("📅 ¿Fecha como prefijo o sufijo? (p/s, default: p): ").strip().lower()
        params["posicion"] = "sufijo" if pos in ("s", "sufijo") else "prefijo"
        params["sep"] = input("🔗 Separador (default: _): ").strip() or "_"

    elif modo == "extension":
        params["extension"] = input("📄 Nueva extensión (ej: .jpg): ").strip()
        if not params["extension"]:
            print("❌ La extensión no puede estar vacía.")
            return

    # Generar y mostrar vista previa
    cambios = generar_cambios(archivos, modo, params)

    if not cambios:
        print("\n✅ No hay cambios que hacer.")
        return

    vista_previa(cambios)

    # Confirmar
    confirmar = input("👉 ¿Aplicar cambios? (s/n): ").strip().lower()
    if confirmar not in ("s", "si", "y", "yes"):
        print("❌ Operación cancelada.")
        return

    # Aplicar
    exitosos = 0
    fallidos = 0

    for original, nuevo in cambios:
        try:
            os.rename(
                os.path.join(ruta, original),
                os.path.join(ruta, nuevo)
            )
            exitosos += 1
        except Exception as e:
            print(f"  ❌ {original}: {e}")
            fallidos += 1

    print(f"\n{'═' * 55}")
    print(f"  ✅ {exitosos} renombrado(s)  |  ❌ {fallidos} fallido(s)")
    print(f"{'═' * 55}")


if __name__ == "__main__":
    main()
