# TicketDesk

Lightweight IT support ticket tracker (FastAPI + PostgreSQL). Built for the TicketDesk Cloud Deployment POC.

## Run locally with Docker
1. Copy `.env.example` to `.env` and set `DB_PASSWORD` and `SECRET_KEY`.
2. `docker compose up --build`
3. Open http://localhost:8000, click Register, then create tickets.

## Run locally without Docker (SQLite)
1. `python -m venv venv` then activate it
2. `pip install -r requirements.txt -r requirements-dev.txt`
3. `uvicorn app.main:app --reload`
4. Open http://localhost:8000

## Tests
`pytest -q`

## Settings (environment variables)
| Name | Purpose | Default |
|---|---|---|
| DATABASE_URL | Database connection | SQLite file |
| SECRET_KEY | Signs login sessions | random per start |
| S3_BUCKET | Store attachments in S3 | empty = local disk |
| AWS_REGION | AWS region | ap-south-1 |
| MAX_UPLOAD_MB | Attachment size limit | 5 |

## Folders
- `app/` application code, `lambda/` S3-triggered function, `sql/` schema, `tests/` automated tests
- `terraform/` is added in the AWS phase
