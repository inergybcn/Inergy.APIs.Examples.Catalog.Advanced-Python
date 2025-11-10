"""Cliente HTTP compartido con control de verificación SSL.

Permite:
- Usar verificación SSL (por defecto, seguro)
- Desactivar verificación en DEV (API_SSL_VERIFY=false) — NO usar en PROD
- Usar un CA bundle personalizado (API_CA_BUNDLE=ruta/a/ca.pem)
"""

import os
import requests
import config
from logging_utils import log

try:
    import urllib3
except Exception:  # pragma: no cover
    urllib3 = None  # type: ignore


_SESSION: requests.Session | None = None


def get_session() -> requests.Session:
    """Devuelve un `requests.Session` configurado según variables de entorno.

    Prioridad de configuración de verificación SSL (de mayor a menor):
      1) API_CA_BUNDLE: si está presente, se usa como `verify` (ruta a .pem)
      2) API_SSL_VERIFY: "false" desactiva verificación; cualquier otro valor/omisión la activa
      3) config.SSL_VERIFY: valor por defecto definido en config (True)
    """
    global _SESSION
    if _SESSION is not None:
        return _SESSION

    s = requests.Session()

    ca_bundle = os.getenv("API_CA_BUNDLE") or os.getenv("REQUESTS_CA_BUNDLE")
    if ca_bundle:
        s.verify = ca_bundle
        log(f"🔐 Usando CA bundle personalizado: {ca_bundle}")
    else:
        # Respetar banderas en config/env para permitir modo inseguro en DEV
        verify_env = os.getenv("API_SSL_VERIFY")
        if verify_env is not None:
            s.verify = verify_env.lower() != "false"
        else:
            s.verify = getattr(config, "SSL_VERIFY", True)

    if s.verify is False and urllib3 is not None:
        urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
        log("⚠️ Verificación SSL desactivada (solo DEV). No usar en producción.")

    _SESSION = s
    return s
