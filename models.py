from sqlmodel import SQLModel , Field
from enum import Enum
from typing import Optional
from datetime import date
class Sex(Enum):
    Male = "Male"
    Female = "Female"

class CourseBase(SQLModel):
    course_name : Optional[str] = None
    credits : Optional[int] = None
    department : Optional[str] = None

class Course(CourseBase  , table = True):
    id : int = Field(primary_key=True , default=None)

class StudentBase(SQLModel):
    email: Optional[str] = None
    name : Optional[str] = None
    age : Optional[int] = None
    gender : Optional[Sex] = None
    department:Optional[str] = None
    admission_date:Optional[date] = None


class Student(StudentBase , table=True):
    id : int = Field(primary_key=True)


