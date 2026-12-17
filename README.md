# HRMS Central

A multi-site HRMS and payroll application with a FastAPI backend, React/TypeScript frontend, and PostgreSQL database.

## Run with Docker

Install Docker Desktop with Docker Compose v2, then run these commands from the repository root in PowerShell:

```powershell
Copy-Item .env.example .env
# Set a unique SECRET_KEY in .env before deployment.
docker compose up --build -d
docker compose ps
```

Open:

- Frontend: http://localhost:5173
- Backend API: http://localhost:8000
- API documentation: http://localhost:8000/docs

The database schema is applied automatically the first time the PostgreSQL data volume is created. To load optional development sample data, run:

```powershell
docker compose exec backend python seed.py
```

The seed script creates demo accounts with weak, known passwords. Use them only for local development; change all credentials and `SECRET_KEY` before deployment. `docker compose down` stops the services while preserving the database volume.

## Project structure

```text
hrms-central/
├── backend/
│   ├── app/
│   │   ├── api/v1/       # FastAPI routers: auth, employees, leaves, advances, payroll, etc.
│   │   ├── core/         # Configuration, database, auth
│   │   └── models/       # SQLAlchemy models
│   ├── alembic/          # Migration directory
│   ├── Dockerfile
│   ├── main.py
│   ├── requirements.txt
│   └── seed.py
├── database/
│   └── schema.sql        # Initial PostgreSQL schema
├── docs/
│   └── DEVELOPMENT.md
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/        # Attendance, employees, leaves, payroll
│   │   └── services/
│   ├── Dockerfile
│   ├── package.json
│   └── package-lock.json
├── .env.example
└── docker-compose.yml
```

Compose builds the backend with Python 3.12 and installs its pinned requirements, then installs frontend dependencies from `package-lock.json`. The frontend dependencies are also installed locally in `frontend/node_modules` for development and build checks.

## Main API endpoints

All versioned endpoints use the `/api/v1` prefix.

| Module | Endpoints |
|---|---|
| Health | `GET /`, `GET /health` |
| Authentication | `POST /api/v1/auth/login`, `POST /api/v1/auth/register` |
| Employees | `GET /api/v1/employees/`, `GET /api/v1/employees/count`, `GET /api/v1/employees/{employee_id}`, `POST /api/v1/employees/`, `PATCH /api/v1/employees/{employee_id}` |
| Organization | `GET /api/v1/org/sites`, `/factories`, `/departments`, `/sections` |
| Shifts | `GET /api/v1/shifts/` |
| Leaves | `GET` and `POST /api/v1/leaves/requests`, `POST /api/v1/leaves/requests/{request_id}/approve`, `POST /api/v1/leaves/requests/{request_id}/reject`, `GET /api/v1/leaves/balances/{employee_id}` |
| Advances | `GET` and `POST /api/v1/advances/`, `GET /api/v1/advances/{advance_id}/installments` |
| Payroll | `GET` and `POST /api/v1/payroll/runs`, `GET /api/v1/payroll/runs/{run_id}`, `GET /api/v1/payroll/runs/{run_id}/items`, `POST /api/v1/payroll/runs/{run_id}/generate`, `POST /api/v1/payroll/runs/{run_id}/approve` |

Interactive API reference: http://localhost:8000/docs
