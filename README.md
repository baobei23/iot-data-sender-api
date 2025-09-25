# IoT Data Sender API

A minimal FastAPI microservice to ingest IoT classroom detections into a SQL database (PostgreSQL/MySQL/SQLite). Designed to accept flexible JSON payloads while keeping a few common fields.

## Quickstart (local)

1. Create and activate a virtualenv (optional).
2. Copy env file:

```bash
cp .env.example .env
```

3. Edit `DATABASE_URL` as needed. For dev, SQLite works out of the box.

4. Install dependencies:

```bash
pip install -r requirements.txt
```

5. Run the server:

```bash
uvicorn app.main:app --reload
```

6. Open docs: `http://localhost:8000/docs`

## Configuration

-   `DATABASE_URL`: SQLAlchemy async URL. Examples:
    -   Postgres: `postgresql+asyncpg://user:pass@host:5432/dbname`
    -   MySQL/MariaDB: `mysql+asyncmy://user:pass@host:3306/dbname`
    -   SQLite (dev): `sqlite+aiosqlite:///./data.db`
-   `ALLOWED_API_KEYS`: comma-separated API keys. If empty, auth is disabled (for development only).
-   CORS variables to control access from frontends.

## API

### POST /detections

Ingest a detection from an IoT device. Idempotency supported via `idempotency_key` in body or `X-Idempotency-Key` header (paired with `device_id`).

Request body (flexible):

```json
{
    "device_id": "cam-001",
    "classroom_id": "room-a",
    "detection_type": "presence",
    "student_ids": ["stu-1", "stu-2"],
    "payload": { "confidence": 0.98, "frame": 123 },
    "detected_at": "2025-01-01T08:00:00Z",
    "idempotency_key": "device-msg-uuid"
}
```

Response 201:

```json
{
    "id": "uuid",
    "device_id": "cam-001",
    "classroom_id": "room-a",
    "detection_type": "presence",
    "student_ids": ["stu-1", "stu-2"],
    "payload": { "confidence": 0.98, "frame": 123 },
    "detected_at": "2025-01-01T08:00:00Z",
    "ingested_at": "2025-01-01T08:00:01Z"
}
```

Authentication: send `X-API-Key` header or `?api_key=` query if `ALLOWED_API_KEYS` is configured.

## Best practices when schema is not final

-   Start with a flexible envelope and a `payload` JSON column for unknowns.
-   Track a few stable fields early (`device_id`, `detected_at`, `detection_type`).
-   Use idempotency keys to prevent duplicates from unreliable networks.
-   Validate minimally now; add stricter Pydantic models as the schema stabilizes.
-   Implement a migration path:
    -   Add columns without breaking existing payloads.
    -   Backfill from `payload` into first-class columns as they become stable.
-   Log/keep raw payloads to support troubleshooting.
-   Version your payloads later with a `schema_version` field if needed.

## Docker

```bash
docker build -t iot-data-sender-api .
docker run --rm -p 8000:8000 --env-file .env iot-data-sender-api
```

## Notes on Moodle integration

This service ingests to a SQL database. To connect with Moodle:

-   Use Moodle's external DB enrolment or custom plugins to read from this DB, or
-   Add a separate worker that converts detections to Moodle-specific tables via Moodle Web Services.
