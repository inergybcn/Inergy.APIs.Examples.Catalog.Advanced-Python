"""Inserción de datos de series temporales de consumo."""

import requests
import config
from logging_utils import log
from http_client import get_session

def insert_timeseries_data(token, cups, data):
    """Inserta datos de consumo horario (timeseries) para un CUPS."""
    headers = {
        "accept": "application/json",
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }

    payload = {"cups": cups, "data": data}

    session = get_session()
    response = session.post(
        config.TIMESERIES_URL + "/timeseries",
        json=payload,
        headers=headers,
    )

    if response.status_code in [200, 201]:
        log(f"✅ {len(data)} registros de consumo insertados para {cups}")
        return response.json()
    else:
        log(f"❌ Error al insertar timeseries: {response.status_code} {response.text}")
        return None
