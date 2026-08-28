from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.project import Project, ProjectMember
from app.models.user import User
from app.schemas.project import ProjectCreate, ProjectUpdate


def list_projects_for_user(db: Session, user: User) -> list[Project]:
    """
    Admin ve todos los proyectos; el resto solo ve proyectos
    donde es owner o miembro.
    """
    from app.models.user import UserRole

    if user.role == UserRole.ADMIN:
        return db.query(Project).all()

    member_project_ids = (
        db.query(ProjectMember.project_id)
        .filter(ProjectMember.user_id == user.id)
        .subquery()
    )
    return (
        db.query(Project)
        .filter(
            (Project.owner_id == user.id) | (Project.id.in_(member_project_ids))
        )
        .all()
    )


def get_project_or_404(db: Session, project_id: str) -> Project:
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    return project


def create_project(db: Session, data: ProjectCreate, owner: User) -> Project:
    project = Project(name=data.name, description=data.description, owner_id=owner.id)
    db.add(project)
    db.flush()

    # El creador queda automáticamente como miembro del proyecto
    db.add(ProjectMember(project_id=project.id, user_id=owner.id, role_in_project="owner"))
    db.commit()
    db.refresh(project)
    return project


def update_project(db: Session, project: Project, data: ProjectUpdate) -> Project:
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(project, field, value)
    db.commit()
    db.refresh(project)
    return project


def delete_project(db: Session, project: Project) -> None:
    db.delete(project)
    db.commit()


def add_member_by_email(db: Session, project: Project, email: str, role_in_project: str) -> ProjectMember:
    user = db.query(User).filter(User.email == email).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No user with that email — they need to create a FlowDesk account first",
        )

    existing = (
        db.query(ProjectMember)
        .filter(ProjectMember.project_id == project.id, ProjectMember.user_id == user.id)
        .first()
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="User is already a member"
        )

    member = ProjectMember(project_id=project.id, user_id=user.id, role_in_project=role_in_project)
    db.add(member)
    db.commit()
    db.refresh(member)
    return member


def list_members(db: Session, project_id: str) -> list[dict]:
    rows = (
        db.query(ProjectMember, User)
        .join(User, ProjectMember.user_id == User.id)
        .filter(ProjectMember.project_id == project_id)
        .all()
    )
    return [
        {
            "id": member.id,
            "user_id": user.id,
            "name": user.name,
            "email": user.email,
            "role_in_project": member.role_in_project,
        }
        for member, user in rows
    ]
