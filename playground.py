"""
Python will interact with PostgreSQL directly without any FastAPI routes or endpoints
"""

import os
from dotenv import load_dotenv
load_dotenv()

#step - 1 database_url
 
DATABASE_URL = os.getenv("DATABASE_URL")
print(DATABASE_URL)


#step - 2 (engine)

from sqlalchemy import create_engine, text , Column, String, Integer

engine = create_engine(DATABASE_URL)
with engine.connect() as conn:
    version = conn.execute(text("SELECT version()")).scalar
    print(f"connected to {version}")


# table definition and tabe creation

from sqlalchemy.orm import DeclarativeBase, sessionmaker

class base(DeclarativeBase):
    pass

class student(base):
    __tablename__ = "students_record"
    id = Column(String, primary_key= True)
    name = Column(String(50), nullable=False)
    age = Column(Integer, nullable=False)
    course = Column(String, nullable=False)
    marks   = Column(Integer, nullable=False)
    email = Column(String, unique=True, nullable=False)


base.metadata.create_all(bind=engine)
print("table ready..")