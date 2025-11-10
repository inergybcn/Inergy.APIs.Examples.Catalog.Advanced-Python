"""Funciones relacionadas con gestión de contratos (CUPS) y elementos en el catálogo."""

import requests
import config
from logging_utils import log
from models import ContractPayload, ElementPayload
from http_client import get_session

def get_list_of_cups_for_project(token, project_id):
    """Obtiene la lista de contratos (CUPS) para un proyecto."""
    headers = {
        "accept": "application/json",
        "Authorization": f"Bearer {token}",
    }

    session = get_session()
    response = session.get(config.CATALOG_URL + f"/project/{project_id}/contracts", headers=headers)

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
    # contracts es una lista de strings ["ES0021000000000000AA", "ES0021000000000000AB", ...]

    contracts_found = any(contract for contract in contracts if contract == cups)

    if contracts_found:
        log(f"✅ Contrato {cups} encontrado")
        return cups

    log(f"ℹ️  Contrato {cups} no existe en el proyecto")
    return None

def create_contract(token, project_id, payload: ContractPayload):
    """Crea un nuevo contrato (CUPS) en el proyecto usando el payload completo.

    Para compatibilidad previa, puede adaptarse si antes se enviaban menos campos.
    """
    headers = {
        "accept": "application/json",
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }

    data = payload.to_dict()

    session = get_session()
    response = session.post(
        config.CATALOG_URL + f"/project/{project_id}/contract",
        json=data,
        headers=headers,
    )

    if response.status_code in [200, 201]:
        log(f"✅ Contrato {payload.cups} creado exitosamente")
        return response.json()
    else:
        log(f"❌ Error al crear contrato: {response.status_code} {response.text}")
        log(f"Payload enviado: {data}")
        return None

def get_contract_details(token, project_id, contract_id):
    """Obtiene los detalles completos de un contrato."""
    headers = {
        "accept": "application/json",
        "Authorization": f"Bearer {token}",
    }

    session = get_session()
    response = session.get(
        config.CATALOG_URL + f"/project/{project_id}/contract/{contract_id}",
        headers=headers,
    )

    if response.status_code == 200:
        log("✅ Detalles del contrato obtenidos")
        return response.json()
    else:
        log(f"❌ Error al obtener detalles del contrato: {response.status_code} {response.text}")
        return None

def update_contract_powers(token, project_id, contract_id, powers, date_change):
    """Actualiza las potencias de un contrato.
    
    Args:
        token: Token de autenticación
        project_id: ID del proyecto
        contract_id: ID del contrato
        powers: Lista de potencias
        date_change: Fecha de cambio (opcional, formato YYYY-MM-DD)
    """
    headers = {
        "accept": "application/json",
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }

    payload = {"powers": powers, "dateChange": date_change}

    session = get_session()
    response = session.put(
        config.CATALOG_URL + f"/project/{project_id}/contract/{contract_id}/powers",
        json=payload,
        headers=headers,
    )

    if response.status_code == 200:
        log("✅ Potencias del contrato actualizadas exitosamente")
        return 
    else:
        log(f"❌ Error al actualizar potencias: {response.status_code} {response.text}")
        log(f"Payload enviado: {payload}")
        return None

def update_contract_rate(token, project_id, contract_id, rate, date_change):
    """Actualiza la tarifa de un contrato.
    
    Args:
        token: Token de autenticación
        project_id: ID del proyecto
        contract_id: ID del contrato
        rate: ID de la nueva tarifa
        date_change: Fecha de cambio (opcional, formato YYYY-MM-DD)
    """
    headers = {
        "accept": "application/json",
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }

    payload = {"idRate": rate, "dateChange": date_change}

    session = get_session()
    response = session.put(
        config.CATALOG_URL + f"/project/{project_id}/contract/{contract_id}/rate",
        json=payload,
        headers=headers,
    )

    if response.status_code == 200:
        log("✅ Tarifa del contrato actualizada exitosamente")
        return response.json()
    else:
        log(f"❌ Error al actualizar tarifa: {response.status_code} {response.text}")
        log(f"Payload enviado: {payload}")
        return None

