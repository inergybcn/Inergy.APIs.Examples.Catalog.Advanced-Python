# Inergy.Examples.IntegrationAPIs-Python (Advanced)
Ejemplo avanzado de uso de las APIs de Inergy, escrito en python

Este ejemplo demuestra cómo:
- Obtener token de autenticación
- Obtener el catálogo de contratos de un proyecto
- Verificar si un contrato (CUPS) existe en el proyecto
- Crear un nuevo contrato si no existe (POST)
- Verificar y actualizar la tarifa y potencias de un contrato (PUT)
- Insertar consumos horarios mediante la API de Timeseries

## APIs utilizadas
- **Catalog API**: https://sie-api-catalog-dev.inergy.online/swagger/v1/swagger.json
- **Timeseries API**: https://timeseries-dev.inergy.online/swagger/v1/swagger.json

## Cómo ejecuto este ejemplo?
Crearemos un archivo con las variables de entorno `.env` (puedes copiar `.env.example` como base) que tendrá este contenido:
```
API_AUTH_URL=https://auth-dev.inergy.online
API_CATALOG_URL=https://sie-api-catalog-dev.inergy.online
API_TIMESERIES_URL=https://timeseries-dev.inergy.online
API_EMAIL=#tu_correo_con_cuenta_inergy
API_PASSWORD=#password

ENABLE_LOGGING=true
```

Para no molestar instalando globalmente paquetes de python, siempre recomendamos el uso de `virtual environment`.

### Windows
Asumiendo que estas en entorno Windows, con python instalado, ejecuta:

```bash
py -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
```

### Linux/macOS
Si estás en Linux o macOS, ejecuta:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Una vez activado el entorno virtual e instaladas las dependencias, puedes ejecutar el script:

`python main.py`

## Configuración
Dentro del archivo `main.py`, en la función `main()`, puedes configurar:
- `PROJECT_ID`: ID del proyecto donde gestionar los contratos
- `CUPS`: Código del contrato (CUPS) a gestionar
- `TARGET_RATE`: Tarifa objetivo para el contrato
- `TARGET_POWERS`: Lista de potencias objetivo para el contrato

## Estructura del proyecto (refactor modular)
Se ha dividido el código en módulos para facilitar su mantenimiento:

```
config.py          # Carga de variables de entorno (.env)
logging_utils.py   # Función de logging condicional (habilitable vía ENABLE_LOGGING)
auth.py            # Obtención de token de autenticación
catalog.py         # Operaciones CRUD y verificación sobre contratos (CUPS)
timeseries.py      # Inserción de datos de consumo horario
data_utils.py      # Generación de datos de ejemplo (consumos horarios)
main.py            # Orquestación del flujo completo
requirements.txt   # Dependencias (requests, python-dotenv)
```

Puedes seguir usando `python main.py` tras configurar tu entorno y el archivo `.env`.

## Flujo del ejemplo
1. **Autenticación**: Obtiene un token de acceso
2. **Verificar contrato**: Comprueba si el CUPS existe en el proyecto
3. **Crear contrato**: Si no existe, lo crea con la tarifa y potencias especificadas
4. **Actualizar contrato**: Si existe pero tiene tarifa/potencias diferentes, las actualiza
5. **Insertar consumos**: Genera e inserta datos de ejemplo de consumos horarios

