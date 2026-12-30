# Nexgile – FactoryIQ Manufacturing Excellence Portal (Backend)

Django + Django REST Framework backend API for manufacturing excellence across 9 domain apps.

## Tech Stack
- Python 3.14 / Django 5.2 / Django REST Framework
- SQLite + Django ORM
- JWT Authentication (`djangorestframework-simplejwt` with refresh rotation & blacklisting)
- Filtering, Searching, Ordering (`django-filter`) & Pagination
- OpenAPI / Swagger docs (`drf-spectacular`)
- Postman collection included at `postman/Nexgile_FactoryIQ_API.postman_collection.json`

## Apps & Base API Routes
| App | Base Route |
|---|---|
| `accounts` | `/api/v1/accounts/` |
| `projects` | `/api/v1/projects/` |
| `production` | `/api/v1/production/` |
| `quality` | `/api/v1/quality/` |
| `supply_chain` | `/api/v1/supply-chain/` |
| `after_sales` | `/api/v1/after-sales/` |
| `documents` | `/api/v1/documents/` |
| `analytics` | `/api/v1/analytics/` |
| `notifications` | `/api/v1/notifications/` |

Additional utility endpoints:
- Health Check: `GET /api/health/`
- OpenAPI Schema: `GET /api/schema/`
- Swagger UI: `GET /api/docs/`
- Redoc: `GET /api/redoc/`
- Django Admin: `/admin/`

## Quick Start
```powershell
.venv\Scripts\activate
python manage.py migrate
python manage.py seed_data
python manage.py runserver
```

## Sample Seeded Accounts (Password: `FactoryIQ@2026`)
| Email | Role | Type |
|---|---|---|
| `admin@nexgile.example` | `ADMIN` | Internal |
| `pm@nexgile.example` | `PROGRAM_MANAGER` | Internal |
| `production@nexgile.example` | `PRODUCTION_MANAGER` | Internal |
| `quality@nexgile.example` | `QUALITY_ENGINEER` | Internal |
| `supply@nexgile.example` | `SUPPLY_CHAIN_MANAGER` | Internal |
| `support@nexgile.example` | `SUPPORT_ENGINEER` | Internal |
| `docs@nexgile.example` | `DOCUMENT_CONTROLLER` | Internal |
| `buyer@aerodyne.example` | `CUSTOMER_ADMIN` | Customer |
| `viewer@medcore.example` | `CUSTOMER_VIEWER` | Customer |

## Customer Isolation & RBAC
- Internal users can access all records subject to role-based write permissions.
- Customer users are strictly scoped to their own `Organization` across Projects, Production Work Orders/Inspections, NCRs/CAPAs, Shipments, RMAs, Warranty Claims, Documents (only `is_customer_visible=True`), and Analytics.
- Public self-registration (`/api/v1/accounts/auth/register/`) always creates a `CUSTOMER_VIEWER` account to prevent privilege escalation.
