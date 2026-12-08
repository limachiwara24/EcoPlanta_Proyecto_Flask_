# EcoPlanta

Sistema web para gestionar plantas, ubicaciones, responsables y actividades de cuidado, desarrollado con Flask y Application Factory.

## Requisitos
- Python 3.10 o superior
- pip

## Instalación en Windows (PowerShell)
```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python seed.py
python run.py
```
Abrir http://127.0.0.1:5000

## Acceso inicial
- Correo: admin@ecoplanta.com
- Contraseña: Admin123*

Cambia esta contraseña después del primer ingreso.

## Migraciones
El proyecto inicializa las tablas al arrancar para facilitar la primera prueba. Para administrar cambios de modelos con Flask-Migrate:
```powershell
flask --app run.py db init
flask --app run.py db migrate -m "estructura inicial"
flask --app run.py db upgrade
```
No ejecutes `db init` si la carpeta migrations ya existe.

## Render
1. Sube el proyecto a un repositorio público de GitHub.
2. Crea una base de datos PostgreSQL en Render.
3. Crea un Web Service conectado al repositorio.
4. Build command: `pip install -r requirements.txt`
5. Start command: `gunicorn wsgi:app`
6. Configura `SECRET_KEY` y `DATABASE_URL` en Environment.

## Nota de alcance
Incluye Application Factory, Flask-Login, roles, panel con métricas, 13 modelos relacionales, Bootstrap y módulos CRUD iniciales. Antes de una entrega de producción se recomienda añadir protección CSRF, validaciones más estrictas, pruebas automatizadas y revisión de permisos por cada operación.
