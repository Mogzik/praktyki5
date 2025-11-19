from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, List
from fastapi.middleware.cors import CORSMiddleware


app = FastAPI(title="Simple FastAPI CRUD", description="API CRUD", version="1.0.0")


app.add_middleware(
CORSMiddleware,
allow_origins=["*"],
allow_credentials=True,
allow_methods=["*"],
allow_headers=["*"],
)


class ItemBase(BaseModel):
title: str
description: Optional[str] = None


class ItemCreate(ItemBase):
pass


class ItemUpdate(ItemBase):
pass


class Item(ItemBase):
id: int


_db: dict[int, Item] = {}
_next_id = 1


def _init_data():
global _next_id
items = [
{"title": "Pierwszy element", "description": "Opis 1"},
{"title": "Drugi element", "description": "Opis 2"},
]
for it in items:
item = Item(id=_next_id, **it)
_db[_next_id] = item
_next_id += 1


_init_data()


@app.get("/items", response_model=List[Item])
def list_items():
return list(_db.values())


@app.get("/items/{item_id}", response_model=Item)
def get_item(item_id: int):
item = _db.get(item_id)
if not item:
raise HTTPException(status_code=404, detail="Item not found")
return item


@app.post("/items", response_model=Item, status_code=201)
def create_item(payload: ItemCreate):
global _next_id
item = Item(id=_next_id, **payload.dict())
_db[_next_id] = item
_next_id += 1
return item


@app.put("/items/{item_id}", response_model=Item)
def update_item(item_id: int, payload: ItemUpdate):
existing = _db.get(item_id)
if not existing:
raise HTTPException(status_code=404, detail="Item not found")
updated = existing.copy(update=payload.dict())
_db[item_id] = updated
