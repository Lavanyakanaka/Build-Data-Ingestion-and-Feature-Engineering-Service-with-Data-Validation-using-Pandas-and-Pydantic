from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from src.api import router as data_router
from src.config import get_settings
from src.crud import create_tables

settings = get_settings()
app = FastAPI(title=settings.api_title, version="1.0.0")


@app.on_event("startup")
def on_startup() -> None:
    create_tables()


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(_: Request, exc: RequestValidationError) -> JSONResponse:
    return JSONResponse(
        status_code=400,
        content={
            "detail": "Request validation failed.",
            "errors": exc.errors(),
        },
    )


@app.exception_handler(Exception)
async def generic_exception_handler(_: Request, exc: Exception) -> JSONResponse:
    return JSONResponse(
        status_code=500,
        content={"detail": f"Internal server error: {exc}"},
    )


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


app.include_router(data_router)
