# Hospital Management System

A small internal hospital system: staff log in, see patients grouped by ward, open a patient's page
(personal info, diagnosis, medications, latest vitals, timeline) and act on it according to their role.

- **Server:** Python 3.12, FastAPI, PostgreSQL 16, SQLAlchemy 2 + Alembic, pytest
- **Client:** Angular 21 (standalone components, signals), Angular Material
- **Run:** Docker Compose (database, server, client, pgAdmin)

## Contents

- [Screenshots](#screenshots)
- [Setup and run](#setup-and-run)
- [Architecture](#architecture)
- [Login and permissions](#login-and-permissions)
- [API usage](#api-usage)
- [Example usage](#example-usage)
- [Handling the slow patient list](#handling-the-slow-patient-list)
- [Logging](#logging)
- [Database](#database)
- [Tests](#tests)
- [Limitations and next steps](#limitations-and-next-steps)

## Screenshots

**Login:** pick a staff member; each shows their role.

![Login](docs/screenshots/login.png)

**Patient list, loading:** the list endpoint is slow on purpose (3 s), so the first load shows a progress bar and a message.

![Patient list loading](docs/screenshots/patient-list-loading.png)

**Patient list:** patients grouped by ward, each with name, patient ID, national ID, diagnosis and last vitals time.

![Patient list](docs/screenshots/patient-list.png)

**Patient page (doctor):** personal info, latest vitals, diagnosis and medications, with the actions the role allows.

![Patient page](docs/screenshots/patient-page-doctor.png)

**Timeline:** every action on the patient, newest first, with who did it and when.

![Timeline](docs/screenshots/patient-timeline.png)

**Add vitals (doctor or nurse):**

![Add vitals](docs/screenshots/vitals-dialog.png)

**Change diagnosis (doctor only):**

![Change diagnosis](docs/screenshots/diagnosis-dialog.png)

**Patient page (secretary):** edit and delete the patient; no clinical actions.

![Patient page as secretary](docs/screenshots/patient-page-secretary.png)

**Add patient (secretary):** with an optional initial diagnosis.

![Add patient](docs/screenshots/add-patient-dialog.png)

## Setup and run

### With Docker (recommended)

Requirements: Docker with Docker Compose.

```bash
git clone https://github.com/tamuzs/hospital-management-system.git
cd hospital-management-system
cp .env.example .env
docker compose up --build
```

The server container's start command (in `server/Dockerfile`) runs three steps in order:
`alembic upgrade head` (create or update the tables),
`python -m app.seed` (add demo data, skipped if the database already has data)
and `uvicorn` (start the API).

| Service | URL |
|---|---|
| App (Angular) | http://localhost:4200 |
| API docs (Swagger) | http://localhost:8000/docs |
| pgAdmin (database UI) | http://localhost:5050 (login from `.env`) |

Useful commands:

```bash
# Reset to fresh demo data (deletes everything, then seeds again).
# `docker compose up --build` won't do this: its seed step is skipped when the database already has data.
docker compose exec server python -m app.seed --reset

# Stop and delete the database so the next `up` starts with a new database
docker compose down -v
```

### Without Docker (development)

Requirements: Python 3.12, Node 22.

The database runs in Docker:

```bash
cp .env.example .env
docker compose up -d db
```

Server (http://localhost:8000):

```bash
cd server
python3.12 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/alembic upgrade head
.venv/bin/python -m app.seed
.venv/bin/uvicorn app.main:app --reload
```

Client (http://localhost:4200):

`client/proxy.conf.json` forwards `/api` requests to the server on port 8000 (nginx's job in Docker).

```bash
cd client
npm install
npm start
```

## Architecture

```mermaid
flowchart LR
    subgraph Client["Client"]
        App["Angular app<br/>(served by nginx)"]
    end
    subgraph Server["Server (FastAPI)"]
        direction LR
        Routers["Routers"] --> Services["Services"] --> Repos["Repositories"]
    end
    DB[("PostgreSQL")]

    App -->|"HTTP /api + token"| Routers
    Repos -->|"SQL"| DB
```
**nginx** serves the built Angular app (sends its files to the browser) and forwards `/api` requests
to the server (proxy). The browser talks to one address (localhost:4200) for both, so the app needs no
server URL and no CORS setup.

**Server** (FastAPI), split by layer; each layer only calls the one below it:

```
server/app/
├── routers/       API layer: routes, auth dependencies, business error → HTTP status
├── services/      business logic: rules, timeline events, action logs (no HTTP, no SQL)
├── repositories/  data access: every query lives here
├── models/        SQLAlchemy tables
├── schemas/       Pydantic DTOs (JSON is camelCase)
├── enums/         Role, Ward, Sex, HealthPlan, TimelineEventType
├── core/          config, database session, JWT + roles, JSON logging, business errors
└── seed/          demo data
```

**Client** (Angular):

```
client/src/app/
├── pages/         routed screens: login, patient list, patient page
├── components/    dialogs: patient form, vitals, prescribe, diagnosis, and a shared confirm dialog
├── services/      one per server area: auth, patients, vitals, medications (HTTP calls + shared state)
├── models/        TypeScript types matching the API
├── enums/         roles, wards and their display labels
├── guards/        sends logged-out users to the login page
├── interceptors/  adds the token to every request; logs out on 401
└── utils/         shared utils
```

**SOLID, where it fits:**
- **Single responsibility:** each layer has one job: routers only handle HTTP, services only business
  rules, repositories only database queries. For example, changing how the latest vitals are loaded
  from the database only touches the repository.
- **Open/closed:** code should be open for extension, closed for modification. When you need new
  behaviour, you add code; you don't edit code that already works and is tested. `require_role(...)` builds the
  permission check for any roles, so a new endpoint gets its own rule (`require_role(Role.DOCTOR)`)
  without touching the auth code. Adding a ward is one new enum value and its label; no logic changes.
- **Dependency inversion:** a service doesn't create its own repository; it gets one from outside,
  in its constructor (`PatientService(repository)`). So the business logic isn't tied to one specific
  database class, and a different repository can be passed without changing the service (the unit
  tests pass a fake one).
- **Liskov / interface segregation:** no inheritance hierarchies or large interfaces here, so they don't really come up.

## Login and permissions

A real login flow isn't the point of the assignment, so login is a staff dropdown with no password.

- `POST /api/auth/login` gets a username and returns two things: a signed token (JWT, valid 8 hours)
  that holds the staff id, username and role, and the staff member's details for the client to show.
- The client saves both in the browser's `localStorage`. A page reload starts the app from scratch, but
  it reads them back from there, so you stay logged in and the toolbar still shows your name and role.
- The server doesn't remember who logged in, so every request must carry the token: an interceptor
  adds it as `Authorization: Bearer <token>`.
- On each request the server checks the token (401 if missing, changed or expired), then the role
  (403 and a `permission_denied` log line if the role isn't allowed).

| Action | Doctor | Nurse | Secretary |
|---|:-:|:-:|:-:|
| See patients and patient pages | ✅ | ✅ | ✅ |
| Insert vitals | ✅ | ✅ | |
| Mark medication as given | ✅ | ✅ | |
| Prescribe medication | ✅ | | |
| Change diagnosis | ✅ | | |
| Add / edit / delete patient | | | ✅ |

Editing a patient's personal info isn't in the assignment's role table; it's given to the secretary,
who also adds and deletes patients. The secretary can enter an initial diagnosis when adding a patient
(what they were admitted with); after that, only a doctor changes the diagnosis.

## API usage

Interactive docs with every endpoint and schema: http://localhost:8000/docs.

### Getting a token

The server doesn't keep a login session: each request proves who sent it by carrying a token.

1. Log in: `POST /api/auth/login` with `{"username": "nurse_joy"}` returns `{token, staff}`.
2. Send that token on **every** other request, in the header `Authorization: Bearer <token>`.
   Without it the server answers 401. In Swagger, click **Authorize** and paste the token once.

### Endpoints

Request and response bodies are JSON, with camelCase field names.

| Method | Path | Who | Does |
|---|---|---|---|
| POST | `/api/auth/login` | no token needed | log in |
| GET | `/api/staff` | no token needed | staff list for the login dropdown |
| GET | `/api/patients` | any role | patients grouped by ward (**3 s delay on purpose**) |
| GET | `/api/patients/{id}` | any role | patient page: info, diagnosis, medications, latest vitals, timeline |
| POST | `/api/patients` | secretary | add a patient, with an optional initial diagnosis |
| PATCH | `/api/patients/{id}` | secretary | update personal info (send only changed fields) |
| DELETE | `/api/patients/{id}` | secretary | delete a patient and all their data |
| PATCH | `/api/patients/{id}/diagnosis` | doctor | change the diagnosis |
| POST | `/api/patients/{id}/medications` | doctor | prescribe |
| POST | `/api/patients/{id}/medications/{medicationId}/given` | doctor, nurse | mark as given |
| POST | `/api/patients/{id}/vitals` | doctor, nurse | insert vitals |

Status codes: `401` no / invalid token, `403` role not allowed, `404` not found, `409` national ID
already exists, `400` update with no changes, `422` invalid input, `500` database error.

## Example usage

The seeded users are `dr_house` (doctor), `nurse_joy` (nurse) and `pam_beesly` (secretary); log in by
picking one, there are no passwords.

1. Open http://localhost:4200 and log in as `nurse_joy`.
2. The patient list loads (about 3 seconds). Open a ward and click a patient.
3. **Add vitals** → the vitals card and the timeline update right away.
4. Log in as `dr_house`: the patient page also offers **Change** (diagnosis) and **Prescribe**.
5. Log in as `pam_beesly`: **Add patient** on the list, edit and delete on a patient's page, no clinical actions.

## Handling the slow patient list

`GET /api/patients` waits 3 seconds on purpose (`PATIENT_LIST_DELAY_SECONDS` in `patient_service.py`),
to simulate a slow overview query. The client handles it like this:

- **First load:** a progress bar and the message "Loading patients, this can take a few seconds…".
- **Coming back to the list:** the last loaded list stays on screen (kept in `PatientService`) while a
  fresh one loads in the background, with only a thin progress bar. No waiting on every visit.
- **Your own changes show at once:** adding, editing or deleting a patient updates the kept list
  immediately, so it never shows stale data or a deleted patient during the 3 seconds.
- **Errors and timeouts:** if the request fails or takes more than 15 seconds, an error card offers
  **Try again**.
- **The slow call blocks nothing else:** the patient page has its own fast endpoint.

## Logging

Python's `logging` module with a JSON formatter (`core/logging.py`). Every log line is a JSON object
with `time`, `level`, `logger`, `message` and a fixed `event` name, plus that event's details. Log tools
can then filter by field, e.g. every `permission_denied` by one user, instead of searching text.

The events:

`login` (success / failed), `permission_denied`, `med_prescribed`, `med_given`, `vitals_inserted`,
`diagnosis_changed`, `patient_created`, `patient_updated`, `patient_deleted`, `database_error`.

```json
{"time": "2026-12-20T10:56:05.933511+00:00", "level": "WARNING", "logger": "auth", "message": "Permission denied", "event": "permission_denied", "staff_id": 2, "username": "nurse_joy", "role": "nurse", "method": "POST", "path": "/api/patients/4/medications"}
```

## Database

### Why PostgreSQL

**Why a relational database:** the data is tables that point to each other: a patient has many
medications, vitals and timeline events, and each action changes one of them and adds a timeline
event. A relational database handles exactly that:

- **Transactions:** several changes saved as one. Marking a medication as given updates the medication
  and adds a timeline event; either both are saved or neither, so the timeline never shows an action
  that failed.
- **Foreign keys:** a medication's `patient_id` must point to a real patient. With `ON DELETE CASCADE`,
  deleting a patient also deletes their medications, vitals and timeline, done by the database itself.
- **Constraints:** the database itself refuses bad data, e.g. a second patient with the same national ID.
- **Joins and indexes:** the patient list's "last vitals time" for every patient is one query, kept
  fast by an index.

MongoDB stores each record as one document; it fits when a record is read and written as a whole, but
here actions change separate parts of a patient and need them to stay consistent. Elasticsearch is
built for search, not as the main store for data like this.

**Why PostgreSQL and not another relational database (e.g. MySQL):** both would work. PostgreSQL is
open source, common for this kind of system, runs easily in Docker, and has features this project
uses, like returning a saved row's new id and time from the same insert.

### Data model

```mermaid
erDiagram
    staff ||--o{ timeline_events : ""
    patients ||--o{ medications : ""
    patients ||--o{ vitals : ""
    patients ||--o{ timeline_events : ""

    staff {
        int id PK
        string username UK
        enum role
    }
    patients {
        int id PK
        string national_id UK
        string first_name
        string last_name
        enum sex
        date birth_date
        enum health_plan
        enum ward
        string diagnosis "null = not yet diagnosed"
    }
    medications {
        int id PK
        int patient_id FK
        string name
        timestamp last_given_at
    }
    vitals {
        int id PK
        int patient_id FK
        int heart_rate
        int bp_systolic
        int bp_diastolic
        float temperature
        timestamp recorded_at
    }
    timeline_events {
        int id PK
        int patient_id FK
        int staff_id FK
        enum type
        string description
        timestamp created_at
    }
```

Every relationship is **one-to-many**: one patient has many medications, vitals and timeline events,
and one staff member records many timeline events.

**Why `id` and not the national ID as the patient's key:** the database gives each patient its own
number, and the national ID is a normal column that must be unique.

- **It can change:** a mistyped national ID can be fixed. Vitals, medications and timeline events point at
  the patient's key, so with our own `id` the fix is one change in one row.
- **It's private:** the key appears in URLs (`/patients/1`) and logs; a national ID shouldn't.

Two patients still can't share a national ID: the column is unique, and the API returns `409` for a duplicate.

## Tests

Six unit tests for the services and the role check (two each of normal behaviour, edge cases and
rules). They use a fake repository, so they need no database.

```bash
cd server
.venv/bin/python -m pytest
```

## Limitations and next steps

- **No live updates between users:** a page is fresh when it loads and after your own actions; other
  staff's changes show after a reload. Next step: server-sent events or WebSockets.
- **Same-field edits at the same time:** updates send only the changed fields, so two people editing
  different fields don't overwrite each other, but on the same field the last save wins. Next step:
  optimistic locking (a version column, 409 on a stale edit).
- **Seed through the services:** the seed writes rows straight to the database instead of using the
  services, because the services always stamp events with the current time and the demo needs a
  history over past days. Next step: pass the services the time to use (a "clock"), so the seed
  can use the services with past times.
