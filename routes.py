from fastapi import APIRouter, Request, Query
from .schemas import CreateOrderIn, GetOrderIn
from .services import get_balance, create_order, pay_order, get_order, get_order_list
from .db import get_conn, release_conn, insert_order, update_order_status, get_order_by_id
from .telegram import notify
from .config import DEFAULT_SERVICE_ID

router = APIRouter()

@router.get("/")
async def root():
    return {"ok": True}

@router.get("/balance")
async def balance():
    return await get_balance()

@router.post("/create_order")
async def create_order_ep(payload: CreateOrderIn):
    service_id = payload.service_id or DEFAULT_SERVICE_ID
    resp = await create_order(
        external_id=payload.external_id,
        service_id=service_id,
        amount=payload.amount,
        login=payload.login,
    )
    if resp.get("status") == "success" and (d := resp.get("data")):
        conn = await get_conn()
        try:
            await insert_order(conn, **{
                "id": d["id"], "external_id": d["externalId"], "login": payload.login,
                "service_id": d["serviceId"], "amount": float(d["amount"]), "status": d["status"]
            })
        finally:
            await release_conn(conn)
        await notify(f"🆕 Новый заказ\nID: {d['id']}\nExt: {d['externalId']}\nСумма: {d['amount']}")
    return resp

@router.post("/pay_order")
async def pay_order_ep(order_id: str = Query(...), created_datetime: str = Query(...)):
    resp = await pay_order(order_id, created_datetime)
    if resp.get("status") == "success" and (d := resp.get("data")):
        conn = await get_conn()
        try:
            await update_order_status(conn, id=d["id"], status=d["status"])
        finally:
            await release_conn(conn)
        await notify(f"💰 Оплата заказа {d['id']}: {d['status']}")
    return resp

@router.post("/get_order")
async def get_order_ep(payload: GetOrderIn):
    return await get_order(payload.order_id)

@router.get("/orders")
async def get_orders(offset: int = 0, limit: int = 10):
    return await get_order_list(offset, limit)

@router.post("/webhook")
async def webhook(request: Request):
    data = await request.json()
    order_id = data.get("id") or data.get("orderId")
    status   = data.get("status")
    if not order_id or not status:
        return {"ok": False, "reason": "bad payload"}

    conn = await get_conn()
    try:
        await update_order_status(conn, id=order_id, status=status)
        row = await get_order_by_id(conn, order_id)
    finally:
        await release_conn(conn)

    login = row["login"] if row else "—"
    await notify(f"📦 Webhook: {order_id} > {status}\nLogin: {login}")
    return {"ok": True}

@router.post("/plati/callback")
async def plati_callback(external_id: str, amount: float, login: str, service_id: str | None = None):
    sid = service_id or DEFAULT_SERVICE_ID
    return await create_order(external_id=external_id, service_id=sid, amount=amount, login=login)
