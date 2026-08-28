from pydantic import BaseModel


class SearchResult(BaseModel):
    type: str  # "project" | "task" | "bug" | "test_case"
    id: str
    title: str
    subtitle: str  # texto secundario, ej. nombre del proyecto
    project_id: str | None = None
