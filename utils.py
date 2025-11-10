"""Funciones utilitarias para carga de configuración y transformación de datos."""

import json
import os
from datetime import date
from logging_utils import log
from models import ElementPayload, ContractPayload


def load_values_from_json(json_path="values_example.json"):
    """Carga valores de configuración desde un archivo JSON.
    
    Retorna un diccionario con project, element, contract.
    Si no existe el archivo o hay error, retorna None.
    """
    if not os.path.exists(json_path):
        log(f"⚠️  No se encontró {json_path}")
        return None
    
    try:
        with open(json_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            log(f"✅ Valores cargados desde {json_path}")
            return data
    except Exception as e:
        log(f"❌ Error al leer {json_path}: {e}")
        return None


def parse_date(date_str):
    """Convierte string YYYY-MM-DD a date object.
    
    Retorna None si date_str es None, null o vacío.
    """
    if not date_str:
        return None
    return date.fromisoformat(date_str)


def build_element_payload(elem_data):
    """Construye un ElementPayload desde datos del JSON.
    
    Args:
        elem_data: dict con los campos del elemento del JSON
    
    Returns:
        ElementPayload listo para enviar a la API
    """
    return ElementPayload(
        idUse=elem_data["idUse"],
        name=elem_data["name"],
        code=elem_data["code"],
        description=elem_data["description"],
        startDate=parse_date(elem_data["startDate"]),
        endDate=parse_date(elem_data["endDate"]),
        address=elem_data["address"],
        city=elem_data["city"],
        postalCode=elem_data["postalCode"],
        latitude=elem_data["latitude"],
        longitude=elem_data["longitude"],
        idTypology=elem_data["idTypology"],
        idSector=elem_data["idSector"],
        phone=elem_data["phone"],
        email=elem_data["email"],
        contactPerson=elem_data["contactPerson"],
    )


def build_contract_payload(contract_data, id_element, id_use):
    """Construye un ContractPayload desde datos del JSON y elemento vinculado.
    
    Args:
        contract_data: dict con los campos del contrato del JSON
        id_element: ID del elemento al que vincular el contrato
        id_use: ID de uso del elemento
    
    Returns:
        ContractPayload listo para enviar a la API
    """
    return ContractPayload(
        cups=contract_data["cups"],
        idSource=contract_data["idSource"],
        idSubSource=contract_data["idSubSource"],
        numberContract=contract_data["numberContract"],
        idZone=contract_data["idZone"],
        idElement=id_element,
        idUse=id_use,
        startDate=parse_date(contract_data["startDate"]),
        endDate=parse_date(contract_data["endDate"]),
        description=contract_data["description"],
        idRate=contract_data["idRate"],
        powers=contract_data["powers"],
    )
