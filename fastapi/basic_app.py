from fastapi import FastAPI, HTTPException, Path, Query
from pydantic import BaseModel

app = FastAPI(title="Demo API", version="1.0.0")


class Item(BaseModel):
    name: str
    price: float
    in_stock: bool = True


class ItemResponse(Item):
    id: int


ITEMS: dict[int, Item] = {
    1: Item(name="Apple", price=1.2),
    2: Item(name="Banana", price=0.5, in_stock=False),
}


@app.get("/")
def root():
    return {"status": "ok"}


@app.get("/items", response_model=list[ItemResponse])
def list_items(
    in_stock: bool | None = Query(None, description="фильтр по наличию"),
    limit: int = Query(10, ge=1, le=100),
):
    items = [ItemResponse(id=k, **v.model_dump()) for k, v in ITEMS.items()]
    if in_stock is not None:
        items = [i for i in items if i.in_stock == in_stock]
    return items[:limit]


@app.get("/items/{item_id}", response_model=ItemResponse)
def get_item(item_id: int = Path(..., ge=1)):
    if item_id not in ITEMS:
        raise HTTPException(status_code=404, detail="Item not found")
    return ItemResponse(id=item_id, **ITEMS[item_id].model_dump())


@app.post("/items", response_model=ItemResponse, status_code=201)
def create_item(item: Item):
    new_id = max(ITEMS) + 1
    ITEMS[new_id] = item
    return ItemResponse(id=new_id, **item.model_dump())


@app.put("/items/{item_id}", response_model=ItemResponse)
def update_item(item_id: int, item: Item):
    if item_id not in ITEMS:
        raise HTTPException(status_code=404, detail="Item not found")
    ITEMS[item_id] = item
    return ItemResponse(id=item_id, **item.model_dump())


@app.delete("/items/{item_id}", status_code=204)
def delete_item(item_id: int):
    if item_id not in ITEMS:
        raise HTTPException(status_code=404, detail="Item not found")
    del ITEMS[item_id]
