
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text, String, Column , Integer
from sqlalchemy.orm import DeclarativeBase, sessionmaker


# Part 1: Load DATABASE_URL from the .env file
load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise ValueError("Invalid Database url")

print(DATABASE_URL)

# Part 2: Create the engine (connection to PostgreSQL)
engine =create_engine(DATABASE_URL)
with engine.connect() as conn:
    version = conn.execute(text("SELECT version()")).scalar()
    print(f"Connected to version {version}")

# Part 3: Create SessionLocal and Base
SessionLocal = sessionmaker(bind=engine)
db = SessionLocal()

class base(DeclarativeBase):
    pass

# Part 4: Create the StudentDB table
class StudentDB(base):
    __tablename__ = "student_records"
    id = Column(String, primary_key= True)
    name = Column(String(50), nullable=False)
    age = Column(Integer, nullable=False)
    course = Column(String, nullable=False)
    marks   = Column(Integer, nullable=False)
    email = Column(String, unique=True, nullable=False)


base.metadata.create_all(bind=engine)
print("table is ready")


# Part 5: Pydantic schemas for input (StudentCreate, StudentUpdate)

from pydantic import BaseModel, Field, EmailStr, field_validator

class StudentCreate(BaseModel):
    id : str = Field(..., examples=["S001"])
    name : str = Field(..., min_length=2, max_length=50)
    age : int = Field(..., ge=0, le=100)
    course : str = Field(..., max_length=50)
    marks : int = Field(..., ge=0,  le=100)
    email : EmailStr

    @field_validator("name")
    @classmethod
    def check_name(cls, value):
        if not value.replace(" ", "").isalpha():
            raise ValueError("Name must contain only letters and spaces")
        
        return value.title()

class StudentUpdate(BaseModel):
    id : str | None = Field(None, examples=["S001"])
    name : str | None = Field(None, min_length=2, max_length=50)
    age : int | None = Field(None, ge=0, le=100)
    course : str | None = Field(None, max_length=50)
    marks : int | None = Field(None, ge=0,  le=100)
    email : EmailStr | None = None

    @field_validator("name")
    @classmethod
    def check_name(cls, value):
        if not value.replace(" ", "").isalpha():
            raise ValueError("Name must contain only letters and spaces")
        
        return value.title()


# Part 6: Pydantic schemas for output (StudentResponse, StudentPage, Message)
#from_attributes=True lets Pydantic read student.marks (an object), not only student["marks"]

from pydantic import BaseModel, computed_field, ConfigDict

class StudentResponse(StudentCreate):
    model_config = ConfigDict(from_attributes=True)

    @computed_field
    @property
    def grade(self) -> str:
        if self.marks >= 90:
            return "A+"
        elif self.marks >= 80:
            return "A"
        elif self.marks >= 70:
            return "B"
        elif self.marks >= 60:
            return "C"
        else:
            return "F"


# Part 7: get_db() - one session per request
#Opens a session, gives it to the endpoint, always closes it, replaces load_data/save_data

# Opens a session, pauses at yield while the endpoint doest its work and once the endpoint completed it's work the session will be closed.
def get_db():
    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()

# Part 8: Create the FastAPI app

from fastapi import FastAPI, Query, Path, Depends 
from sqlalchemy.orm import Session

app = FastAPI()


# Part 9: GET one student
#Depends(get_db) means: "Before running this endpoint, run the get_db() function and give me what it returns."

from fastapi import HTTPException

@app.get("/students/{student_id}" , response_model=StudentResponse)
def get_student(
    student_id : str = Path(
        ...,
       description = "The Id of the student"
    ),
    db : Session = Depends(get_db)
):

    student = db.get(StudentDB, student_id)#SELECT....WHERE id="S001"
    if student is None:
        raise HTTPException(
            status_code=404,
            detail = f"student id with '{student_id}' is not exist"
        )
    
    return student

# Part 10: POST - create a student

from sqlalchemy.exc import IntegrityError

@app.post("/create_students", response_model=StudentResponse)
def create_students(
    student : StudentCreate,
    db :  Session = Depends(get_db)
):

    if db.get(StudentDB, student.id):
        raise HTTPException(
            status_code = 400,
            detail = f"The student id that you entered '{student.id} already exist'"
        )
    
    new_student = StudentDB(**student.model_dump())
    db.add(new_student)

    try:
        db.commit()
    except  IntegrityError:
        db.rollback() #Cancels everything the session did since the last commit()
        raise HTTPException(status_code=400, detail=f"Email '{student.email}' is already used by another student")

    db.refresh(new_student)
    return new_student

# Part 10: POST - create a student

@app.put("/update/{student_id}")
def update_student(
    student_update : StudentUpdate,
    student_id : str = Path(
        description="Id of the student  to update the details",
        examples = ["S001"]
    ),
    db : Session = Depends(get_db)
):

    student = db.get(StudentDB, student_id)
    if student is None:
        raise HTTPException(
            status_code = 404,
            detail = f"The student id with {student_id} does found on database"  
        )
    
    changes = student_update.model_dump(exclude_unset=True)

    for key, value in changes.items():
        setattr(student, key, value)
    
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code = 400,
            detail = f"Email '{student.email}' is already used by another student"
        )
    
    db.refresh(student)
    return student

# Part 10: DELETE - Delete a student

@app.delete("/delete_student/{student_id}")
def delete_student(
    student_id : str = Path(
        description= "Id of the student  to update the details",
        examples=["S101"]
    ),
    db : Session = Depends(get_db)
):
 
    
    student = db.get(StudentDB, student_id)
    if student is None:
        raise HTTPException(
            status_code = 404,
            detail = f"The student id with {student_id} does found on database"  
        )

    students = db.query(StudentDB).all()
    
    db.delete(student)
    db.commit()

    return {
        "messages" : "Deteled the student record of '{student_id}'",
        "students" : students
    }


# Part 13: GET all students (filter + sort + paginate)
from sqlalchemy import func

SORT_FIELDS = ["marks", "age", "name"]
SORT_ORDER = ["asc", "desc"]

@app.get("/students")
def get_all(
    course: str | None = Query(None,  description = "Course of the student", examples=["Python"]),
    sort_by : str |None = Query(None, description="Sort by marks, age or name"),
    order : str = Query("asc", description="asc or desc", examples=['desc']),
    page : int = Query(1, ge=1, description="which page you want to start from"),
    limit : int = Query(2, ge=2, description="how many student details per page you wanted to see"),
    db : Session = Depends(get_db)
):

    if sort_by is not None and sort_by not in SORT_FIELDS:
        raise HTTPException(
            status_code = 400,
            detail = f"{sort_by} not available, choose one from {SORT_FIELDS}"
        )

    if order not in SORT_ORDER:
        raise HTTPException(
            status_code = 400,
            detail = f"{order} not available, choose one from {SORT_ORDER}"
        )

    
    query = db.query(StudentDB)

    if course:
         query = query.filter(func.lower(StudentDB.course) == course.lower())
    
    total_students = query.count()

    if sort_by:
        column = getattr(StudentDB, sort_by)

        if order == "desc":
            query = query.order_by(column.desc())
        else:
            query = query.order_by(column.asc())

    else:
        query = query.order_by(StudentDB.id)  


    start = (page-1) * limit #page=2,limit=2 -> start = 2
    students = query.offset(start).limit(limit).all()

    return {
        "page" : page,
        "limit" : limit,
        "total_students": total_students,
        "students" : students
    }