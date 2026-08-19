from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models import Student, Course, Enrollment
from schemas import EnrollmentCreate, EnrollmentResponse


router = APIRouter()


@router.post(
    "/enrollments",
    response_model=EnrollmentResponse,
    status_code=201
)
def create_enrollment(
    data: EnrollmentCreate,
    db: Session = Depends(get_db)
):
    student = (
        db.query(Student)
        .filter(Student.id == data.student_id)
        .first()
    )

    if student is None:
        raise HTTPException(
            status_code=404,
            detail="Sinh viên không tồn tại"
        )

    course = (
        db.query(Course)
        .filter(Course.id == data.course_id)
        .first()
    )

    if course is None:
        raise HTTPException(
            status_code=404,
            detail="Khóa học không tồn tại"
        )

    if student.status != "ACTIVE":
        raise HTTPException(
            status_code=400,
            detail="Sinh viên không ACTIVE"
        )

    if course.status != "OPEN":
        raise HTTPException(
            status_code=400,
            detail="Khóa học không OPEN"
        )

    enrollment = (
        db.query(Enrollment)
        .filter(
            Enrollment.student_id == data.student_id,
            Enrollment.course_id == data.course_id
        )
        .first()
    )

    if enrollment:
        raise HTTPException(
            status_code=400,
            detail="Sinh viên đã đăng ký khóa học"
        )

    current_count = (
        db.query(Enrollment)
        .filter(Enrollment.course_id == data.course_id)
        .count()
    )

    if current_count >= course.max_students:
        raise HTTPException(
            status_code=400,
            detail="Khóa học đã đủ số lượng"
        )

    new_enrollment = Enrollment(
        student_id=data.student_id,
        course_id=data.course_id,
        enrolled_at=datetime.now()
    )

    db.add(new_enrollment)
    db.commit()
    db.refresh(new_enrollment)

    return new_enrollment


@router.get("/students/{student_id}/courses")
def get_student_courses(
    student_id: int,
    db: Session = Depends(get_db)
):
    student = (
        db.query(Student)
        .filter(Student.id == student_id)
        .first()
    )

    if student is None:
        raise HTTPException(
            status_code=404,
            detail="Sinh viên không tồn tại"
        )

    courses = []

    enrollments = (
        db.query(Enrollment)
        .filter(Enrollment.student_id == student_id)
        .all()
    )

    for enrollment in enrollments:
        course = (
            db.query(Course)
            .filter(Course.id == enrollment.course_id)
            .first()
        )

        if course:
            courses.append({
                "id": course.id,
                "name": course.name
            })

    return {
        "student_id": student.id,
        "full_name": student.full_name,
        "courses": courses
    }