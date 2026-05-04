from fastapi import FastAPI
from fastapi.responses import HTMLResponse

app = FastAPI()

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
      </ul>
    </body>
    </html>
    """
