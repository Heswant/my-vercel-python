from fastapi import FastAPI
from fastapi.responses import JSONResponse
import os
from datetime import datetime, timezone

app = FastAPI()

@app.get("/api/hello")
def hello(name: str = "World"):
    return JSONResponse({
        "message": f"Hello, {name}!",
        "runtime": "Python (serverless)",
        "region": os.environ.get("VERCEL_REGION", "local"),
        "env": os.environ.get("VERCEL_ENV", "development"),
        "timestamp": datetime.now(timezone.utc).isoformat(),
    })
