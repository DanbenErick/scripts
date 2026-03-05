#!/usr/bin/env python3
"""
🔐 Encriptar / Desencriptar archivos con contraseña
Usa AES-256 a través de la librería cryptography (Fernet).
"""

import os
import sys
import hashlib
import base64
import getpass

try:
    from cryptography.fernet import Fernet
    CRYPTO_DISPONIBLE = True
except ImportError:
    CRYPTO_DISPONIBLE = False


def generar_clave(password):
    """Genera una clave Fernet a partir de una contraseña."""
    key = hashlib.sha256(password.encode()).digest()
    return base64.urlsafe_b64encode(key)


def encriptar_archivo(ruta, password):
    """Encripta un archivo y genera un .enc"""
    clave = generar_clave(password)
    fernet = Fernet(clave)

    with open(ruta, "rb") as f:
        datos = f.read()

    datos_enc = fernet.encrypt(datos)
    ruta_enc = ruta + ".enc"

    with open(ruta_enc, "wb") as f:
        f.write(datos_enc)

    return ruta_enc


def desencriptar_archivo(ruta, password):
    """Desencripta un archivo .enc"""
    clave = generar_clave(password)
    fernet = Fernet(clave)

    with open(ruta, "rb") as f:
        datos_enc = f.read()

    try:
        datos = fernet.decrypt(datos_enc)
    except Exception:
        return None

    if ruta.endswith(".enc"):
        ruta_dec = ruta[:-4]
    else:
        ruta_dec = ruta + ".dec"

    with open(ruta_dec, "wb") as f:
        f.write(datos)

    return ruta_dec


def format_size(size_bytes):
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.2f} TB"


def main():
    print("═" * 55)
    print("  🔐 ENCRIPTAR / DESENCRIPTAR ARCHIVOS")
    print("═" * 55)

    if not CRYPTO_DISPONIBLE:
        print("\n❌ La librería 'cryptography' no está instalada.")
        print("   Instálala con: pip install cryptography")
        return

    print("\n  1. 🔒 Encriptar archivo(s)")
    print("  2. 🔓 Desencriptar archivo(s)")
    print("─" * 40)

    opcion = input("\n👉 Opción (1 o 2): ").strip()

    if opcion not in ("1", "2"):
        print("❌ Opción no válida.")
        return

    es_encriptar = opcion == "1"
    accion = "encriptar" if es_encriptar else "desencriptar"

    # Pedir ruta
    ruta = input(f"\n📂 Ruta del archivo o carpeta a {accion}: ").strip().strip('"').strip("'")

    if not os.path.exists(ruta):
        print(f"❌ '{ruta}' no existe.")
        return

    # Recopilar archivos
    if os.path.isfile(ruta):
        archivos = [ruta]
    else:
        if es_encriptar:
            archivos = [
                os.path.join(ruta, f) for f in os.listdir(ruta)
                if os.path.isfile(os.path.join(ruta, f)) and not f.endswith(".enc")
            ]
        else:
            archivos = [
                os.path.join(ruta, f) for f in os.listdir(ruta)
                if os.path.isfile(os.path.join(ruta, f)) and f.endswith(".enc")
            ]

    if not archivos:
        ext = ".enc" if not es_encriptar else ""
        print(f"📂 No se encontraron archivos{' .enc' if not es_encriptar else ''} para {accion}.")
        return

    print(f"\n📄 {len(archivos)} archivo(s) a {accion}.")

    # Pedir contraseña
    password = getpass.getpass("🔑 Contraseña: ")
    if es_encriptar:
        password2 = getpass.getpass("🔑 Confirmar contraseña: ")
        if password != password2:
            print("❌ Las contraseñas no coinciden.")
            return

    borrar = input(f"\n🗑️  ¿Eliminar originales después de {accion}? (s/n, default: n): ").strip().lower()
    borrar_originales = borrar in ("s", "si", "y", "yes")

    print(f"\n⏳ {accion.capitalize()}ando...\n")

    exitosos = 0
    fallidos = 0

    for archivo in archivos:
        nombre = os.path.basename(archivo)
        try:
            if es_encriptar:
                resultado = encriptar_archivo(archivo, password)
            else:
                resultado = desencriptar_archivo(archivo, password)

            if resultado is None:
                print(f"  ❌ {nombre} — contraseña incorrecta")
                fallidos += 1
            else:
                tamano = format_size(os.path.getsize(resultado))
                print(f"  ✅ {nombre} → {os.path.basename(resultado)} ({tamano})")
                exitosos += 1
                if borrar_originales:
                    os.remove(archivo)
        except Exception as e:
            print(f"  ❌ {nombre} — {e}")
            fallidos += 1

    print(f"\n{'═' * 55}")
    print(f"  ✅ {exitosos} exitoso(s)  |  ❌ {fallidos} fallido(s)")
    print(f"{'═' * 55}")


if __name__ == "__main__":
    main()
