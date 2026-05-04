from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel

app = FastAPI()

_store: dict[int, dict] = {
    1: {"name": "Apple",  "price": 0.5},
    2: {"name": "Banana", "price": 0.3},
}
_next_id = 3

class Item(BaseModel):
    name: str
    price: float

@app.get("/api/items")
def list_items():
    return JSONResponse({"items": _store, "note": "Resets on cold start (stateless serverless)"})

@app.get("/api/items/{item_id}")
def get_item(item_id: int):
    if item_id not in _store:
        raise HTTPException(status_code=404, detail="Item not found")
    return JSONResponse(_store[item_id])

@app.post("/api/items")
def create_item(item: Item):
    global _next_id
    _store[_next_id] = item.model_dump()
    _next_id += 1
    return JSONResponse({"id": _next_id - 1, **_store[_next_id - 1]}, status_code=201)

@app.delete("/api/items/{item_id}")
def delete_item(item_id: int):
    if item_id not in _store:
        raise HTTPException(status_code=404, detail="Item not found")
    deleted = _store.pop(item_id)
    return JSONResponse({"deleted": deleted})
