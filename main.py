import os
import requests
from dotenv import load_dotenv
from datetime import datetime, timedelta

# Cargar las variables del archivo .env
load_dotenv()

AUTH_URL = os.getenv("API_AUTH_URL")
CATALOG_URL = os.getenv("API_CATALOG_URL")
TIMESERIES_URL = os.getenv("API_TIMESERIES_URL")
EMAIL = os.getenv("API_EMAIL")
PASSWORD = os.getenv("API_PASSWORD")

def log(message):
    if os.getenv("ENABLE_LOGGING", "false").lower() == "true":
        print(message)

def get_token():
    payload = {
        "email": EMAIL,
        "password": PASSWORD
    }

    response = requests.post(
        AUTH_URL + "/account/login",
        json=payload,
        headers={"accept": "*/*", "Content-Type": "application/json"}
    )

    if response.status_code == 200:
        token = response.json().get("token")
        log("✅ Token obtenido correctamente")
        return token
    else:
        log(f"❌ Error al autenticar: {response.status_code} {response.text}")
        return None

def get_list_of_cups_for_project(token, project_id):
    """Obtiene la lista de contratos (CUPS) para un proyecto."""
    headers = {
        "accept": "application/json",
        "Authorization": f"Bearer {token}"
    }

    response = requests.get(CATALOG_URL + f"/project/{project_id}/contracts", headers=headers)

    if response.status_code == 200:
        contracts = response.json()
        log(f"✅ {len(contracts)} contratos obtenidos para el proyecto {project_id}")
        return contracts
    else:
        log(f"❌ Error al obtener contratos: {response.status_code} {response.text}")
        return []

def check_contract_exists(token, project_id, cups):
    """Verifica si un contrato (CUPS) existe en el proyecto."""
    contracts = get_list_of_cups_for_project(token, project_id)
    
    for contract in contracts:
        if contract.get("cups") == cups:
            log(f"✅ Contrato {cups} encontrado")
            return contract
    
    log(f"ℹ️  Contrato {cups} no existe en el proyecto")
    return None

def create_contract(token, project_id, cups, rate, powers):
    """Crea un nuevo contrato (CUPS) en el proyecto."""
    headers = {
        "accept": "application/json",
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "cups": cups,
        "rate": rate,
        "powers": powers
    }
    
    response = requests.post(
        CATALOG_URL + f"/project/{project_id}/contracts",
        json=payload,
        headers=headers
    )
    
    if response.status_code in [200, 201]:
        log(f"✅ Contrato {cups} creado exitosamente")
        return response.json()
    else:
        log(f"❌ Error al crear contrato: {response.status_code} {response.text}")
        return None

def get_contract_details(token, project_id, contract_id):
    """Obtiene los detalles completos de un contrato."""
    headers = {
        "accept": "application/json",
        "Authorization": f"Bearer {token}"
    }
    
    response = requests.get(
        CATALOG_URL + f"/project/{project_id}/contracts/{contract_id}",
        headers=headers
    )
    
    if response.status_code == 200:
        log(f"✅ Detalles del contrato obtenidos")
        return response.json()
    else:
        log(f"❌ Error al obtener detalles del contrato: {response.status_code} {response.text}")
        return None

def update_contract(token, project_id, contract_id, rate, powers):
    """Actualiza la tarifa y potencias de un contrato."""
    headers = {
        "accept": "application/json",
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "rate": rate,
        "powers": powers
    }
    
    response = requests.put(
        CATALOG_URL + f"/project/{project_id}/contracts/{contract_id}",
        json=payload,
        headers=headers
    )
    
    if response.status_code == 200:
        log(f"✅ Contrato actualizado exitosamente")
        return response.json()
    else:
        log(f"❌ Error al actualizar contrato: {response.status_code} {response.text}")
        return None

def check_and_update_contract(token, project_id, contract, target_rate, target_powers):
    """Verifica y actualiza la tarifa y potencias del contrato si es necesario."""
    contract_id = contract.get("id")
    current_rate = contract.get("rate")
    current_powers = contract.get("powers")
    
    needs_update = False
    
    if current_rate != target_rate:
        log(f"ℹ️  Tarifa actual ({current_rate}) diferente a la objetivo ({target_rate})")
        needs_update = True
    
    if current_powers != target_powers:
        log(f"ℹ️  Potencias actuales ({current_powers}) diferentes a las objetivo ({target_powers})")
        needs_update = True
    
    if needs_update:
        log(f"🔄 Actualizando contrato...")
        return update_contract(token, project_id, contract_id, target_rate, target_powers)
    else:
        log(f"✅ El contrato ya tiene la tarifa y potencias correctas")
        return contract

def insert_timeseries_data(token, cups, data):
    """Inserta datos de consumo horario (timeseries) para un CUPS."""
    headers = {
        "accept": "application/json",
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "cups": cups,
        "data": data
    }
    
    response = requests.post(
        TIMESERIES_URL + "/timeseries",
        json=payload,
        headers=headers
    )
    
    if response.status_code in [200, 201]:
        log(f"✅ {len(data)} registros de consumo insertados para {cups}")
        return response.json()
    else:
        log(f"❌ Error al insertar timeseries: {response.status_code} {response.text}")
        return None

def generate_sample_hourly_data(start_date, hours=24):
    """Genera datos de ejemplo para consumos horarios."""
    data = []
    current_time = datetime.strptime(start_date, "%Y-%m-%d")
    
    for hour in range(hours):
        timestamp = current_time + timedelta(hours=hour)
        # Genera un consumo de ejemplo (entre 0.5 y 2.5 kWh)
        consumption = round(1.0 + (hour % 12) * 0.1, 3)
        
        data.append({
            "timestamp": timestamp.isoformat(),
            "value": consumption
        })
    
    return data

def main():
    """Flujo principal del ejemplo avanzado."""
    # Configuración de ejemplo
    PROJECT_ID = 795
    CUPS = "ES0021000000000000AA"  # Ejemplo de CUPS
    TARGET_RATE = "2.0TD"  # Tarifa objetivo
    TARGET_POWERS = [3.3, 3.3]  # Potencias objetivo
    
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
        contract = create_contract(token, PROJECT_ID, CUPS, TARGET_RATE, TARGET_POWERS)
        if not contract:
            log("❌ No se pudo crear el contrato. Finalizando.")
            return
    
    # Paso 4: Verificar y actualizar tarifa y potencias si es necesario
    log("\n--- Paso 4: Verificar y actualizar tarifa/potencias ---")
    contract = check_and_update_contract(token, PROJECT_ID, contract, TARGET_RATE, TARGET_POWERS)
    
    # Paso 5: Insertar consumos horarios
    if TIMESERIES_URL:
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
