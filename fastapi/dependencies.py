from typing import Annotated

from fastapi import Depends, FastAPI, Header, HTTPException, Query

app = FastAPI()


class Pagination:
    def __init__(
        self, skip: int = Query(0, ge=0), limit: int = Query(10, ge=1, le=100)
    ):
        self.skip = skip
        self.limit = limit


PaginationDep = Annotated[Pagination, Depends(Pagination)]

ITEMS = list(range(100))


@app.get("/items")
def list_items(pagination: PaginationDep):
    return ITEMS[pagination.skip : pagination.skip + pagination.limit]


API_KEY = "secret-key-123"


def verify_api_key(x_api_key: str = Header(...)):
    if x_api_key != API_KEY:
        raise HTTPException(status_code=403, detail="Invalid API key")
    return x_api_key


KeyDep = Annotated[str, Depends(verify_api_key)]


@app.get("/secure")
def secure_route(api_key: KeyDep):
    return {"message": "access granted", "key": api_key[:4] + "***"}


def get_db_connection():
    db = {"conn": "db-connection-object"}
    print("DB opened")
    try:
        yield db
    finally:
        print("DB closed")


DBDep = Annotated[dict, Depends(get_db_connection)]


def get_current_user(db: DBDep, x_user_id: int = Header(...)):
    users = {1: "alice", 2: "bob"}
    user = users.get(x_user_id)
    if not user:
        raise HTTPException(status_code=401, detail="Unknown user")
    return {"id": x_user_id, "name": user, "db": db}


UserDep = Annotated[dict, Depends(get_current_user)]


@app.get("/profile")
def profile(user: UserDep):
    return {"user": user["name"], "id": user["id"]}


from fastapi import APIRouter

admin_router = APIRouter(prefix="/admin", dependencies=[Depends(verify_api_key)])


@admin_router.get("/stats")
def admin_stats():
    return {"total_users": 42, "active": 10}


app.include_router(admin_router)
