# Gestión de contratos y consumos de SIE con Python

Ejemplo avanzado de las APIs de Inergy. Autentica una cuenta, busca o crea un elemento y un contrato en el Catálogo y compara su tarifa y potencias. Con Timeseries configurada, carga consumos horarios de ejemplo y lee los datos de vuelta para verificarlos.

**Ejecuta el ejemplo con un proyecto de pruebas.** El flujo puede crear elementos y contratos, actualizar datos del contrato y escribir consumos.

## Requisitos

- Python 3 con `pip` y `venv`.
- Una cuenta de Inergy con permiso para gestionar el Catálogo del proyecto de pruebas. Necesitas también permiso de lectura y escritura en Timeseries si habilitas la carga de consumos.

## Configuración

Copia [.env.example](.env.example) a `.env` en la raíz y rellena `API_EMAIL` y `API_PASSWORD`. La plantilla apunta al entorno de desarrollo. Mantén las URLs base sin barra final.

| Variable | Uso |
| --- | --- |
| `API_AUTH_URL` | URL base de Auth para obtener el token. |
| `API_CATALOG_URL` | URL base del Catálogo para consultar, crear y actualizar. |
| `API_TIMESERIES_URL` | URL base de Timeseries. Déjala vacía para omitir la escritura y la comprobación de consumos. |
| `API_EMAIL`, `API_PASSWORD` | Credenciales de la cuenta de Inergy. Se guardan en `.env`, que está excluido de Git. |
| `ENABLE_LOGGING` | Con `true`, muestra cada paso y sus posibles errores. La plantilla lo activa. |

Adapta [values_example.json](values_example.json) antes de ejecutar:

| Sección | Datos que usa el ejemplo |
| --- | --- |
| `project.id` | ID del proyecto de pruebas asignado por Inergy. |
| `element` | Código con el que se busca el elemento y datos para crearlo si falta. |
| `contract` | CUPS con el que se busca el contrato y valores iniciales para crearlo, incluida la tarifa y las seis potencias en kW. |
| `contract_rate` | `idRate` objetivo y `dateChange` opcional para la actualización de tarifa. |
| `contract_powers` | Seis potencias objetivo en kW y `dateChange` opcional para su actualización. |

Introduce las fechas con el formato `YYYY-MM-DD`. Comprueba los identificadores de origen, suborigen, zona, tarifa, uso y tipología con los catálogos del entorno de pruebas. Puedes consultar la [especificación de Catálogo](docs/catalog_api.json) incluida en el repositorio.

## Ejecutar

Ejecuta desde la raíz, ya que el script abre `values_example.json` mediante una ruta relativa.

En PowerShell:

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
# Edita .env y values_example.json antes de ejecutar.
.\.venv\Scripts\python.exe main.py
```

En Linux o macOS:

```sh
cp -n .env.example .env
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
# Edita .env y values_example.json antes de ejecutar.
.venv/bin/python main.py
```

Copia la plantilla solo la primera vez. Si el script termina con un error o parece detenerse sin salida, comprueba `ENABLE_LOGGING` y revisa el resultado de cada operación antes de repetir la ejecución.

## Qué hace el script

1. Obtiene el token en Auth y busca el elemento por código. Si no lo encuentra, intenta crearlo.
2. Busca el CUPS en el proyecto. Si falta, da de alta el contrato vinculado al elemento y comprueba que aparezca en el Catálogo.
3. Compara los valores del contrato con los objetivos. Si difieren las potencias, envía la actualización de potencias. Si solo difiere la tarifa, actualiza la tarifa. Si difieren ambas, la tarifa queda pendiente en esa ejecución.
4. Si `API_TIMESERIES_URL` tiene valor, genera 24 lecturas horarias de ejemplo a partir del 1 de enero de 2025 en UTC. Las envía a `/contract/{cups}/consumption` y comprueba los valores devueltos mediante una consulta al mismo endpoint.

## Archivos principales

| Archivo | Responsabilidad |
| --- | --- |
| [main.py](main.py) | Coordina el flujo de Auth, Catálogo y Timeseries. |
| [config.py](config.py), [auth.py](auth.py), [logging_utils.py](logging_utils.py) | Cargan el entorno, obtienen el token y controlan los mensajes por consola. |
| [catalog.py](catalog.py) | Consulta, alta y actualización de elementos y contratos. |
| [utils.py](utils.py), [models.py](models.py) | Cargan la configuración, transforman fechas y construyen los cuerpos de las solicitudes. |
| [timeseries.py](timeseries.py), [data_utils.py](data_utils.py) | Generan, insertan y comprueban consumos horarios. |

Consulta [AGENTS.md](AGENTS.md) para mantener o verificar el ejemplo.

Autor: [Javi Gárate](https://github.com/jginternational).
