from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from db import get_db, engine, Base
from schemas import ItemCreate, ItemUpdate, ItemOut
import crud
import time

app = FastAPI(title="LoadTest IS", version="1.0.0")


@app.on_event("startup")
async def startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


# ── health ────────────────────────────────────────────────────────────────────
@app.get("/health", tags=["meta"])
async def health():
    return {"status": "ok", "ts": time.time()}


# ── items ─────────────────────────────────────────────────────────────────────
@app.post("/items", response_model=ItemOut, status_code=201, tags=["items"])
async def create_item(payload: ItemCreate, db: AsyncSession = Depends(get_db)):
    return await crud.create_item(db, payload)


@app.get("/items", response_model=list[ItemOut], tags=["items"])
async def list_items(
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
):
    return await crud.list_items(db, limit, offset)


@app.get("/items/{item_id}", response_model=ItemOut, tags=["items"])
async def get_item(item_id: int, db: AsyncSession = Depends(get_db)):
    item = await crud.get_item(db, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Not found")
    return item


@app.put("/items/{item_id}", response_model=ItemOut, tags=["items"])
async def update_item(
    item_id: int, payload: ItemUpdate, db: AsyncSession = Depends(get_db)
):
    item = await crud.update_item(db, item_id, payload)
    if not item:
        raise HTTPException(status_code=404, detail="Not found")
    return item


@app.delete("/items/{item_id}", status_code=204, tags=["items"])
async def delete_item(item_id: int, db: AsyncSession = Depends(get_db)):
    item = await crud.delete_item(db, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Not found")


# ── stats (для мониторинга во время теста) ────────────────────────────────────
@app.get("/stats", tags=["meta"])
async def stats(db: AsyncSession = Depends(get_db)):
    total = await crud.count_items(db)
    return {"total_items": total}
