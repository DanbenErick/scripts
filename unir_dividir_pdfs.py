#!/usr/bin/env python3
"""
🔗 Unir / Dividir PDFs
Combina varios PDFs en uno o divide un PDF en páginas individuales.
"""

import os
import sys
from pathlib import Path

try:
    from pypdf import PdfReader, PdfWriter, PdfMerger
    PYPDF_DISPONIBLE = True
    PYPDF_VERSION = "pypdf"
except ImportError:
    try:
        from PyPDF2 import PdfReader, PdfWriter, PdfMerger
        PYPDF_DISPONIBLE = True
        PYPDF_VERSION = "PyPDF2"
    except ImportError:
        PYPDF_DISPONIBLE = False
        PYPDF_VERSION = None


def format_size(size_bytes):
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.2f} TB"


def unir_pdfs(archivos, output_path):
    """Une varios PDFs en uno."""
    merger = PdfMerger()
    for archivo in archivos:
        try:
            merger.append(str(archivo))
        except Exception as e:
            print(f"  ⚠️ Error con '{archivo.name}': {e}")

    merger.write(str(output_path))
    merger.close()


def dividir_pdf(input_path, output_dir, modo="paginas"):
    """Divide un PDF en partes."""
    reader = PdfReader(str(input_path))
    total_paginas = len(reader.pages)
    nombre_base = Path(input_path).stem
    resultados = []

    if modo == "paginas":
        # Una página por archivo
        for i, page in enumerate(reader.pages, 1):
            writer = PdfWriter()
            writer.add_page(page)
            output = Path(output_dir) / f"{nombre_base}_pagina_{i:03d}.pdf"
            with open(output, 'wb') as f:
                writer.write(f)
            resultados.append(output)

    elif modo == "rango":
        # Por rangos de páginas
        rangos_str = input("📄 Rangos (ej: 1-3,5,7-10): ").strip()
        paginas = []
        for parte in rangos_str.split(","):
            parte = parte.strip()
            if "-" in parte:
                inicio, fin = parte.split("-")
                paginas.extend(range(int(inicio), int(fin) + 1))
            else:
                paginas.append(int(parte))

        writer = PdfWriter()
        for num in paginas:
            if 1 <= num <= total_paginas:
                writer.add_page(reader.pages[num - 1])
            else:
                print(f"  ⚠️ Página {num} no existe (total: {total_paginas})")

        output = Path(output_dir) / f"{nombre_base}_seleccion.pdf"
        with open(output, 'wb') as f:
            writer.write(f)
        resultados.append(output)

    elif modo == "mitad":
        # Dividir a la mitad
        mitad = total_paginas // 2

        for part, (start, end) in enumerate([(0, mitad), (mitad, total_paginas)], 1):
            writer = PdfWriter()
            for i in range(start, end):
                writer.add_page(reader.pages[i])
            output = Path(output_dir) / f"{nombre_base}_parte{part}.pdf"
            with open(output, 'wb') as f:
                writer.write(f)
            resultados.append(output)

    elif modo == "cada_n":
        n_str = input("🔢 ¿Cada cuántas páginas dividir?: ").strip()
        n = int(n_str) if n_str.isdigit() and int(n_str) > 0 else 5
        parte = 1

        for start in range(0, total_paginas, n):
            writer = PdfWriter()
            end = min(start + n, total_paginas)
            for i in range(start, end):
                writer.add_page(reader.pages[i])
            output = Path(output_dir) / f"{nombre_base}_parte{parte:02d}.pdf"
            with open(output, 'wb') as f:
                writer.write(f)
            resultados.append(output)
            parte += 1

    return resultados


