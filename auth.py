"""Módulo de autenticación contra la API de Inergy."""

import requests
import config
from logging_utils import log
from http_client import get_session

def get_token():
    """Obtiene el token JWT usando email y password del .env."""
    payload = {
        "email": config.EMAIL,
        "password": config.PASSWORD,
    }

    session = get_session()
    response = session.post(
        config.AUTH_URL + "/account/login",
        json=payload,
        headers={"accept": "*/*", "Content-Type": "application/json"},
    )

    if response.status_code == 200:
        token = response.json().get("token")
        log("✅ Token obtenido correctamente")
        return token
    else:
        log(f"❌ Error al autenticar: {response.status_code} {response.text}")
        return None
