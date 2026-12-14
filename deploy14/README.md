# Phase 14
Run installer from existing project root. Docker Desktop must use Linux containers. Inspect .dockerignore for any additional secrets before building. Existing requirements.txt must be Linux compatible. Local HTTP preview only; no public exposure. Run from project root:

    docker compose -f deploy14/compose.yaml --env-file deploy14/.env config --quiet
    docker compose -f deploy14/compose.yaml --env-file deploy14/.env up -d --build
    docker compose -f deploy14/compose.yaml --env-file deploy14/.env exec web python manage.py createsuperuser
    docker compose -f deploy14/compose.yaml --env-file deploy14/.env exec web python manage.py setup_roles
    python deploy14/smoke.py
    docker compose -f deploy14/compose.yaml --env-file deploy14/.env exec web python manage.py test -v 2

Use http://127.0.0.1:8080. Existing DB is untouched. Stop with compose down (never down -v unless intentionally deleting data). Backup with python deploy14/backup.py; restore into a new database with python deploy14/backup.py restore-new PATH. Media volume needs a separate backup. Uploaded media is deliberately not served publicly; profile picture delivery needs an authenticated media endpoint or reviewed public-media policy. For public production configure TLS at Nginx, trusted hosts and origins, set ADMINPRO_PRODUCTION=1, adjust health check to use a trusted host and HTTPS proxy header, configure HTTPS forwarding only from trusted proxy, and run check --deploy. Do not expose current HTTP configuration publicly. Verify all tests and image dependencies locally. Docker images use major tags; pin reviewed digests before release.
