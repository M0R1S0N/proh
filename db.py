import asyncpg
from .config import DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD

pool = None

async def init_pool():
    global pool
    pool = await asyncpg.create_pool(
        host=DB_HOST, port=DB_PORT, database=DB_NAME, user=DB_USER, password=DB_PASSWORD
    )

async def close_pool():
    if pool:
        await pool.close()

async def get_conn():
    return await pool.acquire()

async def release_conn(conn):
    await pool.release(conn)

async def insert_order(conn, **kwargs):
    await conn.execute("""
        INSERT INTO orders (id, external_id, login, service_id, amount, status)
        VALUES ($1,$2,$3,$4,$5,$6)
        ON CONFLICT (id) DO NOTHING
    """, kwargs['id'], kwargs['external_id'], kwargs['login'],
         kwargs['service_id'], kwargs['amount'], kwargs['status'])

async def update_order_status(conn, id, status):
    await conn.execute("UPDATE orders SET status=$1 WHERE id=$2", status, id)

async def get_order_by_id(conn, id):
    return await conn.fetchrow("SELECT * FROM orders WHERE id=$1", id)
