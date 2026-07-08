from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# Cấu hình chuỗi kết nối PostgreSQL
# Cú pháp: postgresql://<username>:<password>@<host>:<port>/<database_name>
# BẠN HÃY ĐỔI '123456' THÀNH MẬT KHẨU POSTGRESQL CỦA BẠN NHÉ
SQLALCHEMY_DATABASE_URL = "postgresql://postgres:Aa12345678910@localhost:5432/medisafe_db"

# Khởi tạo engine kết nối (Với PostgreSQL, không cần tham số check_same_thread như SQLite)
engine = create_engine(SQLALCHEMY_DATABASE_URL)

# Khởi tạo phiên làm việc (Session)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class để các Models khác kế thừa
Base = declarative_base()

# Hàm lấy session database (Dùng cho các API sau này)
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()