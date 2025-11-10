"""Ejemplo de cómo actualizar rate y powers con dateChange.

Este script muestra cómo usar las funciones de actualización de contrato
incluyendo el campo dateChange para especificar cuándo debe aplicarse el cambio.
"""

from auth import get_token
from catalog import update_contract_rate, update_contract_powers, get_contract_details
from logging_utils import log
from utils import load_values_from_json


def example_update_rate_only():
    """Ejemplo: actualizar solo la tarifa con fecha de cambio."""
    # Cargar configuración
    values = load_values_from_json("values_example.json")
    if not values:
        return
    
    # Obtener token
    token = get_token()
    if not token:
        return
    
    PROJECT_ID = values["project"]["id"]
    CUPS = values["contract"]["cups"]
    
    # Obtener detalles del contrato para conseguir su ID
    contract = get_contract_details(token, PROJECT_ID, CUPS)
    if not contract:
        log("❌ No se pudo obtener el contrato")
        return
    
    contract_id = contract.get("id")
    
    # Valores para actualizar la tarifa
    new_rate = values["contract_rate"]["idRate"]
    date_change = values["contract_rate"]["dateChange"]
    
    log(f"\n🔄 Actualizando tarifa a {new_rate} con fecha de cambio {date_change}")
    result = update_contract_rate(token, PROJECT_ID, contract_id, new_rate, date_change)
    
    if result:
        log(f"✅ Resultado: {result}")
    

def example_update_powers_only():
    """Ejemplo: actualizar solo las potencias con fecha de cambio."""
    # Cargar configuración
    values = load_values_from_json("values_example.json")
    if not values:
        return
    
    # Obtener token
    token = get_token()
    if not token:
        return
    
    PROJECT_ID = values["project"]["id"]
    CUPS = values["contract"]["cups"]
    
    # Obtener detalles del contrato
    contract = get_contract_details(token, PROJECT_ID, CUPS)
    if not contract:
        log("❌ No se pudo obtener el contrato")
        return
    
    contract_id = contract.get("id")
    current_rate = contract.get("rate")
    
    # Valores para actualizar las potencias
    new_powers = values["contract_powers"]["powers"]
    date_change = values["contract_powers"]["dateChange"]
    
    log(f"\n🔄 Actualizando potencias a {new_powers} con fecha de cambio {date_change}")
    # Nota: update_contract_powers requiere también el rate, usamos el actual
    result = update_contract_powers(token, PROJECT_ID, contract_id, current_rate, new_powers, date_change)
    
    if result:
        log(f"✅ Resultado: {result}")


def example_update_rate_and_powers():
    """Ejemplo: actualizar tarifa y potencias simultáneamente con fecha de cambio."""
    # Cargar configuración
    values = load_values_from_json("values_example.json")
    if not values:
        return
    
    # Obtener token
    token = get_token()
    if not token:
        return
    
    PROJECT_ID = values["project"]["id"]
    CUPS = values["contract"]["cups"]
    
    # Obtener detalles del contrato
    contract = get_contract_details(token, PROJECT_ID, CUPS)
    if not contract:
        log("❌ No se pudo obtener el contrato")
        return
    
    contract_id = contract.get("id")
    
    # Valores para actualizar ambos
    new_rate = values["contract_rate"]["idRate"]
    new_powers = values["contract_powers"]["powers"]
    date_change = values["contract_powers"]["dateChange"]
    
    log(f"\n🔄 Actualizando tarifa a {new_rate} y potencias a {new_powers}")
    log(f"   con fecha de cambio {date_change}")
    result = update_contract_powers(token, PROJECT_ID, contract_id, new_rate, new_powers, date_change)
    
    if result:
        log(f"✅ Resultado: {result}")


if __name__ == "__main__":
    log("=" * 70)
    log("EJEMPLOS DE ACTUALIZACIÓN DE RATE Y POWERS CON dateChange")
    log("=" * 70)
    
    # Descomenta el ejemplo que quieras ejecutar:
    
    # example_update_rate_only()
    # example_update_powers_only()
    example_update_rate_and_powers()
    
    log("\n" + "=" * 70)
    log("EJEMPLO COMPLETADO")
    log("=" * 70)
