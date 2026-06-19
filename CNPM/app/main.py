from fastapi import FastAPI

# Khởi tạo ứng dụng FastAPI
app = FastAPI(
    title="Medisafe Clone API",
    description="API cho ứng dụng nhắc nhở uống thuốc"
)

# Tạo một route (đường dẫn) cơ bản để test server
@app.get("/")
def read_root():
    return {"message": "Server FastAPI đang chạy thành công!"}