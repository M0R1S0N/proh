import httpx
from .config import (
    PW_USE_PROD, PW_DEV_URL, PW_DEV_TOKEN, PW_PROD_URL, PW_PROD_TOKEN, PW_FORCE_IPV4
)

BASE_URL = PW_PROD_URL if PW_USE_PROD else PW_DEV_URL
TOKEN = PW_PROD_TOKEN if PW_USE_PROD else PW_DEV_TOKEN

async def _post(endpoint: str, payload: dict):
    headers = {"Authorization": f"Bearer {TOKEN}"}
    timeout = httpx.Timeout(10.0, read=10.0)
    async with httpx.AsyncClient(timeout=timeout, follow_redirects=True) as client:
        if PW_FORCE_IPV4:
            client._transport._pool._network_family = 2
        r = await client.post(f"{BASE_URL}{endpoint}", json=payload, headers=headers)
        return r.json()

async def get_balance():
    return await _post("/balance", {})

async def create_order(**kwargs):
    return await _post("/create", kwargs)

async def pay_order(order_id, created_datetime):
    return await _post("/pay", {"orderId": order_id, "createdDatetime": created_datetime})

async def get_order(order_id):
    return await _post("/get", {"orderId": order_id})

async def get_order_list(offset: int, limit: int):
    return await _post("/list", {"offset": offset, "limit": limit})
