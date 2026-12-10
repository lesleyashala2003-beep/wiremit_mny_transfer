from decimal import Decimal
from typing import Optional
from fastapi import FastAPI, HTTPException, Query, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from app.db import get_connection
from app.fees import MAX_AMOUNT, MIN_AMOUNT, calculate_total

app = FastAPI(title="Wiremit Transfers API", version="1.0.0")

ALLOWED_STATUSES = {"PENDING", "PAID", "FAILED", "CANCELLED"}


class CreateTransferRequest(BaseModel):
    customerId: int = Field(..., gt=0)
    recipientId: int = Field(..., gt=0)
    amount: Decimal = Field(...)


@app.get("/health")
def health_check():
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT 1;")
                cur.fetchone()
        return {"status": "ok"}
    except Exception as exc:
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={"status": "error", "detail": f"Database unreachable: {exc}"},
        )


@app.post("/transfers", status_code=status.HTTP_201_CREATED)
def create_transfer(payload: CreateTransferRequest):
    if payload.amount < MIN_AMOUNT or payload.amount > MAX_AMOUNT:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Amount must be between {MIN_AMOUNT} and {MAX_AMOUNT} USD.",
        )

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id FROM customers WHERE id = %s;", (payload.customerId,))
            if not cur.fetchone():
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Customer {payload.customerId} does not exist.",
                )

            cur.execute(
                "SELECT id FROM recipients WHERE id = %s AND customer_id = %s;",
                (payload.recipientId, payload.customerId),
            )
            if not cur.fetchone():
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Recipient {payload.recipientId} does not belong to customer {payload.customerId}.",
                )

            fee, total = calculate_total(payload.amount)
            cur.execute(
                """
                INSERT INTO transfers (customer_id, recipient_id, amount, fee, total, status)
                VALUES (%s, %s, %s, %s, %s, 'PENDING')
                RETURNING id, customer_id, recipient_id, amount, fee, total, status, created_at;
                """,
                (payload.customerId, payload.recipientId, payload.amount, fee, total),
            )
            return cur.fetchone()


@app.get("/transfers/{transfer_id}")
def get_transfer(transfer_id: int):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, customer_id, recipient_id, amount, fee, total, status, created_at
                FROM transfers
                WHERE id = %s;
                """,
                (transfer_id,),
            )
            row = cur.fetchone()
            if not row:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Transfer not found.")
            return row


@app.patch("/transfers/{transfer_id}/cancel")
def cancel_transfer(transfer_id: int):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id, status FROM transfers WHERE id = %s FOR UPDATE;",
                (transfer_id,),
            )
            row = cur.fetchone()
            if not row:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Transfer not found.")
            if row["status"] != "PENDING":
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"Cannot cancel transfer with status '{row['status']}'; only PENDING transfers can be cancelled.",
                )

            cur.execute(
                """
                UPDATE transfers
                SET status = 'CANCELLED'
                WHERE id = %s
                RETURNING id, customer_id, recipient_id, amount, fee, total, status, created_at;
                """,
                (transfer_id,),
            )
            return cur.fetchone()


@app.get("/customers/{customer_id}/transfers")
def list_customer_transfers(
    customer_id: int,
    status_filter: Optional[str] = Query(default=None, alias="status"),
):
    if status_filter is not None and status_filter not in ALLOWED_STATUSES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid status filter '{status_filter}'. Allowed: {', '.join(sorted(ALLOWED_STATUSES))}.",
        )

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id FROM customers WHERE id = %s;", (customer_id,))
            if not cur.fetchone():
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customer not found.")

            if status_filter:
                cur.execute(
                    """
                    SELECT id, customer_id, recipient_id, amount, fee, total, status, created_at
                    FROM transfers
                    WHERE customer_id = %s AND status = %s
                    ORDER BY created_at DESC, id DESC;
                    """,
                    (customer_id, status_filter),
                )
            else:
                cur.execute(
                    """
                    SELECT id, customer_id, recipient_id, amount, fee, total, status, created_at
                    FROM transfers
                    WHERE customer_id = %s
                    ORDER BY created_at DESC, id DESC;
                    """,
                    (customer_id,),
                )
            return cur.fetchall()