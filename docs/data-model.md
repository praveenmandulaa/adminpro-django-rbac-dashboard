# Data model and RBAC
Conceptual diagram (not a complete physical schema):
```mermaid
erDiagram
 USER }o--o{ GROUP : belongs_to
 GROUP }o--o{ PERMISSION : grants
 DEPARTMENT ||--o{ EMPLOYEE : contains
 PROJECT ||--o{ PROJECT_ASSIGNMENT : has
 EMPLOYEE ||--o{ PROJECT_ASSIGNMENT : assigned
```
The custom user model includes a primary role and Django groups. USER, ADMIN and SUPERADMIN are baseline roles; custom groups extend permissions. Business entities use protected department/employee relationships and unique project assignments. Audit and notification modules track application activity. Migrations and current models are authoritative; inspect them before extending the schema.
