# Helpdesk Ticket System

A full-stack IT help desk. **Customers** raise tickets, **agents** work them through a strict status workflow with SLA deadlines, and **admins** manage users and categories. Built with FastAPI, React and PostgreSQL/SQLite, and covered by pytest and Playwright (TypeScript) tests.

![CI](https://github.com/SrilaxmiAnantha/helpdesk-ticket-system/actions/workflows/ci.yml/badge.svg)

## Demo

![Demo walkthrough](docs/demo.gif)

[Watch the full walkthrough (demo.webm)](docs/demo.webm)

| | |
|---|---|
| ![Login](docs/screenshots/01-login.png)<br>Login with demo accounts | ![Dashboard](docs/screenshots/02-dashboard.png)<br>Agent dashboard: status counts, 14-day chart, priority chart |
| ![Ticket list](docs/screenshots/03-ticket-list-filtered.png)<br>Ticket list filtered by status | ![Ticket detail](docs/screenshots/04-ticket-detail.png)<br>Ticket detail with comments, internal notes and activity history |
| ![SLA overdue](docs/screenshots/05-sla-overdue.png)<br>SLA overdue badges with the overdue-only filter | ![Create ticket](docs/screenshots/06-create-ticket-customer.png)<br>Customer creating a ticket |
| ![Customer view](docs/screenshots/07-customer-ticket-view.png)<br>Customer's view of a ticket (internal notes hidden) | ![Admin users](docs/screenshots/08-admin-users.png)<br>Admin user management |

## Features

- Three roles (customer, agent, admin) with server-side permission checks on every endpoint.
- Ticket status workflow: open, in progress, resolved, closed, with reopen. The API returns `allowed_transitions`, which drives the UI buttons.
- Priorities with SLA deadlines (urgent 4h, high 8h, medium 24h, low 72h) and overdue flagging.
- Comment thread with agent-only **internal notes** that are never sent to customers.
- Activity history (created, assigned, status and priority changes).
- Search, filter (status, priority, category, assignee, overdue), sort and pagination.
- Dashboard: counts by status and priority, 14-day chart, average resolution time, agent queue.
- Admin screens for users (role, activate/deactivate) and categories.
- JWT authentication with bcrypt-hashed passwords.

## Tech stack

| Layer | Technology |
|---|---|
| Backend | Python 3.13, FastAPI, SQLAlchemy 2.x, Alembic, Pydantic v2, PyJWT, bcrypt |
| Database | SQLite (local default), PostgreSQL via `DATABASE_URL` |
| Frontend | React, React Router, Vite (JavaScript) |
| Testing | pytest, Playwright with TypeScript (Page Object Model, API and UI projects) |
| Tooling | ruff, GitHub Actions CI |

## Architecture

```mermaid
flowchart LR
    Browser["React app (Vite, :5174)"] -->|"/api proxy"| API["FastAPI routers"]
    API --> Services["Services (business rules)"]
    Services --> ORM["SQLAlchemy models"]
    ORM --> DB[("SQLite or PostgreSQL")]
    API -.->|"JWT bearer auth + role checks"| Deps["deps.py"]
    Playwright["Playwright tests (:5175 / :8001)"] --> Browser
    Playwright --> API
```

The backend is layered: **routers** (HTTP, validation, permissions) call **services** (workflow, visibility, SLA rules) which use **models** (SQLAlchemy). Customers are restricted to their own tickets in one place (`visibility_filter`), and hidden tickets return 404 rather than 403.

## Project structure

```
helpdesk-ticket-system/
├── backend/
│   ├── app/
│   │   ├── routers/        # auth, users, categories, tickets, dashboard, testing
│   │   ├── services/       # tickets (workflow, visibility), dashboard
│   │   ├── schemas/        # Pydantic request/response models
│   │   ├── models.py  config.py  security.py  deps.py  seed.py  main.py
│   ├── alembic/            # migrations
│   ├── tests/              # pytest suite
│   └── .env.example
├── frontend/
│   ├── src/ (api, components, context, pages, styles, utils)
│   └── .env.example
├── e2e/
│   ├── pages/              # Page Objects
│   ├── tests/ (ui, api, auth.setup.ts)
│   ├── fixtures/  utils/  playwright.config.ts
├── scripts/py.mjs          # cross-platform venv Python launcher
├── .github/workflows/ci.yml
├── SPEC.md
└── package.json            # root convenience scripts
```

## Setup

Requirements: Python 3.13, Node 20+ (developed on Node 24). Commands are for Git Bash; run them from the project root.

### Option A: local SQLite (no database install)

```bash
npm install                      # root scripts (concurrently)
npm run setup                    # venv + backend deps, frontend deps, e2e deps + Chromium
cp backend/.env.example backend/.env
npm run db:migrate               # create the schema
npm run db:seed                  # demo users, categories, tickets
```

### Option B: PostgreSQL

Create a database, then point `DATABASE_URL` at it in `backend/.env`:

```bash
DATABASE_URL=postgresql://helpdesk:helpdesk@localhost:5432/helpdesk
JWT_SECRET=<a long random string>
```

Then run `npm run db:migrate` and `npm run db:seed` as above. Plain `postgresql://` URLs are rewritten to the psycopg 3 driver automatically. The API refuses to start with a placeholder `JWT_SECRET` on a non-SQLite database. Generate a secret with `python -c "import secrets; print(secrets.token_urlsafe(48))"`.

### Environment variables

| Variable | Default | Purpose |
|---|---|---|
| `DATABASE_URL` | `sqlite:///./helpdesk.db` | Database connection |
| `JWT_SECRET` | placeholder | Token signing key (set your own) |
| `JWT_EXPIRE_MINUTES` | 480 | Token lifetime |
| `CORS_ORIGINS` | `http://localhost:5174` | Allowed browser origins |
| `BCRYPT_ROUNDS` | 12 | Password hashing cost |
| `E2E` | false | Enables `POST /api/test/reset` (tests only) |

## Running

```bash
npm run dev          # API on http://127.0.0.1:8000, UI on http://localhost:5174
npm run build        # production frontend build
```

Interactive API docs: http://127.0.0.1:8000/docs

## Testing

```bash
npm run lint:api     # ruff
npm run test:api     # pytest: auth, permissions, workflow, SLA, comments, filters, dashboard, admin
npm run test:e2e     # Playwright (Chromium): setup, UI specs, API specs
npm --prefix e2e run report   # open the HTML report
```

- **pytest** uses a temporary SQLite database per test and checks permission boundaries (customer isolation, internal notes, role restrictions) as well as business rules.
- **Playwright** logs in once per role (`storageState` in `e2e/.auth`), uses Page Objects, and resets the data through `/api/test/reset`. It runs its own API (port 8001, `e2e.db`) and UI (port 5175), so it never clashes with dev servers.

## API reference

Base path `/api`. Authenticate with `Authorization: Bearer <token>`. Errors are `{"detail": "message"}`; validation errors use the FastAPI 422 format.

| Method | Path | Roles | Description |
|---|---|---|---|
| POST | `/auth/register` | public | Register a customer account |
| POST | `/auth/login` | public | Log in, returns JWT and user |
| GET | `/auth/me` | any | Current user |
| GET | `/users` | admin | List users (`role`, `q` filters) |
| GET | `/users/assignees` | agent, admin | Active agents and admins |
| PATCH | `/users/{id}` | admin | Change role or active flag (not self) |
| GET | `/categories` | any | List categories |
| POST | `/categories` | admin | Create category |
| PATCH | `/categories/{id}` | admin | Update category |
| DELETE | `/categories/{id}` | admin | Delete (409 if in use) |
| GET | `/tickets` | any (customers: own) | List with filters, sort, pagination |
| POST | `/tickets` | any | Create ticket |
| GET | `/tickets/{id}` | any (customers: own) | Detail, comments, activity, allowed transitions |
| PATCH | `/tickets/{id}` | any (rules below) | Edit title, description, priority, category |
| POST | `/tickets/{id}/status` | any (rules below) | Change status |
| POST | `/tickets/{id}/assign` | agent, admin | Assign or unassign |
| DELETE | `/tickets/{id}` | admin | Delete ticket |
| POST | `/tickets/{id}/comments` | any (visible tickets) | Add public comment or internal note |
| GET | `/dashboard` | any (scoped) | Statistics and agent queue |
| GET | `/health` | public | Health check |
| POST | `/test/reset` | public, only when `E2E=true` | Reset and reseed (tests) |

### Status workflow

```mermaid
stateDiagram-v2
    [*] --> open
    open --> in_progress: needs assignee
    in_progress --> resolved
    resolved --> closed
    resolved --> open: reopen
    closed --> open: reopen
```

## Permission matrix

| Action | Customer | Agent | Admin |
|---|---|---|---|
| Register / login / me | yes | yes | yes |
| List and view tickets | own only (else 404) | all | all |
| Create ticket | yes | yes | yes |
| Edit title/description | own, while open | yes | yes |
| Edit priority/category | no (403) | yes | yes |
| Change status | close/reopen own ticket | tickets assigned to self | all |
| Assign / unassign | no (403) | yes | yes |
| Delete ticket | no | no | yes |
| Public comment | own tickets (not closed) | any (not closed) | any (not closed) |
| Internal note (create / see) | no / no | yes / yes | yes / yes |
| Activity history | own tickets | all | all |
| Dashboard | own scope, no queue | all + queue | all + queue |
| Users and categories admin | no | no | yes |

## Demo credentials

Fictional local accounts created by `npm run db:seed`. Never use them in a real deployment.

| Role | Email | Password |
|---|---|---|
| Admin | `admin@helpdesk.test` | `Admin@123` |
| Agent | `agent1@helpdesk.test` | `Agent@123` |
| Agent | `agent2@helpdesk.test` | `Agent@123` |
| Customer | `customer@helpdesk.test` | `Customer@123` |
| Customer | `customer2@helpdesk.test` | `Customer@123` |
| Inactive customer (login blocked) | `inactive@helpdesk.test` | `Customer@123` |

## Resume bullet points

- Built a full-stack help desk (FastAPI, SQLAlchemy 2, React, Vite) with role-based access for customers, agents and admins, JWT authentication and bcrypt password hashing.
- Designed a ticket workflow engine with enforced status transitions, SLA deadlines and overdue detection, exposing `allowed_transitions` so the UI never duplicates business rules.
- Enforced data isolation on the server: customers cannot read other customers' tickets (404) and never receive agent-only internal notes, with tests covering each boundary.
- Modelled the schema with Alembic migrations and ran it on both SQLite and PostgreSQL, selected through a single `DATABASE_URL`.
- Wrote 100+ pytest tests and a Playwright + TypeScript suite (Page Object Model, per-role storage state, API and UI projects) running against an isolated database.
- Set up GitHub Actions CI to lint, test against PostgreSQL, build the frontend and run end-to-end tests.
