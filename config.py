"""Configuración de variables de entorno para las APIs de Inergy.

Este módulo centraliza la carga de variables de entorno necesarias para
autenticación y acceso a los endpoints de catálogo y series temporales.
"""

import os
from dotenv import load_dotenv

# Cargar variables desde .env (solo una vez al inicio de la aplicación)
load_dotenv()

AUTH_URL = os.getenv("API_AUTH_URL")
CATALOG_URL = os.getenv("API_CATALOG_URL")
TIMESERIES_URL = os.getenv("API_TIMESERIES_URL")
EMAIL = os.getenv("API_EMAIL")
PASSWORD = os.getenv("API_PASSWORD")

# Flag para habilitar/deshabilitar logging
ENABLE_LOGGING = os.getenv("ENABLE_LOGGING", "false").lower() == "true"

# ==========================
# SSL / Certificados (DEV)
# ==========================
# Por seguridad, la verificación SSL está activada por defecto.
# Puedes desactivarla en desarrollo estableciendo API_SSL_VERIFY=false
# o proporcionar una CA personalizada con API_CA_BUNDLE (ruta a .pem).
SSL_VERIFY = os.getenv("API_SSL_VERIFY", "true").lower() != "false"
