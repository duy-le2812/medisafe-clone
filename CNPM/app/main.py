from fastapi import FastAPI
from app.database import engine, Base
from app.routes import medication_router, schedule_router, log_router, stats_router
from app.models import Medication

# Khởi tạo tất cả các bảng trong database
Base.metadata.create_all(bind=engine)

# Khởi tạo ứng dụng FastAPI
app = FastAPI(
    title="Medisafe Clone API",
    description="API cho ứng dụng nhắc nhở uống thuốc"
)

# Include routes
app.include_router(medication_router, prefix="/api")
app.include_router(schedule_router, prefix="/api")
app.include_router(log_router, prefix="/api")
app.include_router(stats_router, prefix="/api")

# Tạo một route (đường dẫn) cơ bản để test server
@app.get("/")
def read_root():
    return {"message": "Server FastAPI đang chạy thành công!"}