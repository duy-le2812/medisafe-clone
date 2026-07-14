# db connection setup using environment variables
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
import os
from dotenv import load_dotenv

# Load environment variables from .env (if present)
load_dotenv()

# Read the database URL from environment; fallback to a local SQLite file for
# development/testing to avoid hard-coded credentials in source code.
# Expected format for PostgreSQL: postgresql://<username>:<password>@<host>:<port>/<database>
SQLALCHEMY_DATABASE_URL = os.getenv("SQLALCHEMY_DATABASE_URL", "sqlite:///./test.db")

# For SQLite we need to set connect_args to allow multi-threaded access in tests
if SQLALCHEMY_DATABASE_URL.startswith("sqlite"):
    engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
else:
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