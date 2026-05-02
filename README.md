# API Gestor Colegio

API REST desarrollada con Flask para gestionar información académica conectándose a una base de datos Oracle.

## Descripción

- Proyecto en Python + Flask.
- Conecta con Oracle usando `oracledb`.
- Expone endpoints organizados por blueprints para estudiantes, profesores, secciones, materias, horarios, asistencia, reportes y más.
- Incluye documentación Swagger disponible en `/swagger`.

## Requisitos

- Python 3.10+ (o compatible)
- Oracle Client / Oracle Instant Client configurado si se usa `oracledb` en modo cliente.

## Instalación

1. Crear y activar un entorno virtual:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

2. Instalar dependencias:

   ```powershell
   pip install -r requirements.txt
   ```

## Configuración

Antes de ejecutar la API, define las variables de entorno necesarias para la conexión Oracle:

- `ORACLE_USER`: usuario de la base de datos Oracle
- `ORACLE_PASSWORD`: contraseña del usuario
- `ORACLE_DSN`: Data Source Name de Oracle, por ejemplo `localhost/orclpdb1`

En PowerShell:

```powershell
$env:ORACLE_USER = 'usuario'
$env:ORACLE_PASSWORD = 'contraseña'
$env:ORACLE_DSN = 'localhost/orclpdb1'
```

## Ejecución

Para iniciar la API en modo de desarrollo:

```powershell
.\.venv\Scripts\python.exe app.py
```

La aplicación se ejecutará por defecto en `http://127.0.0.1:5000`.

## Endpoints principales

La API registra los siguientes blueprints:

- `/api/estudiante`
- `/api/profesor`
- `/api/seccion`
- `/api/division`
- `/api/materia`
- `/api/tipo-asistencia`
- `/api/reporte`
- `/api/asistencia`
- `/api/leccion`
- `/api/dia-semana`

Cada blueprint contiene rutas CRUD y consultas específicas para su dominio.

## Documentación

- Swagger UI: `http://127.0.0.1:5000/swagger`
- OpenAPI spec: `http://127.0.0.1:5000/static/openapi_spec.json`

## Estructura del proyecto

- `app.py`: punto de entrada de la aplicación.
- `api/`: blueprints de la API.
- `models/`: modelos y utilidades de conexión.
- `static/openapi_spec.json`: especificación OpenAPI para Swagger.
- `requirements.txt`: dependencias del proyecto.

## Notas

- El archivo `routes.py` está presente pero no contiene rutas; la configuración de blueprints se realiza en `api/__init__.py`.
- Ajusta las rutas y variables de entorno según tu configuración de base de datos Oracle.

