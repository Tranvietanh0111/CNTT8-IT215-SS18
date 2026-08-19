from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

departments = [
    {"id": 1, "name": "CNTT"},
    {"id": 2, "name": "Kinh tế"}
]

students = [
    {"id": 1, "full_name": "Nguyen Van A", "status": "ACTIVE", "department_id": 1},
    {"id": 2, "full_name": "Tran Thi B", "status": "INACTIVE", "department_id": 2}
]

courses = [
    {"id": 1, "name": "Python", "status": "OPEN"},
    {"id": 2, "name": "FastAPI", "status": "OPEN"},
    {"id": 3, "name": "Java", "status": "CLOSED"}
]

enrollments = [
    {"id": 1, "student_id": 1, "course_id": 1}
]


class EnrollmentCreate(BaseModel):
    student_id: int
    course_id: int


@app.get("/students/{student_id}")
def get_student(student_id: int):
    for student in students:
        if student["id"] == student_id:
            break
    else:
        raise HTTPException(status_code=404, detail="Sinh viên không tồn tại")

    department = None

    for item in departments:
        if item["id"] == student["department_id"]:
            department = item

    student_courses = []

    for enrollment in enrollments:
        if enrollment["student_id"] == student_id:
            for course in courses:
                if course["id"] == enrollment["course_id"]:
                    student_courses.append(course)

    return {
        "student": student,
        "department": department,
        "courses": student_courses
    }


@app.post("/enrollments", status_code=201)
def create_enrollment(data: EnrollmentCreate):
    student = None
    for item in students:
        if item["id"] == data.student_id:
            student = item
    if student is None:
        raise HTTPException(status_code=404, detail="Sinh viên không tồn tại")
    if student["status"] != "ACTIVE":
        raise HTTPException(status_code=400, detail="Sinh viên không ACTIVE")
    course = None
    for item in courses:
        if item["id"] == data.course_id:
            course = item
    if course is None:
        raise HTTPException(status_code=404, detail="Khóa học không tồn tại")
    if course["status"] != "OPEN":
        raise HTTPException(status_code=400, detail="Khóa học không OPEN")
    for item in enrollments:
        if item["student_id"] == data.student_id and item["course_id"] == data.course_id:
            raise HTTPException(
                status_code=400, detail="Sinh viên đã đăng ký khóa học này")
    new_enrollment = {
        "id": len(enrollments) + 1,
        "student_id": data.student_id,
        "course_id": data.course_id
    }

    enrollments.append(new_enrollment)

    return new_enrollment
