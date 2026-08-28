from pydantic import BaseModel, Field

from app.models.project import ProjectStatus


class ProjectBase(BaseModel):
    name: str = Field(min_length=1, max_length=160)
    description: str = ""


class ProjectCreate(ProjectBase):
    pass


class ProjectUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    status: ProjectStatus | None = None
    progress: int | None = Field(default=None, ge=0, le=100)


class ProjectRead(ProjectBase):
    id: str
    status: ProjectStatus
    progress: int
    owner_id: str

    class Config:
        from_attributes = True


class ProjectMemberAdd(BaseModel):
    email: str
    role_in_project: str = "member"


class ProjectMemberRead(BaseModel):
    id: str
    user_id: str
    name: str
    email: str
    role_in_project: str

    class Config:
        from_attributes = True
