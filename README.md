# Wiremit Transfers Service (v1)

REST API and PostgreSQL schema for Wiremit's USD transfer service (`$10` to `$1,000` transfer amount, `3%` fee with a `$2.00` minimum fee, customer pays `amount + fee`).

## How to Start the Service
1. Ensure Docker Desktop is running.
2. From the repository root, start PostgreSQL and the API:
   ```bash
   docker compose up --build -d