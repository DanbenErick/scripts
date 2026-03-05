#!/usr/bin/env python3
"""
📊 Convertir Excel a PDF
Convierte archivos Excel (.xlsx, .xls) a PDF.
Método 1: win32com (Windows con Office/LibreOffice)
Método 2: openpyxl + fpdf (universal, sin Office)
"""

import os
import sys
from pathlib import Path

EXCEL_EXTENSIONS = {'.xlsx', '.xls', '.ods'}


def format_size(size_bytes):
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.2f} TB"


def convertir_con_win32com(input_path, output_path):
    """Convierte Excel a PDF usando Microsoft Excel (COM). Solo Windows."""
    import win32com.client
    excel = win32com.client.Dispatch("Excel.Application")
    excel.Visible = False
    excel.DisplayAlerts = False

    try:
        wb = excel.Workbooks.Open(str(Path(input_path).resolve()))
        wb.ExportAsFixedFormat(0, str(Path(output_path).resolve()))  # 0 = PDF
        wb.Close(False)
        return True, None
    except Exception as e:
        return False, str(e)
    finally:
        excel.Quit()


def convertir_con_libreoffice(input_path, output_dir):
    """Convierte Excel a PDF usando LibreOffice (multiplataforma)."""
    import subprocess

    # Buscar LibreOffice
    lo_paths = [
        r"C:\Program Files\LibreOffice\program\soffice.exe",
        r"C:\Program Files (x86)\LibreOffice\program\soffice.exe",
        "libreoffice",
        "soffice",
    ]

    lo_cmd = None
    for path in lo_paths:
        try:
            subprocess.run([path, '--version'], capture_output=True, check=True)
            lo_cmd = path
            break
        except (subprocess.CalledProcessError, FileNotFoundError):
            continue

    if not lo_cmd:
        return False, "LibreOffice no encontrado"

    try:
        result = subprocess.run([
            lo_cmd, '--headless', '--convert-to', 'pdf',
            '--outdir', str(output_dir),
            str(input_path)
        ], capture_output=True, text=True, timeout=120)
        return result.returncode == 0, result.stderr if result.returncode != 0 else None
    except Exception as e:
        return False, str(e)


def detectar_metodo():
    """Detecta qué método está disponible."""
    metodos = []

    # Win32com (Excel nativo)
    if sys.platform == 'win32':
        try:
            import win32com.client
            metodos.append(("win32com", "📊 Microsoft Excel (nativo, mejor calidad)"))
        except ImportError:
            pass

    # LibreOffice
    import subprocess
    lo_paths = [
        r"C:\Program Files\LibreOffice\program\soffice.exe",
        r"C:\Program Files (x86)\LibreOffice\program\soffice.exe",
        "libreoffice", "soffice",
    ]
    for path in lo_paths:
        try:
            subprocess.run([path, '--version'], capture_output=True, check=True, timeout=5)
            metodos.append(("libreoffice", "📄 LibreOffice (gratuito, multiplataforma)"))
            break
        except (subprocess.CalledProcessError, FileNotFoundError, subprocess.TimeoutExpired):
            continue

    return metodos


def main():
    print("═" * 55)
    print("  📊 CONVERTIR EXCEL A PDF")
    print("═" * 55)

    metodos = detectar_metodo()

    if not metodos:
        print("\n❌ No se encontró ningún conversor.")
        print("   Necesitas uno de estos:")
        print("   • Microsoft Excel + pip install pywin32")
        print("   • LibreOffice (gratis): https://www.libreoffice.org")
        return

    ruta = input("\n📂 Ruta del archivo Excel o carpeta: ").strip().strip('"').strip("'")

    if not os.path.exists(ruta):
        print(f"❌ '{ruta}' no existe.")
        return

    # Recopilar archivos
    if os.path.isfile(ruta):
        archivos = [Path(ruta)]
    else:
        archivos = sorted([
            f for f in Path(ruta).iterdir()
            if f.is_file() and f.suffix.lower() in EXCEL_EXTENSIONS
        ])

    if not archivos:
        print("⚠️ No se encontraron archivos Excel.")
        return

    print(f"\n📊 {len(archivos)} archivo(s) Excel encontrado(s).")

    # Seleccionar método si hay varios
    if len(metodos) > 1:
        print("\n🔧 MÉTODO DE CONVERSIÓN:")
        print("─" * 40)
        for i, (_, desc) in enumerate(metodos, 1):
            print(f"  {i}. {desc}")
        print("─" * 40)
        choice = input(f"\n👉 Método (default: 1): ").strip()
        idx = int(choice) - 1 if choice.isdigit() and 1 <= int(choice) <= len(metodos) else 0
    else:
        idx = 0

    metodo = metodos[idx][0]
    print(f"\n🔧 Usando: {metodos[idx][1]}")

    # Carpeta de salida
    if os.path.isfile(ruta):
        carpeta_salida = Path(ruta).parent
    else:
        carpeta_salida = Path(ruta) / "PDF_CONVERTIDO"
        carpeta_salida.mkdir(exist_ok=True)

    print(f"💾 Salida: {carpeta_salida}")
    print(f"\n⏳ Convirtiendo...\n")

    exitosos = 0
    fallidos = 0

    for i, archivo in enumerate(archivos, 1):
        output_pdf = carpeta_salida / f"{archivo.stem}.pdf"
        print(f"  [{i}/{len(archivos)}] 📊 {archivo.name}...", end=" ", flush=True)

        if output_pdf.exists():
            print("⏭️ ya existe")
            continue

        if metodo == "win32com":
            success, error = convertir_con_win32com(archivo, output_pdf)
        elif metodo == "libreoffice":
            success, error = convertir_con_libreoffice(archivo, carpeta_salida)

        if success:
            # LibreOffice genera el PDF con el mismo nombre
            pdf_check = carpeta_salida / f"{archivo.stem}.pdf"
            if pdf_check.exists():
                size = format_size(pdf_check.stat().st_size)
                print(f"✅ ({size})")
            else:
                print("✅")
            exitosos += 1
        else:
            print(f"❌ {error[:80] if error else 'Error desconocido'}")
            fallidos += 1

    print(f"\n{'═' * 55}")
    print(f"  ✅ {exitosos} convertido(s)  |  ❌ {fallidos} fallido(s)")
    print(f"{'═' * 55}")


if __name__ == "__main__":
    main()
