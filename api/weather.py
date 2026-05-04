from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
import httpx

app = FastAPI()

CITIES = {
    "london":  (51.5074, -0.1278),
    "newyork": (40.7128, -74.0060),
    "tokyo":   (35.6762, 139.6503),
    "mumbai":  (19.0760,  72.8777),
    "sydney":  (-33.8688, 151.2093),
    "Bangalore": (12.9716, 77.5946),
    "Hyderabad": (17.3850, 78.4867)
}

@app.get("/api/weather")
def weather(city: str = "london"):
    coords = CITIES.get(city.lower().replace(" ", ""))
    if not coords:
        raise HTTPException(
            status_code=404,
            detail=f"City not found. Available: {list(CITIES.keys())}"
        )

    lat, lon = coords
    url = (
        f"https://api.open-meteo.com/v1/forecast"
        f"?latitude={lat}&longitude={lon}"
        f"&current=temperature_2m,wind_speed_10m,weathercode"
    )

    with httpx.Client() as client:
        resp = client.get(url, timeout=10)
        resp.raise_for_status()
        data = resp.json()

    current = data["current"]
    return JSONResponse({
        "city": city.title(),
        "temperature_celsius": current["temperature_2m"],
        "wind_speed_kmh": current["wind_speed_10m"],
        "weather_code": current["weathercode"],
        "source": "open-meteo.com (no API key required)",
    })
