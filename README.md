# Inergy.Examples.IntegrationAPIs-Python
Ejemplo de uso de las APIs de Inergy, escrito en python

## Cómo ejecuto este ejemplo?
Crearemos un archivo con las variables de entorno `.env` que tendrá este contenido:
```
API_AUTH_URL=https://auth-dev.inergy.online
API_CATALOG_URL=https://sie-api-catalog-dev.inergy.online
API_EMAIL=#tu_correo_con_cuenta_inergy
API_PASSWORD=#password

ENABLE_LOGGING=true
```

Para no molestar instalando globalmente paquetes de python, siempre recomendamos el uso de `virtual environment`.
Asumiendo que estas en entorno Windows, con python instalado, ejecuta:

```bash
py -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
```

Una vez activado el entorno virtual e instaladas las dependencias, puedes ejecutar el script:

`python main.py`

