# AdminPro | Django RBAC Management Platform

![Python](https://img.shields.io/badge/Python-3.13-blue) ![Django](https://img.shields.io/badge/Django-Backend-092E20) ![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-336791) ![Release](https://img.shields.io/badge/Release-v1.0.0%20candidate-orange)

A reusable management platform with role-based access, business CRUD, REST APIs, audit trails and notifications. Designed for extension into internal business applications.

## Features
- USER, ADMIN, SUPERADMIN and configurable group permissions
- Responsive dashboards, account settings and user management
- Departments, employees, projects and assignments
- JWT authentication, OpenAPI and Swagger
- Audit activity, notification center, login protection and API throttling
- PostgreSQL, Redis, Gunicorn and Nginx deployment

## Architecture
```mermaid
flowchart TD
 B[Browser / API client] --> N[Nginx]
 N --> G[Gunicorn / Django]
 G --> A[Accounts and RBAC]
 G --> D[Dashboard and business CRUD]
 G --> R[REST API]
 G --> L[Audit and notifications]
 G --> P[(PostgreSQL)]
 G --> C[(Redis)]
 N --> S[Static volume]
```

## Quick start
See [installation](docs/installation.md) for Windows and Docker instructions. Docker uses a separate database; local accounts are not copied automatically.

## Documentation
[API](docs/api.md) · [Data model and RBAC](docs/data-model.md) · [Deployment](docs/deployment.md) · [Screenshots](docs/screenshots.md) · [Release checklist](docs/release.md)

## Quality
Phase 13 baseline: 77 tests passed locally. Phase 14: 77 tests executed in Docker; confirm final OK before release. CI runs the existing suite on PostgreSQL and checks dependencies. No public production deployment is claimed.

## License
No license is granted by this package until the repository owner selects and approves one. See [license guidance](docs/license.md).
