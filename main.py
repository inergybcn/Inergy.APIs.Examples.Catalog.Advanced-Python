"""Script principal que orquesta el flujo del ejemplo avanzado.

El resto de la lógica se ha extraído a módulos especializados:
  - config.py: carga de variables de entorno
  - logging_utils.py: logging condicional
  - auth.py: autenticación y obtención de token
  - catalog.py: operaciones sobre contratos (CUPS)
  - timeseries.py: inserción de datos horarios
  - data_utils.py: generación de datos de ejemplo
"""

from logging_utils import log
from auth import get_token
from catalog import (
    check_contract_exists,
    create_contract,
    check_and_update_contract,
)
from models import ContractPayload
from datetime import date
from timeseries import insert_timeseries_data
from data_utils import generate_sample_hourly_data
import config

def main():
    """Flujo principal del ejemplo avanzado."""
    # Configuración de ejemplo (puede externalizarse si se desea parametrizar)
    PROJECT_ID = 795
    CUPS = "ES0021000000000000AA"  # Ejemplo de CUPS
    TARGET_RATE = 0  # idRate ahora esperado (ejemplo: 0)
    TARGET_POWERS = [3.3, 3.3, 3.3, 3.3, 3.3, 3.3]  # 6 potencias requeridas

    # Datos adicionales requeridos para alta de contrato
    contract_payload = ContractPayload(
        cups=CUPS,
        idSource=0,     # Energia eléctrica
        idSubSource=5,  # Electricidad
        numberContract="NC-TEST-001",
        idZone=0,
        idElement=0,
        idUse=0,
        startDate=date(2025, 1, 1),
        endDate=None,
        description="Contrato de prueba",
        idRate=TARGET_RATE,
        powers=TARGET_POWERS,
    )

    log("=" * 50)
    log("INICIO DEL PROCESO DE GESTIÓN DE CONTRATOS")
    log("=" * 50)

    # Paso 1: Obtener token de autenticación
    token = get_token()
    if not token:
        log("❌ No se pudo obtener el token. Finalizando.")
        return

    # Paso 2: Verificar si el contrato existe
    log("\n--- Paso 2: Verificar existencia del contrato ---")
    contract = check_contract_exists(token, PROJECT_ID, CUPS)

    # Paso 3: Crear el contrato si no existe
    if not contract:
        log("\n--- Paso 3: Crear contrato ---")
        contract = create_contract(token, PROJECT_ID, contract_payload)
        if not contract:
            log("❌ No se pudo crear el contrato. Finalizando.")
            return

    # Paso 4: Verificar y actualizar tarifa y potencias si es necesario
    log("\n--- Paso 4: Verificar y actualizar tarifa/potencias ---")
    contract = check_and_update_contract(token, PROJECT_ID, contract, TARGET_RATE, TARGET_POWERS)

    # Paso 5: Insertar consumos horarios
    if config.TIMESERIES_URL:
        log("\n--- Paso 5: Insertar consumos horarios ---")
        sample_data = generate_sample_hourly_data("2025-01-01", hours=24)
        insert_timeseries_data(token, CUPS, sample_data)
    else:
        log("\n⚠️  API_TIMESERIES_URL no configurado, saltando inserción de consumos")

    log("\n" + "=" * 50)
    log("PROCESO COMPLETADO")
    log("=" * 50)

if __name__ == "__main__":
    main()
