from sqlalchemy import Boolean, Float, Integer, String, create_engine, func, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

DATABASE_URL = "sqlite:///./demo.db"

engine = create_engine(DATABASE_URL, echo=False)


class Base(DeclarativeBase):
    pass


class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    price: Mapped[float] = mapped_column(Float, default=0.0)
    in_stock: Mapped[bool] = mapped_column(Boolean, default=True)

    def __repr__(self):
        return f"Product(id={self.id}, name={self.name!r}, price={self.price})"


Base.metadata.create_all(engine)


def create_product(
    session: Session, name: str, price: float, in_stock: bool = True
) -> Product:
    p = Product(name=name, price=price, in_stock=in_stock)
    session.add(p)
    session.commit()
    session.refresh(p)
    return p


def get_product(session: Session, product_id: int) -> Product | None:
    return session.get(Product, product_id)


def list_products(session: Session, only_in_stock: bool = False) -> list[Product]:
    stmt = select(Product)
    if only_in_stock:
        stmt = stmt.where(Product.in_stock == True)
    return list(session.scalars(stmt))


def update_price(session: Session, product_id: int, new_price: float) -> Product | None:
    p = session.get(Product, product_id)
    if p:
        p.price = new_price
        session.commit()
    return p


def delete_product(session: Session, product_id: int) -> bool:
    p = session.get(Product, product_id)
    if p:
        session.delete(p)
        session.commit()
        return True
    return False


with Session(engine) as s:
    p1 = create_product(s, "Apple", 1.2)
    p2 = create_product(s, "Banana", 0.5, in_stock=False)
    p3 = create_product(s, "Cherry", 3.0)

    print("=== All products ===")
    for p in list_products(s):
        print(p)

    print("\n=== In stock only ===")
    for p in list_products(s, only_in_stock=True):
        print(p)

    update_price(s, p1.id, 1.5)
    print(f"\nUpdated: {get_product(s, p1.id)}")

    avg_price = s.scalar(select(func.avg(Product.price)))
    count = s.scalar(select(func.count(Product.id)))
    print(f"\nTotal: {count}, Avg price: {avg_price:.2f}")

    cheap = list(
        s.scalars(select(Product).where(Product.price < 2.0).order_by(Product.price))
    )
    print(f"\nCheap products: {cheap}")

    delete_product(s, p2.id)
    print(f"\nAfter delete: {len(list_products(s))} products")
