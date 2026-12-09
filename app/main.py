from decimal import Decimal
from typing import Optional

import psycopg
from fastapi import Depends, FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from app.db import get_conn, get_db
from app.fees import calculate_fee

app = FastAPI(title="Wiremit Transfers Service")

VALID_STATUSES = {"PENDING", "PAID", "FAILED", "CANCELLED"}


class TransferIn(BaseModel):
    customerId: int
    recipientId: int
    amount: Decimal = Field(ge=10, le=1000, decimal_places=2)


# FastAPI returns 422 for bad input by default. The brief asks for 400.
@app.exception_handler(RequestValidationError)
async def bad_request_handler(request, exc):
    messages = []
    for err in exc.errors():
        field = ".".join(str(p) for p in err["loc"] if p != "body")
        messages.append(f"{field}: {err['msg']}")
    return JSONResponse(status_code=400, content={"detail": "; ".join(messages)})


@app.get("/health")
def health():
    try:
        with get_conn() as conn:
            conn.execute("SELECT 1")
        return {"status": "ok"}
    except psycopg.Error:
        raise HTTPException(status_code=503, detail="Database unreachable")


@app.post("/transfers", status_code=201)
def create_transfer(body: TransferIn, db=Depends(get_db)):
    customer = db.execute(
        "SELECT id FROM customers WHERE id = %s", (body.customerId,)
    ).fetchone()
    if not customer:
        raise HTTPException(400, "Customer does not exist")

    recipient = db.execute(
        "SELECT id FROM recipients WHERE id = %s AND customer_id = %s",
        (body.recipientId, body.customerId),
    ).fetchone()
    if not recipient:
        raise HTTPException(400, "Recipient does not exist for this customer")

    fee = calculate_fee(body.amount)
    total = body.amount + fee

    return db.execute(
        """INSERT INTO transfers (customer_id, recipient_id, amount, fee, total, status)
           VALUES (%s, %s, %s, %s, %s, 'PENDING')
           RETURNING *""",
        (body.customerId, body.recipientId, body.amount, fee, total),
    ).fetchone()


@app.get("/transfers/{transfer_id}")
def get_transfer(transfer_id: int, db=Depends(get_db)):
    row = db.execute("SELECT * FROM transfers WHERE id = %s", (transfer_id,)).fetchone()
    if not row:
        raise HTTPException(404, "Transfer not found")
    return row


@app.patch("/transfers/{transfer_id}/cancel")
def cancel_transfer(transfer_id: int, db=Depends(get_db)):
    # One atomic UPDATE: only changes the row if it is still PENDING,
    # so two simultaneous requests can't both succeed.
    row = db.execute(
        """UPDATE transfers SET status = 'CANCELLED'
           WHERE id = %s AND status = 'PENDING'
           RETURNING *""",
        (transfer_id,),
    ).fetchone()
    if row:
        return row

    exists = db.execute("SELECT status FROM transfers WHERE id = %s", (transfer_id,)).fetchone()
    if not exists:
        raise HTTPException(404, "Transfer not found")
    raise HTTPException(409, f"Only PENDING transfers can be cancelled (this one is {exists['status']})")


@app.get("/customers/{customer_id}/transfers")
def list_customer_transfers(customer_id: int, status: Optional[str] = None, db=Depends(get_db)):
    if status is not None and status.upper() not in VALID_STATUSES:
        raise HTTPException(400, f"status must be one of {sorted(VALID_STATUSES)}")

    if not db.execute("SELECT 1 FROM customers WHERE id = %s", (customer_id,)).fetchone():
        raise HTTPException(404, "Customer not found")

    sql = "SELECT * FROM transfers WHERE customer_id = %s"
    params = [customer_id]
    if status:
        sql += " AND status = %s"
        params.append(status.upper())
    sql += " ORDER BY created_at DESC, id DESC"
    return db.execute(sql, params).fetchall()
