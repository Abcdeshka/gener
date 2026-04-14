from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from models import Item
from schemas import ItemCreate, ItemUpdate


async def create_item(db: AsyncSession, payload: ItemCreate) -> Item:
    item = Item(**payload.model_dump())
    db.add(item)
    await db.commit()
    await db.refresh(item)
    return item


async def list_items(db: AsyncSession, limit: int = 50, offset: int = 0):
    result = await db.execute(select(Item).offset(offset).limit(limit))
    return result.scalars().all()


async def get_item(db: AsyncSession, item_id: int):
    result = await db.execute(select(Item).where(Item.id == item_id))
    return result.scalar_one_or_none()


async def update_item(db: AsyncSession, item_id: int, payload: ItemUpdate):
    item = await get_item(db, item_id)
    if not item:
        return None
    data = payload.model_dump(exclude_none=True)
    for key, value in data.items():
        setattr(item, key, value)
    await db.commit()
    await db.refresh(item)
    return item


async def delete_item(db: AsyncSession, item_id: int):
    item = await get_item(db, item_id)
    if not item:
        return None
    await db.delete(item)
    await db.commit()
    return item


async def count_items(db: AsyncSession) -> int:
    result = await db.execute(select(func.count()).select_from(Item))
    return result.scalar_one()
