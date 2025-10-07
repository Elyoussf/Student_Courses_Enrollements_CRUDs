from fastapi import FastAPI , Depends ,HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
import pandas as pd
from sqlalchemy import func
import datetime
import csv
from db import init_models , get_session
from sqlmodel import select
from models import Student , StudentBase , Course , CourseBase
app = FastAPI()

@app.on_event("startup")
async def startup():
    await init_models()

@app.post("/loadcsv")
async def loadcsv(session :AsyncSession = Depends(get_session)):
    with open ("data/students.csv" , "r" , newline="") as csvfile:
        csvreader = csv.DictReader(csvfile)
        # id,name,email,age,gender,department,admission_date
        for row in csvreader:
            id= int (row["id"])
            name = row["name"]
            email = row["email"]
            age = int(row["age"])
            gender = row["gender"]
            department = row["department"]
            admission_date = row["admission_date"]

            result = await session.get(Student , id)

            if result:
                result.name = name
                result.email = email
                result.age = age
                result.gender = gender
                result.department = department
                result.admission_date = datetime.datetime(int(admission_date.split("-")[0])
                                                        ,int(admission_date.split("-")[1])
                                                        ,int(admission_date.split("-")[2])).date()
            else:
                session.add(Student(
                    id = id,
                    name=name,
                    email=email,
                    age=age,
                    gender=gender,
                    department=department,
                    admission_date=datetime.datetime(int(admission_date.split("-")[0])
                                                        ,int(admission_date.split("-")[1])
                                                        ,int(admission_date.split("-")[2])).date()
                ))
            await session.commit()
            


    
    return {"success" : True}

@app.get("/students")
async def getAllStudents(offset : int = 0 , limit : int = 100 ,session : AsyncSession = Depends(get_session)):
    statement = select(Student).limit(limit).offset(offset)

    res = await session.execute(statement)

    return res.scalars().all()

@app.get("/students/{id}")
async def getbyid(id : int , session : AsyncSession = Depends(get_session)):
    statement = select(Student).where (Student.id == id)

    res =await session.execute(statement)

    return res.scalars().all()

@app.post("/students")
async def addstudent(newsstd : StudentBase , session : AsyncSession = Depends(get_session)):
    
    student = Student(**newsstd.model_dump())
    session.add(student)
    await session.commit()
    await session.refresh(student)
    return student



@app.patch("/students/{id}")
async def updatestudent(id : int , data : StudentBase , session : AsyncSession = Depends(get_session)):
    
    # id,name,email,age,gender,department,admission_date
    potStd = await session.get(Student , id)
    #Modify only if it exist already
    if (potStd):
        if data.name:
            potStd.name = data.name
        if data.email:
            potStd.email = data.email
        if data.age:
            potStd.age = data.age
        if data.gender:
            potStd.gender = data.gender
        if data.department:
            potStd.department = data.department
        if data.admission_date:
            admission_date = data.admission_date
            potStd.admission_date = datetime.datetime(int(admission_date.split("-")[0])
                                                        ,int(admission_date.split("-")[1])
                                                        ,int(admission_date.split("-")[2])).date()

        await session.commit()
        await session.refresh(potStd)

    return potStd

@app.delete("/students/{id}")
async def deletebyid(id : int ,session : AsyncSession = Depends(get_session)):
    user = await session.get(Student , id)

    if user:
        await session.delete(user)
        await session.commit()
        return user


@app.post("/load_excel")
async def load_excel(session : AsyncSession = Depends(get_session)):
    df = pd.read_excel("data/courses.xlsx")

    for _ , row in df.iterrows():
        course_id=row["course_id"]
        course_name=row["course_name"]
        credits=row["credits"]
        department=row["department"]

        #Save if

        if course_id:
            course = await session.get(Course , course_id)
            if  course:

                course.course_name = course_name
                course.credits = credits
                course.department = department
            else:
                course = Course(
                    course_id = course_id,
                    course_name=course_name,
                    credits = credits,
                    department=department
                )
                session.add(course)
                await session.commit()
                await session.refresh(course)
    # except:
    #     return HTTPException(detail="Error Occured while reading and saving Excel")
    return {"status":"ok"}


@app.get("/courses")
async def getallcourses(session : AsyncSession = Depends(get_session)):
    stmnt = select(Course)

    courses = await session.execute(stmnt)

    return courses.scalars().all()

    


