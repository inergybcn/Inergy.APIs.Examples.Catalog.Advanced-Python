"""Utilidades de logging condicional para el ejemplo avanzado."""

import config

def log(message: str) -> None:
    """Imprime mensajes solo si ENABLE_LOGGING está activo."""
    if getattr(config, "ENABLE_LOGGING", False):
        print(message)
