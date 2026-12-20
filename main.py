from fastapi.middleware.cors import CORSMiddleware

import os
import sqlite3
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

DB_PATH = os.getenv("DB_PATH", "./menu.db")
os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

app = FastAPI(title="Menu API", version="1.1.0")


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "https://menu-api-1-836c.onrender.com",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class Dish(BaseModel):
    id: int
    name: str
    price: float
    available: bool = True

def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

@app.on_event("startup")
def init_db():
    with get_conn() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS dishes (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                price REAL NOT NULL,
                available INTEGER NOT NULL
            )
        """)
        count = conn.execute("SELECT COUNT(*) AS c FROM dishes").fetchone()["c"]
        if count == 0:
            conn.executemany(
                "INSERT INTO dishes (id, name, price, available) VALUES (?, ?, ?, ?)",
                [
                    (1, "Couscous", 14.5, 1),
                    (2, "Brik", 3.5, 1),
                    (3, "Salade Mechouia", 6.0, 1),
                ],
            )

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/menu", response_model=list[Dish])
def get_menu():
    with get_conn() as conn:
        rows = conn.execute("SELECT id, name, price, available FROM dishes ORDER BY id").fetchall()
        return [
            Dish(id=r["id"], name=r["name"], price=r["price"], available=bool(r["available"]))
            for r in rows
        ]

@app.post("/menu", response_model=Dish, status_code=201)
def add_dish(dish: Dish):
    with get_conn() as conn:
        exists = conn.execute("SELECT 1 FROM dishes WHERE id = ?", (dish.id,)).fetchone()
        if exists:
            raise HTTPException(status_code=400, detail="ID déjà utilisé")
        conn.execute(
            "INSERT INTO dishes (id, name, price, available) VALUES (?, ?, ?, ?)",
            (dish.id, dish.name, dish.price, int(dish.available)),
        )
    return dish

@app.delete("/menu/{dish_id}", status_code=204)
def delete_dish(dish_id: int):
    with get_conn() as conn:
        cur = conn.execute("DELETE FROM dishes WHERE id = ?", (dish_id,))
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="Plat introuvable")

class DishUpdate(BaseModel):
    name: str | None = None
    price: float | None = None
    available: bool | None = None

@app.put("/menu/{dish_id}", response_model=Dish)
def update_dish(dish_id: int, payload: DishUpdate):
    with get_conn() as conn:
        row = conn.execute(
            "SELECT id, name, price, available FROM dishes WHERE id = ?",
            (dish_id,),
        ).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Plat introuvable")
        new_name = payload.name if payload.name is not None else row["name"]
        new_price = payload.price if payload.price is not None else row["price"]
        new_avail = int(payload.available) if payload.available is not None else row["available"]
        conn.execute(
            "UPDATE dishes SET name = ?, price = ?, available = ? WHERE id = ?",
            (new_name, new_price, new_avail, dish_id),
        )
        return Dish(id=dish_id, name=new_name, price=new_price, available=bool(new_avail))