def main():
    print("═" * 55)
    print("  🔗 UNIR / DIVIDIR PDFs")
    print("═" * 55)

    if not PYPDF_DISPONIBLE:
        print("\n❌ Se necesita la librería 'pypdf' o 'PyPDF2'.")
        print("   Instálala con: pip install pypdf")
        return

    print(f"  (Usando {PYPDF_VERSION})")

    print("\n  1. 🔗 Unir PDFs (varios → uno)")
    print("  2. ✂️  Dividir PDF (uno → varios)")
    print("─" * 40)

    opcion = input("\n👉 Opción (1 o 2): ").strip()

    if opcion == "1":
        # ── UNIR ──
        ruta = input("\n📂 Carpeta con los PDFs a unir: ").strip().strip('"').strip("'")

        if not os.path.isdir(ruta):
            print(f"❌ '{ruta}' no es una carpeta válida.")
            return

        pdfs = sorted([
            f for f in Path(ruta).iterdir()
            if f.is_file() and f.suffix.lower() == '.pdf'
        ])

        if len(pdfs) < 2:
            print("⚠️ Se necesitan al menos 2 PDFs para unir.")
            return

        print(f"\n📄 {len(pdfs)} PDFs encontrados:")
        for i, pdf in enumerate(pdfs, 1):
            size = format_size(pdf.stat().st_size)
            try:
                reader = PdfReader(str(pdf))
                paginas = len(reader.pages)
            except:
                paginas = "?"
            print(f"  {i}. {pdf.name} ({size}, {paginas} pág.)")

        nombre = input(f"\n📄 Nombre del PDF final (default: combinado.pdf): ").strip()
        if not nombre:
            nombre = "combinado.pdf"
        if not nombre.endswith(".pdf"):
            nombre += ".pdf"

        output_path = Path(ruta) / nombre
        print(f"\n⏳ Uniendo {len(pdfs)} PDFs...")

        try:
            unir_pdfs(pdfs, output_path)
            size = format_size(output_path.stat().st_size)
            reader = PdfReader(str(output_path))
            paginas = len(reader.pages)
            print(f"\n✅ PDF creado: {output_path.name} ({size}, {paginas} páginas)")
        except Exception as e:
            print(f"\n❌ Error: {e}")

    elif opcion == "2":
        # ── DIVIDIR ──
        ruta = input("\n📄 Ruta del PDF a dividir: ").strip().strip('"').strip("'")

        if not os.path.isfile(ruta) or not ruta.lower().endswith('.pdf'):
            print("❌ Archivo PDF no válido.")
            return

        try:
            reader = PdfReader(ruta)
            total_paginas = len(reader.pages)
        except Exception as e:
            print(f"❌ Error leyendo PDF: {e}")
            return

        size = format_size(os.path.getsize(ruta))
        print(f"\n📄 {os.path.basename(ruta)} — {size}, {total_paginas} páginas")

        print("\n✂️  MODO DE DIVISIÓN:")
        print("─" * 40)
        print("  1. 📄 Una página por archivo")
        print("  2. 📋 Extraer rango de páginas (ej: 1-3,5,7-10)")
        print("  3. ✂️  Dividir a la mitad")
        print("  4. 🔢 Dividir cada N páginas")
        print("─" * 40)

        modo_input = input("\n👉 Modo (1-4): ").strip()
        modos = {"1": "paginas", "2": "rango", "3": "mitad", "4": "cada_n"}

        if modo_input not in modos:
            print("❌ Opción no válida.")
            return

        modo = modos[modo_input]

        # Carpeta de salida
        carpeta_salida = os.path.join(os.path.dirname(ruta), f"{Path(ruta).stem}_DIVIDIDO")
        os.makedirs(carpeta_salida, exist_ok=True)

        print(f"\n⏳ Dividiendo...\n")

        try:
            resultados = dividir_pdf(ruta, carpeta_salida, modo)

            print(f"\n{'═' * 55}")
            print(f"  ✅ {len(resultados)} archivo(s) creado(s)")
            print(f"  📁 Carpeta: {carpeta_salida}")
            for r in resultados[:10]:
                size = format_size(r.stat().st_size)
                print(f"    📄 {r.name} ({size})")
            if len(resultados) > 10:
                print(f"    ... y {len(resultados) - 10} más.")
            print(f"{'═' * 55}")
        except Exception as e:
            print(f"\n❌ Error: {e}")

    else:
        print("❌ Opción no válida.")


if __name__ == "__main__":
    main()
