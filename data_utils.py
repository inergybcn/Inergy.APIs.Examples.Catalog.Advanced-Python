"""Generación de datos de ejemplo para consumos horarios."""

from datetime import datetime, timedelta

def generate_sample_hourly_data(start_date: str, hours: int = 24):
    """Genera datos de ejemplo para consumos horarios.

    Args:
        start_date: Fecha inicial en formato YYYY-MM-DD.
        hours: Número de horas a generar.
    """
    data = []
    current_time = datetime.strptime(start_date, "%Y-%m-%d")

    for hour in range(hours):
        timestamp = current_time + timedelta(hours=hour)
        # Genera un consumo de ejemplo (entre 0.5 y 2.5 kWh)
        consumption = round(1.0 + (hour % 12) * 0.1, 3)

        data.append({"timestamp": timestamp.isoformat(), "value": consumption})

    return data
