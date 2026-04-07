from datetime import datetime
from enum import Enum

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    HttpUrl,
    computed_field,
    field_validator,
    model_validator,
)


class Role(str, Enum):
    admin = "admin"
    user = "user"
    guest = "guest"


class Address(BaseModel):
    city: str
    country: str = "RU"
    zip_code: str | None = None


class User(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    id: int
    name: str = Field(min_length=2, max_length=50)
    email: EmailStr
    age: int = Field(ge=0, le=150)
    role: Role = Role.user
    address: Address | None = None
    tags: list[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # --- field validator ---
    @field_validator("name")
    @classmethod
    def name_must_not_contain_numbers(cls, v: str) -> str:
        if any(c.isdigit() for c in v):
            raise ValueError("Name must not contain digits")
        return v.title()

    # --- cross-field validator ---
    @model_validator(mode="after")
    def admin_must_have_address(self) -> "User":
        if self.role == Role.admin and not self.address:
            raise ValueError("Admin must have an address")
        return self

    # --- computed field (не хранится во входных данных) ---
    @computed_field
    @property
    def display_name(self) -> str:
        return f"{self.name} <{self.email}>"


print("=== Create user ===")
u = User(
    id=1,
    name="  alice  ",
    email="alice@example.com",
    age=30,
    role="admin",
    address={"city": "Moscow"},
)
print(u)
print("display_name:", u.display_name)

print("\n=== Serialize ===")
d = u.model_dump()
print(d)

j = u.model_dump_json(indent=2)
print(j[:120], "...")

print("\n=== Parse ===")
data = {"id": 2, "name": "Bob", "email": "bob@test.com", "age": 25}
u2 = User.model_validate(data)
print(u2.model_dump(include={"id", "name", "email"}))

print("\n=== Exclude sensitive ===")
print(u.model_dump(exclude={"email", "created_at"}))

print("\n=== Update ===")
u3 = u.model_copy(update={"age": 31, "tags": ["vip"]})
print(u3.age, u3.tags)

print("\n=== Validation errors ===")
from pydantic import ValidationError

try:
    bad = User(id=3, name="Al1ce", email="not-email", age=-1)
except ValidationError as e:
    for err in e.errors():
        print(f"  [{err['loc']}] {err['msg']}")
