import os
import requests
from dotenv import load_dotenv

# Cargar las variables del archivo .env
load_dotenv()

AUTH_URL = os.getenv("API_AUTH_URL")
CATALOG_URL = os.getenv("API_CATALOG_URL")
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
    headers = {
        "accept": "application/json",
        "Authorization": f"Bearer {token}"
    }

    response = requests.get(CATALOG_URL + f"/project/{project_id}/contracts", headers=headers)

    if response.status_code == 200:
        log("✅ Datos obtenidos:")
        log(response.json())
    else:
        log(f"❌ Error al obtener datos: {response.status_code} {response.text}")

if __name__ == "__main__":
    token = get_token()
    if token:
        get_list_of_cups_for_project(token, 795)
