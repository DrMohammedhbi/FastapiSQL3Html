from fastapi import FastAPI
from pydantic import BaseModel
from typing import Optional
import sqlite3
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# Add CORS middleware to allow requests from any origin
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)

# Serve the HTML at the root path
@app.get("/")
async def read_index():
    return FileResponse("static/index.html")

# Mount the static directory
app.mount("/static", StaticFiles(directory="static"), name="static")

# Model for creating/updating students (no id required for creation)
class StudentCreate(BaseModel):
    name: str
    grade: int

# Model for returning student data (includes id)
class Student(BaseModel):
    id: int
    name: str
    grade: int

def setup_database():
    try:
        conn = sqlite3.connect('students.db')
        cursor = conn.cursor()
        cursor.execute(''' 
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                grade INTEGER
            )
        ''')
        conn.commit()
        conn.close()
    except sqlite3.Error as e:
        print(e)
        return {"error": "Failed to setup database"}

setup_database()

@app.get("/students/")
async def read_students():
    try:
        conn = sqlite3.connect('students.db')
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM students")
        rows = cursor.fetchall()
        conn.close()
        return rows
    except sqlite3.Error as e:
        print(e)
        return {"error": "Failed to fetch students"}

@app.post("/students/")
async def create_student(student: StudentCreate):
    try:
        conn = sqlite3.connect('students.db')
        cursor = conn.cursor()
        cursor.execute("INSERT INTO students (name, grade) VALUES (?, ?)", (student.name, student.grade))
        conn.commit()
        student_id = cursor.lastrowid
        conn.close()
        return {"message": "Student added successfully", "id": student_id}
    except sqlite3.Error as e:
        print(e)
        return {"error": "Failed to create student"}

@app.put("/students/{student_id}")
async def update_student(student_id: int, student: StudentCreate):
    try:
        conn = sqlite3.connect('students.db')
        cursor = conn.cursor()
        cursor.execute("UPDATE students SET name = ?, grade = ? WHERE id = ?",
                      (student.name, student.grade, student_id))
        conn.commit()
        conn.close()
        return {"message": "Student updated successfully", "id": student_id, "name": student.name, "grade": student.grade}
    except sqlite3.Error as e:
        print(e)
        return {"error": "Failed to update student"}

@app.delete("/students/{student_id}")
async def delete_student(student_id: int):
    try:
        conn = sqlite3.connect('students.db')
        cursor = conn.cursor()
        cursor.execute("DELETE FROM students WHERE id = ?", (student_id,))
        conn.commit()
        conn.close()
        return {"message": "Student deleted"}
    except sqlite3.Error as e:
        print(e)
        return {"error": "Failed to delete student"}