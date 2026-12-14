# Installation
## Windows development
From the repository root, use Python 3.13 and a running PostgreSQL server. Create a dedicated database and role with permission to create test databases.
```powershell
py -3.13 -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```
Set the environment variables expected by config/settings.py in your shell or existing local environment loader: SECRET_KEY, DB_NAME, DB_USER, DB_PASSWORD, DB_HOST, DB_PORT. Use a generated secret and your own database credentials. Inspect settings for additional requirements; do not commit real values. Keep ADMINPRO_PRODUCTION=0 for local HTTP.
```powershell
python manage.py migrate
python manage.py createsuperuser
python manage.py setup_roles
python manage.py check
python manage.py test -v 2
python manage.py runserver
```
Open http://127.0.0.1:8000/. For existing installations, do not recreate users or databases unnecessarily.

## Docker
For a fresh clone only, run `python scripts/init_docker_env.py` to generate deploy14/.env. It refuses to replace existing credentials. Existing deployments keep their .env. Ensure the web service passes the DB_* and SECRET_KEY variables; see deployment.md.
```powershell
docker compose -f deploy14/compose.yaml --env-file deploy14/.env config --quiet
docker compose -f deploy14/compose.yaml --env-file deploy14/.env up -d --build
docker compose -f deploy14/compose.yaml --env-file deploy14/.env exec web python manage.py createsuperuser
docker compose -f deploy14/compose.yaml --env-file deploy14/.env exec web python manage.py setup_roles
```
Open http://127.0.0.1:8080/. Existing local users are not automatically migrated.
