from playground import DATABASE_URL, SessionLocal
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, Text, String, Column , Integer
from sqlalchemy.orm import DeclarativeBase, sessionmaker


load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise ValueError("Invalid Database url")

print(DATABASE_URL)


engine =create_engine(DATABASE_URL)
with engine.connect() as conn:
    version = conn.execute(Text("SELECT version()")).scalar()
    print(f"Connected to version {version}")


SessionLocal = sessionmaker(bind=engine)
db = SessionLocal()

class base(DeclarativeBase):
    pass

class StudentData(base):
    __tablename__ = "students_record"
    id = Column(String, primary_key= True)
    name = Column(String(50), nullable=False)
    age = Column(Integer, nullable=False)
    course = Column(String, nullable=False)
    marks   = Column(Integer, nullable=False)
    email = Column(String, unique=True, nullable=False)