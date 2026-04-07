from sqlalchemy import Column, ForeignKey, Integer, String, Table, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, relationship

engine = create_engine("sqlite:///./demo_rel.db", echo=False)


class Base(DeclarativeBase):
    pass


post_tag = Table(
    "post_tag",
    Base.metadata,
    Column("post_id", ForeignKey("posts.id"), primary_key=True),
    Column("tag_id", ForeignKey("tags.id"), primary_key=True),
)


class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50))
    posts: Mapped[list["Post"]] = relationship(
        back_populates="author", cascade="all, delete-orphan"
    )


class Tag(Base):
    __tablename__ = "tags"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(30), unique=True)
    posts: Mapped[list["Post"]] = relationship(
        secondary=post_tag, back_populates="tags"
    )


class Post(Base):
    __tablename__ = "posts"
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(200))
    author_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    author: Mapped["User"] = relationship(back_populates="posts")
    tags: Mapped[list[Tag]] = relationship(secondary=post_tag, back_populates="posts")


Base.metadata.create_all(engine)

with Session(engine) as s:
    alice = User(name="Alice")
    bob = User(name="Bob")

    t_python = Tag(name="python")
    t_web = Tag(name="web")
    t_async = Tag(name="async")

    p1 = Post(title="FastAPI intro", author=alice, tags=[t_python, t_web])
    p2 = Post(title="Async SQLAlchemy", author=alice, tags=[t_python, t_async])
    p3 = Post(title="Redis with Python", author=bob, tags=[t_python, t_web])

    s.add_all([alice, bob, t_python, t_web, t_async, p1, p2, p3])
    s.commit()

    print("=== Posts by Alice ===")
    alice_db = s.scalar(select(User).where(User.name == "Alice"))
    for post in alice_db.posts:
        print(f"  [{post.id}] {post.title}")

    print("\n=== Tags of each post ===")
    for post in s.scalars(select(Post)):
        tags_str = ", ".join(t.name for t in post.tags)
        print(f"  {post.title!r}: [{tags_str}]")

    print("\n=== Posts tagged 'web' ===")
    tag_web = s.scalar(select(Tag).where(Tag.name == "web"))
    for post in tag_web.posts:
        print(f"  {post.title} (by {post.author.name})")

    from sqlalchemy.orm import joinedload

    stmt = (
        select(Post)
        .options(joinedload(Post.author), joinedload(Post.tags))
        .order_by(Post.id)
    )
    print("\n=== All posts (eager loaded) ===")
    for post in s.scalars(stmt).unique():
        print(
            f"  {post.title} | author={post.author.name} | tags={[t.name for t in post.tags]}"
        )
