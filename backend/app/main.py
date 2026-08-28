from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.routers import auth, users, projects, tasks, bugs, activity, tests, analytics, notifications, search

app = FastAPI(
    title=settings.APP_NAME,
    description="API de FlowDesk — plataforma de gestión de proyectos y QA para equipos pequeños.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(projects.router)
app.include_router(tasks.router)
app.include_router(bugs.router)
app.include_router(activity.router)
app.include_router(tests.router)
app.include_router(analytics.router)
app.include_router(notifications.router)
app.include_router(search.router)


@app.get("/health", tags=["meta"])
def health_check():
    return {"status": "ok", "service": settings.APP_NAME}
