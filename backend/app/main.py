import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from app.database import init_db
from app.routers import boards, columns, tasks

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize SQLite database, schema, and sample data on startup
    init_db()
    yield

app = FastAPI(
    title="TaskFlow API",
    description="A lightweight Trello-style task board backend with SQLite",
    version="1.0.0",
    lifespan=lifespan,
)

# Configure CORS
allowed_origin_env = os.getenv("ALLOWED_ORIGIN")
origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "*"
]
if allowed_origin_env and allowed_origin_env not in origins:
    origins.insert(0, allowed_origin_env)

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Custom validation error handler to ensure clean detail message and JSON serializability
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    errors = exc.errors()
    first_error = errors[0] if errors else {}
    msg = first_error.get("msg", "Invalid request data")
    if isinstance(msg, Exception):
        msg = str(msg)
    loc = " -> ".join(str(l) for l in first_error.get("loc", []))
    detail = f"{msg} (at {loc})" if loc else str(msg)
    
    cleaned_errors = []
    for err in errors:
        cleaned_err = {
            "type": str(err.get("type", "")),
            "loc": list(err.get("loc", [])),
            "msg": str(err.get("msg", "")),
        }
        cleaned_errors.append(cleaned_err)

    return JSONResponse(
        status_code=422,
        content={"detail": detail, "errors": cleaned_errors},
    )

# Include routers
app.include_router(boards.router)
app.include_router(columns.router)
app.include_router(tasks.router)

@app.get("/health", tags=["health"])
def health_check():
    return {"status": "ok", "service": "TaskFlow API"}

@app.get("/", tags=["root"])
def root():
    return {"message": "Welcome to TaskFlow API. Visit /docs for OpenAPI documentation."}
