from fastapi import FastAPI
from fastapi.responses import HTMLResponse, JSONResponse
import urllib.request
import json as _json
import ssl
import os
from pathlib import Path

# Use combined CA bundle (certifi + Zscaler) for local dev; on Vercel, system certs work fine
_CA_BUNDLE = Path(__file__).parent / "ca-bundle.pem"
_SSL_CTX = ssl.create_default_context(cafile=str(_CA_BUNDLE) if _CA_BUNDLE.exists() else None)
from datetime import datetime, timezone
from pydantic import BaseModel

app = FastAPI(title="Vercel Python App - Local Dev")

# --- Home ---
@app.get("/", response_class=HTMLResponse)
def home():
    return """
    <html>
    <body style="font-family:sans-serif; padding:2rem">
      <h1>Vercel Python App</h1>
      <ul>
        <li><a href="/api/hello?name=Alice">/api/hello?name=Alice</a> — Serverless greeting</li>
        <li><a href="/api/weather?city=London">/api/weather?city=London</a> — External API call</li>
        <li><a href="/api/items">/api/items</a> — In-memory CRUD demo</li>
        <li><a href="/docs">/docs</a> — Interactive API docs (Swagger UI)</li>
      </ul>
    </body>
    </html>
    """

# --- Hello ---
@app.get("/api/hello")
def hello(name: str = "World"):
    return JSONResponse({
        "message": f"Hello, {name}!",
        "runtime": "Python (serverless on Vercel)",
        "region": os.environ.get("VERCEL_REGION", "local"),
        "env": os.environ.get("VERCEL_ENV", "development"),
        "timestamp": datetime.now(timezone.utc).isoformat(),
    })

# --- Weather ---
CITIES = {
    "london":  (51.5074, -0.1278),
    "newyork": (40.7128, -74.0060),
    "tokyo":   (35.6762, 139.6503),
    "mumbai":  (19.0760,  72.8777),
}

@app.get("/api/weather")
def weather(city: str = "london"):
    from fastapi import HTTPException
    coords = CITIES.get(city.lower().replace(" ", ""))
    if not coords:
        raise HTTPException(404, detail=f"City not found. Available: {list(CITIES.keys())}")
    lat, lon = coords
    url = (
        f"https://api.open-meteo.com/v1/forecast"
        f"?latitude={lat}&longitude={lon}"
        f"&current=temperature_2m,wind_speed_10m,weathercode"
    )
    with urllib.request.urlopen(url, context=_SSL_CTX, timeout=10) as resp:
        data = _json.loads(resp.read())
    current = data["current"]
    return JSONResponse({
        "city": city.title(),
        "temperature_celsius": current["temperature_2m"],
        "wind_speed_kmh": current["wind_speed_10m"],
        "weather_code": current["weathercode"],
        "source": "open-meteo.com (no API key required)",
    })

# --- Items CRUD ---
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
    from fastapi import HTTPException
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
    from fastapi import HTTPException
    if item_id not in _store:
        raise HTTPException(status_code=404, detail="Item not found")
    deleted = _store.pop(item_id)
    return JSONResponse({"deleted": deleted})
