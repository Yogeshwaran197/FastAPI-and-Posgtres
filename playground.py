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

class StudentData(base):
    __tablename__ = "students_record"
    id = Column(String, primary_key= True)
    name = Column(String(50), nullable=False)
    age = Column(Integer, nullable=False)
    course = Column(String, nullable=False)
    marks   = Column(Integer, nullable=False)
    email = Column(String, unique=True, nullable=False)


base.metadata.create_all(bind=engine)
print("table ready..")


#Step 4: Session = One Visit, Open, do work, commit, close

SessionLocal = sessionmaker(bind=engine)
db = SessionLocal()

if db.get(StudentData, "S001") is None:
    db.add(
        StudentData(
            id = "S001",
            name ="Yogesh",
            age = 21,
            course ="Artificial Intelligence",
            marks = 99,
            email = "yogesh03@gmail.com"
        )
    )
    db.commit()


'''for i in db.query(StudentData).all():
    print(i.id)
    print(i.name)
    print(i.age)
    print(i.course)
    print(i.marks)
    print(i.email)
   '''


#update

yogesh = db.get(StudentData, "S001")
yogesh.marks = 50
db.commit() 