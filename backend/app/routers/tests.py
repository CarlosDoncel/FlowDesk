from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.permissions import get_current_user, require_role
from app.db.session import get_db
from app.models.user import User, UserRole
from app.schemas.test_case import (
    TestCaseCreate,
    TestCaseRead,
    TestCaseUpdate,
    TestCaseStatusUpdate,
)
from app.schemas.test_run import TestRunCreate, TestRunRead
from app.services import test_case_service, test_run_service

router = APIRouter(prefix="/tests", tags=["testing"])


@router.get("/cases", response_model=list[TestCaseRead])
def list_test_cases(
    project_id: str | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return test_case_service.list_test_cases(db, project_id)


@router.post("/cases", response_model=TestCaseRead, status_code=status.HTTP_201_CREATED)
def create_test_case(
    data: TestCaseCreate,
    db: Session = Depends(get_db),
    # QA es quien principalmente diseña casos de prueba, pero Dev/Admin también pueden
    current_user: User = Depends(require_role(UserRole.ADMIN, UserRole.DEVELOPER, UserRole.QA)),
):
    return test_case_service.create_test_case(db, data)


@router.put("/cases/{test_case_id}", response_model=TestCaseRead)
def update_test_case(
    test_case_id: str,
    data: TestCaseUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN, UserRole.DEVELOPER, UserRole.QA)),
):
    tc = test_case_service.get_test_case_or_404(db, test_case_id)
    return test_case_service.update_test_case(db, tc, data)


@router.patch("/cases/{test_case_id}/status", response_model=TestCaseRead)
def update_test_case_status(
    test_case_id: str,
    data: TestCaseStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN, UserRole.DEVELOPER, UserRole.QA)),
):
    tc = test_case_service.get_test_case_or_404(db, test_case_id)
    return test_case_service.update_test_case_status(db, tc, data.status, actor=current_user)


@router.delete("/cases/{test_case_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_test_case(
    test_case_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN, UserRole.QA)),
):
    tc = test_case_service.get_test_case_or_404(db, test_case_id)
    test_case_service.delete_test_case(db, tc)


@router.get("/runs", response_model=list[TestRunRead])
def list_test_runs(
    project_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return test_run_service.list_test_runs(db, project_id)


@router.get("/runs/latest-per-suite", response_model=list[TestRunRead])
def latest_run_per_suite(
    project_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return test_run_service.latest_run_per_suite(db, project_id)


@router.post("/run", response_model=TestRunRead, status_code=status.HTTP_201_CREATED)
def create_test_run(
    data: TestRunCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN, UserRole.DEVELOPER, UserRole.QA)),
):
    return test_run_service.create_test_run(db, data, actor=current_user)
