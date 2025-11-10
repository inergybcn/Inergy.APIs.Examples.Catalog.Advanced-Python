"""Script principal que orquesta el flujo del ejemplo avanzado.

Autor: Javi Gárate - github.com/jginternational

El resto de la lógica se ha extraído a módulos especializados:
  - config.py: carga de variables de entorno
  - logging_utils.py: logging condicional
  - auth.py: autenticación y obtención de token
  - catalog.py: operaciones sobre contratos (CUPS) y elementos
  - timeseries.py: inserción de datos horarios
  - data_utils.py: generación de datos de ejemplo
  - utils.py: funciones auxiliares (carga JSON, builders)
  - models.py: modelos de datos (ElementPayload, ContractPayload)
  - values_example.json: valores de ejemplo para elementos y contratos
"""

from logging_utils import log
from auth import get_token
from catalog import (
    check_contract_exists,
    create_contract,
    check_and_update_contract_data,
    check_or_create_element,
)
from timeseries import (
    insert_timeseries_data,
    validate_inserted_timeseries,
)
from data_utils import generate_sample_hourly_data
from utils import (
    load_values_from_json,
    build_element_payload,
    build_contract_payload,
)
import config


def main():
    """Flujo principal del ejemplo avanzado."""
    # Cargar valores desde JSON
    values = load_values_from_json("values_example.json")
    if not values:
        log("❌ No se pudieron cargar valores. Finalizando.")
        return

    # Extraer valores del JSON
    PROJECT_ID = values["project"]["id"]
    
    elem_data = values["element"]
    contract_data = values["contract"]

    contract_rate = values.get("contract_rate", {})
    contract_powers = values.get("contract_powers", {})
    
    cups = contract_data["cups"]
    target_rate = contract_rate["idRate"]
    target_rate_date = contract_rate.get("dateChange")

    target_powers = contract_powers.get("powers", [])
    target_powers_date = contract_powers.get("dateChange")
    
    # Obtener dateChange si está disponible en contract_rate o contract_powers
    rate_date_change = None
    if "contract_rate" in values and "dateChange" in values["contract_rate"]:
        rate_date_change = values["contract_rate"]["dateChange"]
    power_date_change = None
    if "contract_powers" in values and "dateChange" in values["contract_powers"]:
        power_date_change = values["contract_powers"]["dateChange"]

    log("=" * 60)
    log("INICIO DEL PROCESO DE GESTIÓN DE CONTRATOS (Alta + carga de datos horarios)")
    log("=" * 60)

    # Paso 1: Obtener token de autenticación
    token = get_token()
    if not token:
        log("❌ No se pudo obtener el token. Finalizando.")
        return

    # Paso 2: Verificar/crear elemento al que vincular el contrato
    log("\n--- Paso 2: Verificar/crear elemento ---")
    element_payload = build_element_payload(elem_data)

    element = check_or_create_element(token, PROJECT_ID, element_payload)
    if not element:
        log("❌ No se pudo obtener o crear el elemento. Finalizando.")
        return

    # Extraer idElement e idUse del elemento obtenido/creado
    id_element = element.get("idElement")
    id_use = element.get("idUse")

    # Paso 3: Datos para alta de contrato vinculado al elemento
    contract_payload = build_contract_payload(contract_data, id_element, id_use)

    # Paso 4: Verificar si el contrato existe
    log("\n--- Paso 4: Verificar existencia del contrato ---")
    contract = check_contract_exists(token, PROJECT_ID, cups)

    # Paso 5: Crear el contrato si no existe
    if not contract:
        log("\n--- Paso 5: Crear contrato ---")
        contract_id = create_contract(token, PROJECT_ID, contract_payload)
        if not contract_id:
            log("❌ No se pudo crear el contrato. Finalizando.")
            return
        contract = check_contract_exists(token, PROJECT_ID, cups)
        if not contract:
            log("❌ No se pudo verificar el contrato recién creado. Finalizando.")
            return

    # Paso 6: Verificar y actualizar tarifa y potencias si es necesario
    log("\n--- Paso 6: Verificar y actualizar tarifa/potencias ---")
    contract = check_and_update_contract_data(token, PROJECT_ID, contract, target_rate, target_rate_date, target_powers, target_powers_date)

    # Paso 7: Insertar consumos horarios
    if config.TIMESERIES_URL:
        metadata = {
            "timezone": "Europe/Madrid",
            "dataOrigin": "LoadCurve",
            "net": "true",
            "frequency": "PT1H",
            "readingType": "Real",
        }
        log("\n--- Paso 7: Insertar consumos horarios ---")
        sample_data = generate_sample_hourly_data("2025-01-01", hours=24)
        insert_success = insert_timeseries_data(token, cups, sample_data, metadata)
        if not insert_success:
            log("❌ No se pudo insertar los datos de series temporales.")
        else:
            log("✅ Datos de series temporales insertados.")
            # Vamos a validar que se han insertado correctamente
            validated = validate_inserted_timeseries(token, cups, sample_data, metadata)
            if not validated:
                log("❌ La validación de los datos insertados falló.")
            else:
                log("✅ Validación de los datos insertados exitosa.")
    else:
        log("\n⚠️  API_TIMESERIES_URL no configurado, saltando inserción de consumos")

    log("\n" + "=" * 50)
    log("PROCESO COMPLETADO")
    log("=" * 50)

if __name__ == "__main__":
    main()
