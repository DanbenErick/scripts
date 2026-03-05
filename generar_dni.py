import random
import csv
import os


def generar_dni():
    """Genera un DNI aleatorio de 8 dígitos."""
    return random.randint(10_000_000, 99_999_999)


def generar_varios_dnis(cantidad):
    """Genera una lista con varios DNIs aleatorios."""
    return [generar_dni() for _ in range(cantidad)]


def guardar_en_csv(lista_dnis, nombre_archivo="dnis_generados.csv"):
    """Guarda los DNIs en un archivo CSV."""
    with open(nombre_archivo, "w", newline="", encoding="utf-8") as archivo:
        escritor = csv.writer(archivo)
        escritor.writerow(["DNI"])  # encabezado
        for dni in lista_dnis:
            escritor.writerow([dni])
    print(f"\n📁 Archivo CSV creado: {os.path.abspath(nombre_archivo)}")


def main():
    print("═" * 50)
    print("  🪪 GENERADOR DE DNI ALEATORIOS")
    print("═" * 50)

    # Pedir cantidad al usuario
    try:
        entrada = input("\n👉 ¿Cuántos DNIs generar? (default: 100): ").strip()
        cantidad = int(entrada) if entrada else 100
        if cantidad <= 0:
            print("❌ La cantidad debe ser mayor a 0.")
            return
    except ValueError:
        print("❌ Debes ingresar un número válido.")
        return

    print(f"\n⏳ Generando {cantidad} DNIs...\n")
    lista_dnis = generar_varios_dnis(cantidad)

    # Mostrar vista previa
    vista = min(10, cantidad)
    print(f"📋 Vista previa ({vista} de {cantidad}):")
    print("─" * 30)
    for dni in lista_dnis[:vista]:
        print(f"  {dni}")
    if cantidad > vista:
        print(f"  ... y {cantidad - vista} más")
    print("─" * 30)

    # Preguntar si guardar en CSV
    guardar = input("\n💾 ¿Guardar en CSV? (s/n, default: s): ").strip().lower()
    if guardar in ["", "s", "si", "y", "yes"]:
        nombre = input("📄 Nombre del archivo (default: dnis_generados.csv): ").strip()
        if not nombre:
            nombre = "dnis_generados.csv"
        if not nombre.endswith(".csv"):
            nombre += ".csv"
        guardar_en_csv(lista_dnis, nombre)

    print(f"\n✅ {cantidad} DNIs generados correctamente.")


if __name__ == "__main__":
    main()
