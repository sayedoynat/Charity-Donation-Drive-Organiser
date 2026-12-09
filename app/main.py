from fastapi import FastAPI
from fastapi.responses import HTMLResponse

app = FastAPI(
    title="Charity Donation Drive Organizer",
    description="Manage donation drives, pledges, received items, and progress.",
    version="0.1.0",
)


@app.get("/health", tags=["health"])
def health_check() -> dict[str, str]:
    """Return the application health status."""
    return {"status": "ok"}


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def home() -> str:
    """Return a temporary landing page until the MVP screens are implemented."""
    return """
    <!doctype html>
    <html lang="en">
      <head><meta charset="utf-8"><title>Charity Donation Drive Organizer</title></head>
      <body>
        <main>
          <h1>Charity Donation Drive Organizer</h1>
          <p>The application foundation is ready.</p>
        </main>
      </body>
    </html>
    """
