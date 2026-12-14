"""Prueba el asistente desde la terminal.

Uso:  python probar_asistente.py "¿Quién debería ser titular?"
"""

import sys

import requests

from asistente import MODELO, OLLAMA_URL, construir_contexto, preparar_mensajes, responder
from database import get_connection, init_db


def revisar_ollama():
    try:
        respuesta = requests.get(f"{OLLAMA_URL}/api/tags", timeout=5)
        respuesta.raise_for_status()
    except requests.exceptions.RequestException:
        print("No puedo conectar con Ollama en", OLLAMA_URL)
        print("Ábrelo o ejecuta: ollama serve")
        return False

    nombres = [m["name"] for m in respuesta.json().get("models", [])]
    print("Modelos instalados:", ", ".join(nombres) or "ninguno")

    if MODELO not in nombres:
        print(f"\nEl modelo «{MODELO}» no está instalado.")
        print("Opción 1: ollama pull", MODELO)
        ejemplo = nombres[0] if nombres else "gemma3:4b"
        print(f'Opción 2: usa uno instalado con:  $env:MODELO_OLLAMA="{ejemplo}"')
        return False
    return True


def main():
    pregunta = " ".join(sys.argv[1:]).strip() or "¿Quién debería ser titular y por qué?"

    init_db()
    if not revisar_ollama():
        return

    conn = get_connection()
    try:
        contexto = construir_contexto(conn)
    finally:
        conn.close()

    print("\n--- Lo que ve el modelo ---")
    print(contexto)
    print(f"\n--- Pregunta: {pregunta}\n")

    mensajes = preparar_mensajes([{"role": "user", "content": pregunta}])
    for trozo in responder(mensajes, contexto):
        print(trozo, end="", flush=True)
    print()


if __name__ == "__main__":
    main()