# Actualización de Tarifa y Potencias con dateChange

Este documento explica cómo actualizar la tarifa (rate) y las potencias (powers) de un contrato utilizando el campo `dateChange` para especificar cuándo debe aplicarse el cambio.

## Campo dateChange

El campo `dateChange` permite especificar la fecha a partir de la cual debe aplicarse el cambio de tarifa o potencias. El formato es `YYYY-MM-DD`.

**Ejemplo:** `"2025-05-10"`

## Endpoints disponibles

### 1. PUT /project/{idProject}/contract/{cups}/rate

Actualiza únicamente la tarifa de un contrato.

**Payload:**
```json
{
  "idRate": 13,
  "dateChange": "2025-05-10"
}
```

**Código Python:**
```python
from catalog import update_contract_rate

result = update_contract_rate(
    token=token,
    project_id=PROJECT_ID,
    contract_id=contract_id,
    rate_id=13,
    date_change="2025-05-10" 
)
```

### 2. PUT /project/{idProject}/contract/{cups}/powers

Actualiza las potencias contratadas de un contrato.

**Payload:**
```json
{
  "powers": [3.3, 3.3, 0.0, 0.0, 0.0, 0.0],
  "dateChange": "2025-05-10"
}
```

**Código Python:**
```python
from catalog import update_contract_powers

result = update_contract_powers(
    token=token,
    project_id=PROJECT_ID,
    contract_id=contract_id,
    powers=[3.3, 3.3, 0.0, 0.0, 0.0, 0.0],
    date_change="2025-05-10"
)
```

## Configuración en values_example.json

El archivo `values_example.json` incluye dos secciones para configurar los valores de actualización:

### contract_rate
Valores para actualizar solo la tarifa:
```json
"contract_rate": {
  "idRate": 0,
  "dateChange": "2025-05-10"
}
```

### contract_powers
Valores para actualizar las potencias:
```json
"contract_powers": {
  "powers": [3.3, 3.3, 0.0, 0.0, 0.0, 0.0],
  "dateChange": "2025-05-10"
}
```

## Uso en el flujo principal

El script `main.py` automáticamente detecta si hay un `dateChange` configurado en el JSON y lo utiliza al actualizar el contrato:

```python
# El script lee dateChange del JSON
DATE_CHANGE = None
if "contract_rate" in values and "dateChange" in values["contract_rate"]:
    DATE_CHANGE = values["contract_rate"]["dateChange"]
elif "contract_powers" in values and "dateChange" in values["contract_powers"]:
    DATE_CHANGE = values["contract_powers"]["dateChange"]

# Lo pasa a la función de actualización
contract = check_and_update_contract_data(
    token, PROJECT_ID, contract, 
    TARGET_RATE, TARGET_POWERS, DATE_CHANGE
)
```

## Ejemplos de uso

El archivo `example_update_rate_powers.py` incluye tres ejemplos:

### 1. Actualizar solo la tarifa
```python
def example_update_rate_only():
    new_rate = values["contract_rate"]["idRate"]
    date_change = values["contract_rate"]["dateChange"]
    
    result = update_contract_rate(
        token, PROJECT_ID, contract_id, 
        new_rate, date_change
    )
```

### 2. Actualizar solo las potencias
```python
def example_update_powers_only():
    new_powers = values["contract_powers"]["powers"]
    date_change = values["contract_powers"]["dateChange"]
    
    result = update_contract_powers(
        token, PROJECT_ID, contract_id, 
        current_rate, new_powers, date_change
    )
```

### 3. Actualizar tarifa y potencias simultáneamente
```python
def example_update_rate_and_powers():
    new_rate = values["contract_rate"]["idRate"]
    new_powers = values["contract_powers"]["powers"]
    date_change = values["contract_powers"]["dateChange"]
    
    result = update_contract_powers(
        token, PROJECT_ID, contract_id, 
        new_rate, new_powers, date_change
    )
```

## Notas importantes

1. **dateChange es opcional**: Si no se proporciona, el cambio se aplica inmediatamente.

2. **Formato de fecha**: Debe ser `YYYY-MM-DD` (ISO 8601).

3. **update_contract_powers requiere rate**: Incluso si solo quieres actualizar las potencias, debes proporcionar el rate actual o el nuevo rate deseado.

4. **Verificación automática**: La función `check_and_update_contract_data()` compara automáticamente los valores actuales con los objetivo y solo actualiza si hay diferencias.

5. **Logs mejorados**: Las funciones ahora muestran el payload enviado en caso de error para facilitar el debugging.

## Ejecución de ejemplos

Para ejecutar los ejemplos:

```bash
# Configurar el entorno Python
python -m venv venv
.\venv\Scripts\Activate.ps1

# Instalar dependencias
pip install -r requirements.txt

# Editar values_example.json con tus valores

# Ejecutar el ejemplo
python example_update_rate_powers.py
```
