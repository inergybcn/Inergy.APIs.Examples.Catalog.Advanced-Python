# Inergy.Examples.IntegrationAPIs-Python (Advanced)
Ejemplo avanzado de uso de las APIs de Inergy, escrito en python

## Descripción
Este ejemplo demuestra cómo:
- Obtener token de autenticación
- Verificar y crear elementos en el catálogo (si no existen)
- Obtener el catálogo de contratos de un proyecto
- Verificar si un contrato (CUPS) existe en el proyecto
- Crear un nuevo contrato si no existe (POST)
- Vincular contratos a elementos existentes
- Verificar y actualizar la tarifa y potencias de un contrato (PUT)
- Insertar consumos horarios mediante la API de Timeseries

## APIs utilizadas
Las URLs son de dev, ya que todas las pruebas deben hacerse en el entorno de test
- **Auth API**: https://auth-dev.inergy.online
- **Catalog API**: https://sie-api-catalog-dev.inergy.online
- **Timeseries API**: https://timeseries-dev.inergy.online

## Cómo ejecuto este ejemplo?
Crearemos un archivo con las variables de entorno `.env` (puedes copiar `.env.example` como base) que tendrá este contenido:
```
API_AUTH_URL=https://auth-dev.inergy.online
API_CATALOG_URL=https://sie-api-catalog-dev.inergy.online
API_TIMESERIES_URL=https://timeseries-dev.inergy.online
API_EMAIL=#tu_correo_con_cuenta_inergy
API_PASSWORD=#password

ENABLE_LOGGING=true
API_SSL_VERIFY=true            # (opcional) poner false para ignorar SSL en DEV (no recomendado)
API_CA_BUNDLE=certs/dev-ca.pem # (opcional) ruta a CA propia para confiar certificados locales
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

## Actualización de tarifa y potencias 

El ejemplo incluye la actualización de la tarifa (rate) y las potencias (powers) de un contrato, soportando el campo `dateChange` para indicar desde qué fecha aplicar el cambio.

- En `values_example.json` puedes configurar:
	- `contract_rate`: `{ "idRate": 13, "dateChange": "YYYY-MM-DD" }`
	- `contract_powers`: `{ "powers": [..6 valores..], "dateChange": "YYYY-MM-DD" }`
- El `main.py` detecta automáticamente `dateChange` (si está definido) y lo pasa a `check_and_update_contract_data(...)`.
- Los endpoints utilizados son:
	- `PUT /project/{idProject}/contract/{idContract}/rate` con payload `{ "rate": <idRate>, "dateChange": "YYYY-MM-DD" }`
	- `PUT /project/{idProject}/contract/{idContract}/powers` con payload `{ "rate": <idRate>, "powers": [..6 valores..], "dateChange": "YYYY-MM-DD" }`

Consulta la guía detallada en `docs/UPDATE_RATE_POWERS.md`.

## Configuración

### Archivo `values_example.json`
El script carga la configuración desde `values_example.json`. Este archivo contiene:

- **project**: ID del proyecto donde operar
- **element**: Datos del elemento a verificar/crear (código, nombre, tipología, dirección, etc.)
- **contract**: Datos del contrato a verificar/crear (CUPS, tarifa, potencias, fechas, etc.)
- **notes**: Comentarios sobre IDs de catálogos y su significado

Edita `values_example.json` para ajustar:
- IDs de catálogo (`idSource`, `idSubSource`, `idZone`, `idRate`, `idTypology`)
- Código y nombre del elemento
- CUPS y número de contrato
- Fechas de vigencia
- 6 potencias contratadas en kW

**Importante**: Verifica los IDs contra los catálogos de la API:
- `/sources` para idSource
- `/subsources` para idSubSource
- `/zones` para idZone
- `/rates` o `/rates/{idSource}` para idRate
- `/typologies/{idProject}` para idTypology
- `/element-uses` para idUse

## Estructura del proyecto
Se ha dividido el código en módulos para facilitar su mantenimiento:

```
config.py           # Carga de variables de entorno (.env)
logging_utils.py    # Función de logging condicional (habilitable vía ENABLE_LOGGING)
auth.py             # Obtención de token de autenticación
catalog.py          # Operaciones CRUD sobre elementos y contratos (CUPS)
timeseries.py       # Inserción de datos de consumo horario
data_utils.py       # Generación de datos de ejemplo (consumos horarios)
models.py           # Modelos de datos (ElementPayload, ContractPayload)
utils.py            # Funciones auxiliares (carga JSON, builders de payloads)
main.py             # Orquestación del flujo completo
values_example.json # Valores de ejemplo para elementos y contratos
requirements.txt    # Dependencias (requests, python-dotenv)
http_client.py      # Sesión HTTP compartida con control de verificación SSL/CA
```

Tras configurar tu entorno (`.env`) y ajustar `values_example.json`, ejecuta `python main.py`.

### Certificados SSL en entorno local (localhost)

Si tu API corre en `https://localhost:PORT` con un certificado auto-firmado, tendrás un error
`CERTIFICATE_VERIFY_FAILED`. Opciones:

1. (Recomendado) Exportar e instalar la CA de desarrollo en el almacén de Windows y usar `API_CA_BUNDLE`.
2. Establecer `REQUESTS_CA_BUNDLE` apuntando a tu fichero `.pem`.
3. Como último recurso para desarrollo: `API_SSL_VERIFY=false` (se desactiva la verificación y se ocultan warnings).

Ejemplo para .NET dev-certs:

```powershell
dotnet dev-certs https --export-path certs/dev.pfx --password P@ssw0rd!
# Convertir PFX a PEM (requiere OpenSSL instalado):
openssl pkcs12 -in certs/dev.pfx -nokeys -out certs/dev-ca.pem -passin pass:P@ssw0rd!
```

Luego en `.env`:
```
API_CA_BUNDLE=certs/dev-ca.pem
```

Evita dejar `API_SSL_VERIFY=false` en commits o entornos productivos.

## Flujo del ejemplo
1. **Autenticación**: Obtiene un token de acceso
2. **Verificar/crear elemento**: Busca el elemento por código; si no existe, lo crea
3. **Verificar contrato**: Comprueba si el CUPS existe en el proyecto
4. **Crear contrato**: Si no existe, lo crea vinculado al elemento
5. **Actualizar contrato**: Si existe pero tiene tarifa/potencias diferentes, las actualiza
6. **Insertar consumos**: Genera e inserta datos de ejemplo de consumos horarios


## Autor
**Javi Gárate** - [github.com/jginternational](https://github.com/jginternational)
