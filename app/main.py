from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
import logging
import os
import sys
import asyncio
from contextlib import asynccontextmanager
from dotenv import load_dotenv

from app.database import engine, Base, init_db, SessionLocal
from app.routes import medication_router, schedule_router, log_router, stats_router, auth_router
from app.models import Medication
from app.services.missed_dose_service import evaluate_missed_doses

# Windows console encoding helper
if sys.platform.startswith('win'):
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except AttributeError:
        pass

# Load environment variables
load_dotenv()

# Global logger
logger = logging.getLogger("uvicorn.error")

# Khởi tạo tất cả các bảng trong database và chạy migration bổ sung nếu cần
try:
    init_db()
except Exception as exc:
    logger.critical("Could not initialize database tables: %s", exc)
    raise

async def periodic_missed_dose_evaluator(interval_seconds: int = 60):
    logger.info("Automatic missed dose background worker started.")
    while True:
        try:
            db = SessionLocal()
            try:
                missed_count = evaluate_missed_doses(db)
                if missed_count > 0:
                    logger.info("Automatic evaluator marked %d doses as MISSED.", missed_count)
            finally:
                db.close()
        except Exception as e:
            logger.error("Error in automatic missed dose background evaluation: %s", e)
        await asyncio.sleep(interval_seconds)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Only start background worker in production/development, not in test suites
    if os.getenv("TESTING") != "1":
        # Startup: Start background evaluator
        bg_task = asyncio.create_task(periodic_missed_dose_evaluator())
        yield
        # Shutdown: Cancel background evaluator
        bg_task.cancel()
        try:
            await bg_task
        except asyncio.CancelledError:
            pass
    else:
        yield

# Khởi tạo ứng dụng FastAPI
app = FastAPI(
    title="Medisafe Clone API",
    description="API cho ứng dụng nhắc nhở uống thuốc",
    lifespan=lifespan
)

# Configure CORS - allow origins come from environment variable `CORS_ORIGINS`
# Example: CORS_ORIGINS=http://localhost:3000,http://localhost:5173
cors_origins = [o.strip() for o in os.getenv("CORS_ORIGINS", "http://localhost:3000,http://localhost:5173,http://127.0.0.1:3000,http://127.0.0.1:5173").split(",") if o.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routes
app.include_router(medication_router, prefix="/api")
app.include_router(schedule_router, prefix="/api")
app.include_router(log_router, prefix="/api")
app.include_router(stats_router, prefix="/api")
app.include_router(auth_router, prefix="/api")


# Global exception handler to return friendly JSON responses while preserving Starlette HTTPExceptions
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    if isinstance(exc, StarletteHTTPException):
        return JSONResponse(
            status_code=exc.status_code,
            content={"detail": exc.detail},
            headers=getattr(exc, "headers", None)
        )
    logger.exception("Unhandled exception: %s", exc)
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})


# Tạo một route (đường dẫn) cơ bản để test server
@app.get("/")
def read_root():
    return {"message": "Server FastAPI đang chạy thành công!"}