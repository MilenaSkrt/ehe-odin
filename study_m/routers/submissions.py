from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import get_db
from models import Submission, Task, User
from pydantic import BaseModel
from datetime import datetime
from auth_utils import get_current_user

router = APIRouter(prefix="/submissions", tags=["submissions"])


# Pydantic модель - исправлено поле content вместо code
class SubmissionCreate(BaseModel):
    task_id: int
    content: str  # исправлено: content вместо code


class SubmissionResponse(BaseModel):
    id: int
    task_id: int
    user_id: int  # в модели поле user_id, а не student_id
    content: str
    grade: int | None  # в модели grade, а не score
    comment: str | None

    # submitted_at: datetime  # у тебя в модели нет этого поля

    class Config:
        from_attributes = True


# Сдать задание (студент)
@router.post("/", response_model=SubmissionResponse)
def create_submission(
        sub: SubmissionCreate,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    # Проверяем существование задания
    task = db.query(Task).filter(Task.id == sub.task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Задание не найдено")

    # Создаем сдачу - используем правильные имена полей
    new_sub = Submission(
        user_id=current_user.id,  # user_id, а не student_id
        task_id=sub.task_id,
        content=sub.content,  # content, а не code
        grade=None,  # grade, а не score
        comment=None
    )

    db.add(new_sub)
    db.commit()
    db.refresh(new_sub)
    return new_sub


# Получить все сдачи текущего студента
@router.get("/my-submissions", response_model=list[SubmissionResponse])
def get_my_submissions(
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    submissions = db.query(Submission).filter(
        Submission.user_id == current_user.id  # user_id, а не student_id
    ).all()
    return submissions


# Получить все сдачи студента (для преподавателя)
@router.get("/student/{student_id}", response_model=list[SubmissionResponse])
def get_student_submissions(
        student_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    # Проверка прав (раскомментируй когда добавишь роли)
    # if current_user.role_id not in [1, 3]:  # админ или преподаватель
    #     raise HTTPException(status_code=403, detail="Not enough permissions")

    student = db.query(User).filter(User.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Студент не найден")

    submissions = db.query(Submission).filter(
        Submission.user_id == student_id  # user_id
    ).all()
    return submissions


# Получить все сдачи по заданию (для преподавателя)
@router.get("/task/{task_id}", response_model=list[SubmissionResponse])
def get_task_submissions(
        task_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    # Проверка прав
    # if current_user.role_id not in [1, 3]:
    #     raise HTTPException(status_code=403, detail="Not enough permissions")

    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Задание не найдено")

    submissions = db.query(Submission).filter(
        Submission.task_id == task_id
    ).all()
    return submissions


# Выставить оценку (только преподаватель)
class GradeSubmission(BaseModel):
    grade: int  # grade вместо score
    comment: str | None = None


@router.patch("/{submission_id}/grade")
def grade_submission(
        submission_id: int,
        grade_data: GradeSubmission,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    # Проверка прав
    # if current_user.role_id not in [1, 3]:
    #     raise HTTPException(status_code=403, detail="Only teachers can grade")

    submission = db.query(Submission).filter(Submission.id == submission_id).first()
    if not submission:
        raise HTTPException(status_code=404, detail="Submission not found")

    submission.grade = grade_data.grade  # grade вместо score
    submission.comment = grade_data.comment
    db.commit()
    db.refresh(submission)

    return {"message": "Grade assigned", "submission_id": submission_id, "grade": grade_data.grade}