"""Modelos de datos para interacción con Catalog API."""

from dataclasses import dataclass, field
from datetime import date
from typing import List, Optional, Dict, Any


@dataclass
class ElementPayload:
    """Representa el payload para crear un elemento (POST /project/{idProject}/element).

    Campos según el schema ElementPost de la API.
    """

    idUse: int
    name: str
    code: str
    description: Optional[str]
    startDate: date
    endDate: Optional[date]
    address: Optional[str]
    city: Optional[str]
    postalCode: Optional[str]
    latitude: Optional[float]
    longitude: Optional[float]
    idTypology: int
    idSector: Optional[int]
    phone: Optional[str]
    email: Optional[str]
    contactPerson: Optional[str]

    def validate(self) -> None:
        """Valida reglas básicas antes de enviar."""
        if not self.code:
            raise ValueError("code no puede estar vacío")
        if not self.name:
            raise ValueError("name no puede estar vacío")
        if self.endDate and self.startDate > self.endDate:
            raise ValueError("startDate no puede ser posterior a endDate")

    def to_dict(self) -> Dict[str, Any]:
        self.validate()
        return {
            "idUse": self.idUse,
            "name": self.name,
            "code": self.code,
            "description": self.description,
            "startDate": self.startDate.isoformat(),
            "endDate": self.endDate.isoformat() if self.endDate else None,
            "address": self.address,
            "city": self.city,
            "postalCode": self.postalCode,
            "latitude": self.latitude,
            "longitude": self.longitude,
            "idTypology": self.idTypology,
            "idSector": self.idSector,
            "phone": self.phone,
            "email": self.email,
            "contactPerson": self.contactPerson,
        }


@dataclass
class ContractPayload:
    """Representa el payload requerido para dar de alta un contrato.

    Campos obligatorios según especificación proporcionada.
    Se puede convertir a dict con `to_dict()` para enviar a la API.
    """

    cups: str
    idSource: int
    idSubSource: int
    numberContract: str
    idZone: int
    idElement: int
    idUse: int
    startDate: date
    endDate: date
    description: str
    idRate: int
    powers: List[float] = field(default_factory=list)

    def validate(self) -> None:
        """Valida reglas básicas antes de enviar.
        - CUPS no vacío
        - powers debe tener longitud 6
        - startDate <= endDate o endDate vacío
        """
        if not self.cups:
            raise ValueError("CUPS no puede estar vacío")
        if len(self.powers) != 6:
            raise ValueError("'powers' debe contener exactamente 6 valores")
        if self.startDate > self.endDate and self.endDate is not None:
            raise ValueError("startDate no puede ser posterior a endDate")

    def to_dict(self) -> Dict[str, Any]:
        self.validate()
        return {
            "cups": self.cups,
            "idSource": self.idSource,
            "idSubSource": self.idSubSource,
            "numberContract": self.numberContract,
            "idZone": self.idZone,
            "idElement": self.idElement,
            "idUse": self.idUse,
            "startDate": self.startDate.isoformat(),
            "endDate": self.endDate.isoformat(),
            "description": self.description,
            "idRate": self.idRate,
            "powers": self.powers,
        }
