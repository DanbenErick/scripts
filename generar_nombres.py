import csv
import os

try:
    from faker import Faker
    fake = Faker("es_ES")  # nombres y apellidos en español
    FAKER_DISPONIBLE = True
except ImportError:
    FAKER_DISPONIBLE = False


def generar_nombres_formato(cantidad):
    """Genera nombres en el formato: APELLIDO1 APELLIDO2 Nombre(s)."""
    lista = []
    for _ in range(cantidad):
        apellido1 = fake.last_name().upper()
        apellido2 = fake.last_name().upper()
        nombres = fake.first_name() + " " + fake.first_name()

        nombre_formateado = f"{apellido1} {apellido2} {nombres}"
        lista.append(nombre_formateado)
    return lista


def guardar_en_csv(lista_nombres, nombre_archivo="nombres_formato.csv"):
    """Guarda los nombres en un archivo CSV."""
    with open(nombre_archivo, "w", newline="", encoding="utf-8") as archivo:
        escritor = csv.writer(archivo)
        escritor.writerow(["Formato_Nombre"])  # encabezado
        for nombre in lista_nombres:
            escritor.writerow([nombre])
    print(f"\n📁 Archivo CSV creado: {os.path.abspath(nombre_archivo)}")


def main():
    print("═" * 50)
    print("  👤 GENERADOR DE NOMBRES EN FORMATO")
    print("═" * 50)

    if not FAKER_DISPONIBLE:
        print("\n❌ La librería 'faker' no está instalada.")
        print("   Instálala con: pip install faker")
        return

    # Pedir cantidad al usuario
    try:
        entrada = input("\n👉 ¿Cuántos nombres generar? (default: 100): ").strip()
        cantidad = int(entrada) if entrada else 100
        if cantidad <= 0:
            print("❌ La cantidad debe ser mayor a 0.")
            return
    except ValueError:
        print("❌ Debes ingresar un número válido.")
        return

    print(f"\n⏳ Generando {cantidad} nombres...\n")
    lista_nombres = generar_nombres_formato(cantidad)

    # Mostrar vista previa
    vista = min(10, cantidad)
    print(f"📋 Vista previa ({vista} de {cantidad}):")
    print("─" * 50)
    for nombre in lista_nombres[:vista]:
        print(f"  {nombre}")
    if cantidad > vista:
        print(f"  ... y {cantidad - vista} más")
    print("─" * 50)

    # Preguntar si guardar en CSV
    guardar = input("\n💾 ¿Guardar en CSV? (s/n, default: s): ").strip().lower()
    if guardar in ["", "s", "si", "y", "yes"]:
        nombre = input("📄 Nombre del archivo (default: nombres_formato.csv): ").strip()
        if not nombre:
            nombre = "nombres_formato.csv"
        if not nombre.endswith(".csv"):
            nombre += ".csv"
        guardar_en_csv(lista_nombres, nombre)

    print(f"\n✅ {cantidad} nombres generados correctamente.")


if __name__ == "__main__":
    main()
