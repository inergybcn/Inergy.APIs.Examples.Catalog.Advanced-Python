"""Generación de datos de ejemplo para consumos horarios."""

from datetime import datetime, timedelta
from random import random

def generate_sample_hourly_data(start_date: str, hours: int = 24):
    """Genera datos de ejemplo para consumos horarios.

    Args:
        start_date: Fecha inicial en formato YYYY-MM-DD.
        hours: Número de horas a generar.
    """
    data = []
    current_time = datetime.strptime(start_date, "%Y-%m-%d")

    # timezone naive datetime assumed to be in UTC
    current_time = current_time.replace(tzinfo=None)

    for hour in range(hours):
        timestamp = current_time + timedelta(hours=hour)
        # Genera un consumo random de ejemplo (entre 0.5 y 2.5 kWh)
        consumption = round(0.5 + (2.0 * (hour + random() % 24) / 24), 3)
        # format "2025-11-10T22:00:00Z",
        data.append({"datetime": timestamp.isoformat() + "Z", "value": consumption})

    return data
