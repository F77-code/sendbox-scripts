import asyncio

from sqlalchemy import Float, Integer, String, func, select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

DATABASE_URL = "sqlite+aiosqlite:///./demo_async.db"

engine = create_async_engine(DATABASE_URL, echo=False)
AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


class Item(Base):
    __tablename__ = "items"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    price: Mapped[float] = mapped_column(Float, default=0.0)


async def get_db():
    async with AsyncSessionLocal() as session:
        yield session


async def create_item(session: AsyncSession, name: str, price: float) -> Item:
    item = Item(name=name, price=price)
    session.add(item)
    await session.commit()
    await session.refresh(item)
    return item


async def get_item(session: AsyncSession, item_id: int) -> Item | None:
    return await session.get(Item, item_id)


async def list_items(session: AsyncSession) -> list[Item]:
    result = await session.execute(select(Item).order_by(Item.price))
    return list(result.scalars())


async def get_avg_price(session: AsyncSession) -> float:
    return await session.scalar(select(func.avg(Item.price)))


async def delete_item(session: AsyncSession, item_id: int) -> bool:
    item = await session.get(Item, item_id)
    if item:
        await session.delete(item)
        await session.commit()
        return True
    return False


async def main():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with AsyncSessionLocal() as s:
        # создаём пачкой
        names = [("Apple", 1.2), ("Banana", 0.5), ("Cherry", 3.0), ("Date", 5.5)]
        items = [await create_item(s, n, p) for n, p in names]
        print("=== Created ===")
        for i in items:
            print(f"  {i.id}: {i.name} = ${i.price}")

        all_items = await list_items(s)
        print(f"\nTotal items: {len(all_items)}")

        avg = await get_avg_price(s)
        print(f"Avg price: ${avg:.2f}")

        # parallel tasks — читаем несколько записей одновременно
        ids = [i.id for i in items[:3]]
        fetched = await asyncio.gather(*[get_item(s, _id) for _id in ids])
        print("\n=== Fetched in parallel ===")
        for item in fetched:
            print(f"  {item.name}")

    await engine.dispose()


asyncio.run(main())
