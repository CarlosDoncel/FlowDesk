# FlowDesk

**Where development meets quality** — plataforma de gestión de proyectos y QA para equipos pequeños de desarrollo.

## Estructura

```
flowdesk/
├── frontend/    React + TypeScript + Vite + Tailwind
├── backend/     FastAPI + SQLAlchemy + PostgreSQL
└── docker-compose.yml
```

## Opción A — Correr todo con Docker (recomendado)

Requiere tener Docker Desktop instalado y corriendo.

```bash
cp backend/.env.example backend/.env
docker compose up --build
```

Esto levanta:
- **Frontend** en http://localhost:5173
- **Backend** en http://localhost:8000 (docs interactivas en http://localhost:8000/docs)
- **PostgreSQL** en el puerto 5432

La primera vez que levantes el backend con la base de datos vacía, corre las migraciones dentro del contenedor:

```bash
docker compose exec backend alembic upgrade head
```

## Opción B — Correr cada parte manualmente (sin Docker)

### Backend

Requiere Python 3.11+ y PostgreSQL corriendo localmente (o puedes apuntar `DATABASE_URL` a cualquier Postgres accesible).

```bash
cd backend
python -m venv venv

# Windows
venv\Scripts\activate
# Mac/Linux
source venv/bin/activate

pip install -r requirements.txt
cp .env.example .env
# edita .env si tu Postgres no usa las credenciales por defecto

alembic upgrade head
uvicorn app.main:app --reload
```

La API queda en http://localhost:8000, con documentación automática en `/docs`.

### Frontend

Requiere Node.js 18+.

```bash
cd frontend
npm install
npm run dev
```

La app queda en http://localhost:5173.

## Testing

### Backend (Pytest)

```bash
cd backend
pytest
```

Los tests corren contra SQLite en memoria — no necesitas PostgreSQL corriendo para testear.

### Frontend

```bash
cd frontend
npm run test
```

## Roles y permisos (RBAC)

| Rol | Puede |
|---|---|
| **Admin** | Todo: crear/editar/borrar proyectos, gestionar usuarios |
| **Developer** | Crear/editar tareas y proyectos, resolver bugs |
| **QA** | Reportar bugs, gestionar test cases, cambiar estados de testing |
| **Viewer** | Solo lectura |

Los permisos se validan **en el backend** (`app/core/permissions.py`), no solo ocultando botones en el frontend.

## Roadmap

- [x] Etapa 1 — MVP: auth, RBAC, proyectos, tasks Kanban, bugs, Postgres, API REST, frontend responsive
- [ ] Etapa 2 — Testing Center, Analytics, Activity Feed, Notifications, Search, Project Health
- [ ] Etapa 3 — Smart Task Assistant, integración GitHub Actions, mejoras CI/CD
