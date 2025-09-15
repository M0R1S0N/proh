from fastapi import FastAPI
from .db import init_pool, close_pool
from .routes import router

app = FastAPI(title="PlayWallet API")

@app.on_event("startup")
async def on_startup():
    print("Starting up...")
    await init_pool()

@app.on_event("shutdown")
async def on_shutdown():
    await close_pool()

app.include_router(router)
