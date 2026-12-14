# Deployment
Phase 14 is a loopback HTTP deployment, not a public HTTPS configuration. Keep Nginx bound to 127.0.0.1 until TLS, trusted hosts, proxy header handling, secure cookies, media authorization and production checks are configured.

Ensure the existing web environment mapping retains DJANGO_SETTINGS_MODULE and ADMINPRO_REDIS_URL and includes:
```yaml
SECRET_KEY: ${ADMINPRO_SECRET_KEY:?required}
DB_NAME: ${POSTGRES_DB:?required}
DB_USER: ${POSTGRES_USER:?required}
DB_PASSWORD: ${POSTGRES_PASSWORD:?required}
DB_HOST: db
DB_PORT: "5432"
```
Do not replace working credentials or rotate keys casually. The Phase 15 installer does not modify Compose.

Verify `docker compose -f deploy14/compose.yaml --env-file deploy14/.env ps`, `python deploy14/smoke.py`, and `docker compose -f deploy14/compose.yaml --env-file deploy14/.env exec web python manage.py test -v 2`.

Use deploy14/backup.py for database backups and test restoration into a separate database. Back up media separately. Never run down -v unless intentional data destruction is desired. Before public launch run Django check --deploy using actual production settings and resolve findings; enforce CSP only after compatibility testing.
