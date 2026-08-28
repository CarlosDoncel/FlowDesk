from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.user import User


def update_own_profile(db: Session, user: User, name: str) -> User:
    user.name = name
    db.commit()
    db.refresh(user)
    return user


def list_users(db: Session) -> list[User]:
    return db.query(User).order_by(User.name).all()


def update_user_role(db: Session, user_id: str, new_role, actor: User) -> User:
    target = db.query(User).filter(User.id == user_id).first()
    if not target:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    if target.id == actor.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You can't change your own role — ask another admin to do it",
        )
    target.role = new_role
    db.commit()
    db.refresh(target)
    return target
