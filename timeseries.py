"""Inserción de datos de series temporales de consumo."""

import datetime
import json
import requests
import config
from logging_utils import log
from http_client import get_session

def insert_timeseries_data(token, cups, data, metadata):
    """Inserta datos de consumo horario (timeseries) para un CUPS."""
    headers = {
        "accept": "application/json",
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }

    url = config.TIMESERIES_URL + "/contract/" + f"{cups}/consumption"
    url += "?" + "&".join([f"{key}={value}" for key, value in metadata.items()])

    body = json.dumps(data)

    session = get_session()
    response = session.post(
        url,
        data=body,
        headers=headers
    )

    if response.status_code in [200, 201]:
        log(f"✅ {len(data)} registros de consumo insertados para {cups}")
        return True
    else:
        log(f"❌ Error al insertar timeseries: {response.status_code} {response.text}")
        return False


def validate_inserted_timeseries(token, cups, expected_data, metadata):
    """Valida que los datos insertados coincidan con los datos esperados."""
    headers = {
        "accept": "application/json",
        "Authorization": f"Bearer {token}",
    }

    startDate = expected_data[0]["datetime"].split("T")[0]
    endDate = expected_data[-1]["datetime"].split("T")[0]
    # Agregar un día más para asegurar que el rango incluye el último dato (el filtro en la API es por localtime)
    endDate = (datetime.datetime.fromisoformat(endDate) + datetime.timedelta(days=1)).date()
    endDate = endDate.isoformat().split("T")[0]

    url = config.TIMESERIES_URL + "/contract/" + f"{cups}/consumption"
    url += "?" + "&".join([f"{key}={value}" for key, value in metadata.items()])
    url += f"&startDate={startDate}&endDate={endDate}"

    session = get_session()
    response = session.get(
        url,
        headers=headers,
    )

    if response.status_code == 200:
        inserted_data = response.json()[0].get("data", [])

        # validar que los datos insertados coincidan con los esperados. Como hemos generado datetimes en utc (con "Z"),
        # validatemos con la respuesta datetimes en utc también.
        
        # iteramos inserted_data y buscamos en inserted_data los valores para el mismo datetime_utc
        are_equal = True
        for item in expected_data:
            item_datetime_utc = item["datetime"]
            item_value = item["value"]
            # buscar en inserted_data
            match = next((d for d in inserted_data if d["datetime_UTC"] == item_datetime_utc), None)
            if not match or match["value"] != item_value:
                log(f"❌ Discrepancia encontrada para {item_datetime_utc}: esperado {item_value}, encontrado {match['value'] if match else 'no encontrado'}")
                
                are_equal = False
                break

        if are_equal:
            log("✅ Validación de los datos insertados exitosa.")
            return True
        else:
            log("❌ La validación de los datos insertados falló.")
            return False
    else:
        log(f"❌ Error al validar timeseries: {response.status_code} {response.text}")
        return False