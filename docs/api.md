# REST API
Base path `/api/v1/`. Swagger: `/api/v1/docs/`; schema: `/api/v1/schema/`.

| Path | Purpose |
|---|---|
| auth/login/ | Obtain JWT credentials |
| auth/refresh/ | Refresh token |
| auth/logout/ | Logout / token blacklist |
| profile/ | Account profile |
| profile/password/ | Password change |
| users/ | User management |
| departments/ | Department CRUD |
| employees/ | Employee CRUD |
| projects/ | Project CRUD |
| notifications/ | Notification listing |
| notifications/read-all/ | Mark all read |
| notifications/{id}/state/ | Notification state |

Use `Authorization: Bearer <access_token>` for protected requests. Permissions depend on role and endpoint. Consult generated OpenAPI for exact methods, fields and response codes; never assume every role can write every resource.
