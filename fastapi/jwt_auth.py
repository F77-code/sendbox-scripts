from datetime import datetime, timedelta, timezone
from typing import Annotated

from jose import JWTError, jwt
from passlib.context import CryptContext

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel

SECRET_KEY = "change-me-in-production-use-secrets-module"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

pwd_ctx = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2 = OAuth2PasswordBearer(tokenUrl="/token")

FAKE_USERS = {
    "alice": {
        "username": "alice",
        "hashed_password": pwd_ctx.hash("secret"),
        "role": "admin",
    },
    "bob": {
        "username": "bob",
        "hashed_password": pwd_ctx.hash("qwerty"),
        "role": "user",
    },
}


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserOut(BaseModel):
    username: str
    role: str


def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    payload = data.copy()
    expire = datetime.now(timezone.utc) + (expires_delta or timedelta(minutes=15))
    payload["exp"] = expire
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def authenticate_user(username: str, password: str) -> dict | None:
    user = FAKE_USERS.get(username)
    if user and pwd_ctx.verify(password, user["hashed_password"]):
        return user
    return None


async def get_current_user(token: Annotated[str, Depends(oauth2)]) -> dict:
    cred_exc = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if not username:
            raise cred_exc
    except JWTError:
        raise cred_exc
    user = FAKE_USERS.get(username)
    if not user:
        raise cred_exc
    return user


def require_role(role: str):
    def checker(user: Annotated[dict, Depends(get_current_user)]):
        if user["role"] != role:
            raise HTTPException(403, "Insufficient permissions")
        return user

    return checker


app = FastAPI()


@app.post("/token", response_model=Token)
async def login(form: Annotated[OAuth2PasswordRequestForm, Depends()]):
    user = authenticate_user(form.username, form.password)
    if not user:
        raise HTTPException(status_code=400, detail="Incorrect username or password")
    token = create_access_token(
        {"sub": user["username"]},
        timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
    )
    return Token(access_token=token)


@app.get("/me", response_model=UserOut)
async def me(user: Annotated[dict, Depends(get_current_user)]):
    return UserOut(**user)


@app.get("/admin", response_model=UserOut)
async def admin_only(user: Annotated[dict, Depends(require_role("admin"))]):
    return UserOut(**user)
