"""Reglas para calcular la valoración y el nivel de las cartas."""

BASE = 60
MAXIMO = 99


def calcular_valoracion(goles, asistencias):
    """60 puntos base, +2 por gol y +1 por asistencia (máximo 99)."""
    return min(MAXIMO, BASE + goles * 2 + asistencias)


def nivel_carta(valoracion):
    if valoracion >= 85:
        return "especial"
    if valoracion >= 75:
        return "oro"
    if valoracion >= 65:
        return "plata"
    return "bronce"