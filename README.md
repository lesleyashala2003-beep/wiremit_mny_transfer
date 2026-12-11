# Wiremit Transfers Service (v1)

REST API and PostgreSQL schema for Wiremit's USD transfer service (`$10` to `$1,000` transfer amount, `3%` fee with a `$2.00` minimum fee, customer pays `amount + fee`).

## How to Start the Service
1. Ensure Docker Desktop is running.
2. From the repository root, start PostgreSQL and the API:
   ```bash
   docker compose up --build -d

# Wiremit Money Transfers API

A containerized REST API and PostgreSQL database for processing USD money transfers, calculating transaction fees, managing transfer lifecycles, and running operational SQL reports.

## Business Rules

- **Currency & Limits:** USD transfers between **$10.00** and **$1,000.00** (inclusive).
- **Fee Calculation:** **3%** of the transfer amount with a **$2.00 minimum fee**, rounded half-up (`ROUND_HALF_UP`) to 2 decimal places (`total = amount + fee`).
- **Lifecycle:** New transfers start in `PENDING` status. Only `PENDING` transfers can be cancelled (`CANCELLED`); attempting to cancel a `PAID`, `FAILED`, or already `CANCELLED` transfer returns `409 Conflict`.
- **Ownership:** A recipient must exist and belong to the sending customer.

## Prerequisites

- **Docker Desktop** (with Docker Compose)
- **Git**

## Setup & Running from Scratch

1. **Clone the repository and move into the project folder:**
   ```powershell
   git clone [https://github.com/lesleyashala2003-beep/wiremit_mny_transfer.git](https://github.com/lesleyashala2003-beep/wiremit_mny_transfer.git)
   cd wiremit_mny_transfer

# Project Structure
wiremit_mny_transfer/
├── .github/
│   └── workflows/
│       └── ci.yml           # GitHub Actions CI pipeline running pytest
├── app/
│   ├── __init__.py
│   ├── db.py                # PostgreSQL connection pool and health check
│   ├── fees.py              # Decimal fee calculation (3%, $2.00 minimum, ROUND_HALF_UP)
│   └── main.py              # FastAPI endpoints, request validation, and HTTP error handling
├── sql/
│   ├── schema.sql           # Tables, foreign keys, CHECK constraints, indexes, and seed data
│   └── queries.sql          # Three operational reporting queries
├── tests/
│   ├── __init__.py
│   ├── test_api.py          # Endpoint tests (valid/invalid transfers, status transitions)
│   └── test_fees.py         # Fee calculation unit tests across boundary values
├── .env.example             # Sample environment variables (no real secrets)
├── .gitignore               # Excludes .env, caches, and virtual environments
├── Dockerfile               # Python 3.12 container definition for the FastAPI service
├── docker-compose.yml       # Orchestrates PostgreSQL 17 and FastAPI with health checks
├── README.md                # Setup, API usage, testing, and SQL report documentation
└── requirements.txt         # Pinned Python dependencies