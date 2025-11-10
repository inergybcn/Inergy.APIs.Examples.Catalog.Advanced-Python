"""Script principal que orquesta el flujo del ejemplo avanzado.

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
    check_and_update_contract,
    check_or_create_element,
)
from timeseries import insert_timeseries_data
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
    
    CUPS = contract_data["cups"]
    TARGET_RATE = contract_data["idRate"]
    TARGET_POWERS = contract_data["powers"]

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
    contract = check_contract_exists(token, PROJECT_ID, CUPS)

    # Paso 5: Crear el contrato si no existe
    if not contract:
        log("\n--- Paso 5: Crear contrato ---")
        contract = create_contract(token, PROJECT_ID, contract_payload)
        if not contract:
            log("❌ No se pudo crear el contrato. Finalizando.")
            return

    # Paso 6: Verificar y actualizar tarifa y potencias si es necesario
    log("\n--- Paso 6: Verificar y actualizar tarifa/potencias ---")
    contract = check_and_update_contract(token, PROJECT_ID, contract, TARGET_RATE, TARGET_POWERS)

    # Paso 7: Insertar consumos horarios
    if config.TIMESERIES_URL:
        log("\n--- Paso 7: Insertar consumos horarios ---")
        sample_data = generate_sample_hourly_data("2025-01-01", hours=24)
        insert_timeseries_data(token, CUPS, sample_data)
    else:
        log("\n⚠️  API_TIMESERIES_URL no configurado, saltando inserción de consumos")

    log("\n" + "=" * 50)
    log("PROCESO COMPLETADO")
    log("=" * 50)

if __name__ == "__main__":
    main()
