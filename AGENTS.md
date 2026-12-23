# Mantenimiento del ejemplo avanzado en Python

- `main.py` coordina el flujo. Mantén la carga de entorno en `config.py`, HTTP de Catálogo en `catalog.py` y HTTP de consumos en `timeseries.py`.
- Si cambian las variables, revisa `.env.example` y [README.md](README.md). Para cambios de campos o formatos, revisa `values_example.json`, los constructores de `utils.py`, la serialización de `models.py` y las rutas aplicables de `docs/catalog_api.json`.
- Comprueba tarifa y potencias como operaciones independientes. El flujo actual da prioridad a potencias si los dos valores difieren y pasa el `dateChange` correspondiente a cada petición.
- Para cambios de consumos, comprueba el intervalo horario, los metadatos de consulta y la comparación entre el `datetime` enviado y el `datetime_UTC` devuelto.
- Para pruebas locales usa respuestas HTTP simuladas y conserva datos sintéticos en el JSON versionado. El flujo real escribe en Catálogo y, si está habilitada, en Timeseries. Usa un proyecto de pruebas autorizado para comprobaciones con API y revisa los resultados de las escrituras antes de repetirlas.

## Verificación local

Desde la raíz con el entorno virtual seleccionado:

```sh
python -m py_compile main.py auth.py catalog.py config.py data_utils.py logging_utils.py models.py timeseries.py utils.py
python -m json.tool values_example.json
git diff --check
```

Estos comandos comprueban sintaxis y formato sin enviar solicitudes.
