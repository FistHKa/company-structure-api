from fastapi import FastAPI

from app.api.routes.departments import router as departments_router

app = FastAPI(
    title="Company Structure API",
    description="API for managing departments and employees.",
    version="1.0.0",
)

app.include_router(departments_router)


@app.get("/health")
def health_check() -> dict[str, str]:
    """Check that API is running."""
    return {"status": "ok"}
