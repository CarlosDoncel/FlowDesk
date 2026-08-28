from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.test_case import TestCase
from app.models.user import User
from app.schemas.test_case import TestCaseCreate, TestCaseUpdate
from app.services.activity_service import log_activity


def list_test_cases(db: Session, project_id: str | None = None) -> list[TestCase]:
    query = db.query(TestCase)
    if project_id:
        query = query.filter(TestCase.project_id == project_id)
    return query.all()


def get_test_case_or_404(db: Session, test_case_id: str) -> TestCase:
    tc = db.query(TestCase).filter(TestCase.id == test_case_id).first()
    if not tc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Test case not found")
    return tc


def create_test_case(db: Session, data: TestCaseCreate) -> TestCase:
    tc = TestCase(**data.model_dump())
    db.add(tc)
    db.commit()
    db.refresh(tc)
    return tc


def update_test_case(db: Session, tc: TestCase, data: TestCaseUpdate) -> TestCase:
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(tc, field, value)
    db.commit()
    db.refresh(tc)
    return tc


def update_test_case_status(db: Session, tc: TestCase, new_status, actor: User) -> TestCase:
    tc.status = new_status
    db.flush()
    status_value = new_status.value if hasattr(new_status, "value") else new_status
    log_activity(
        db,
        project_id=tc.project_id,
        user_id=actor.id,
        action=f"{actor.name} marked test case \"{tc.title}\" as {status_value}",
        entity_type="test_case",
        entity_id=tc.id,
    )
    db.commit()
    db.refresh(tc)
    return tc


def delete_test_case(db: Session, tc: TestCase) -> None:
    db.delete(tc)
    db.commit()