def check_and_update_contract_data(token, project_id, contract_cups, target_rate, target_rate_date, target_powers, target_powers_date):
    """Verifica y actualiza la tarifa y potencias del contrato si es necesario.
    
    Args:
        token: Token de autenticación
        project_id: ID del proyecto
        contract_cups: CUPS del contrato
        target_rate: Tarifa objetivo
        target_powers: Potencias objetivo
        date_change: Fecha de cambio (opcional, formato YYYY-MM-DD)
    """
    contract = get_contract_details(token, project_id, contract_cups)
    if not contract:
        log("❌ Contrato no encontrado. No se puede actualizar.")
        return None

    current_rate = contract.get("idRate")
    current_powers = contract.get("powers")

    rate_needs_update = current_rate != target_rate
    powers_need_update = current_powers != target_powers

    if rate_needs_update:
        log(f"ℹ️  Tarifa actual ({current_rate}) diferente a la objetivo ({target_rate})")

    if powers_need_update:
        log(f"ℹ️  Potencias actuales ({current_powers}) diferentes a las objetivo ({target_powers})")

    if rate_needs_update or powers_need_update:
        log("🔄 Actualizando contrato...")
        
        # Si ambos necesitan actualización, usar update_contract_powers que incluye rate y powers
        if powers_need_update:
            return update_contract_powers(token, project_id, contract_cups, target_powers, target_powers_date)
        # Si solo necesita actualizar rate
        elif rate_needs_update:
            return update_contract_rate(token, project_id, contract_cups, target_rate, target_rate_date)
    else:
        log("✅ El contrato ya tiene la tarifa y potencias correctas")
        return contract


# ============================================================================
# Funciones de gestión de Elementos
# ============================================================================

def get_element_by_code(token, project_id, code):
    """Busca un elemento en el proyecto por su código.

    Retorna el elemento (dict) si existe, None si no se encuentra.
    Endpoint: GET /project/{idProject}/element/code/{code}
    """
    headers = {
        "accept": "application/json",
        "Authorization": f"Bearer {token}",
    }

    session = get_session()
    response = session.get(
        config.CATALOG_URL + f"/project/{project_id}/element/code/{code}",
        headers=headers,
    )

    if response.status_code == 200:
        element = response.json()
        log(f"✅ Elemento '{code}' encontrado (idElement={element.get('idElement')}, idUse={element.get('idUse')})")
        return element
    elif response.status_code == 404:
        log(f"ℹ️  Elemento '{code}' no existe en el proyecto")
        return None
    else:
        log(f"❌ Error al buscar elemento por código: {response.status_code} {response.text}")
        return None


def create_element(token, project_id, payload: ElementPayload):
    """Crea un nuevo elemento en el proyecto.

    Endpoint: POST /project/{idProject}/element
    Retorna el elemento creado (con idElement, idUse, code) si tiene éxito.
    """
    headers = {
        "accept": "application/json",
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
        "User-Agent": "python-requests/2.31.0",
    }

    data = payload.to_dict()

    session = get_session()
    response = session.post(
        config.CATALOG_URL + f"/project/{project_id}/element",
        json=data,
        headers=headers,
    )

    if response.status_code in [200, 201]:
        element = response.json()
        log(f"✅ Elemento '{payload.code}' creado exitosamente (idElement={element.get('idElement')})")
        return element
    else:
        log(f"❌ Error al crear elemento: {response.status_code} {response.text}")
        log(f"Payload enviado: {data}")
        return None


def check_or_create_element(token, project_id, element_payload: ElementPayload):
    """Verifica si un elemento existe por código; si no, lo crea.

    Retorna el elemento (existente o recién creado) con idElement e idUse.
    """
    existing = get_element_by_code(token, project_id, element_payload.code)
    if existing:
        return existing

    log(f"🔄 Elemento '{element_payload.code}' no existe, creándolo...")
    return create_element(token, project_id, element_payload)
