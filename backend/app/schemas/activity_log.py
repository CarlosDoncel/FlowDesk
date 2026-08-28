from datetime import datetime

from pydantic import BaseModel


class ActivityLogRead(BaseModel):
    id: str
    project_id: str
    user_id: str
    action: str
    entity_type: str
    entity_id: str
    created_at: datetime

    class Config:
        from_attributes = True
