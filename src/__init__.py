from fastapi import FastAPI
from src.auth.routes import auth_router
from src.errors import register_error_handlers
from src.projects.routes import projects_router
from src.tasks.routes import tasks_router
from src.comments.routes import comments_router
from src.notfications.routes import notification_router
from src.auditlog.routes import audit_router
from src.reports.routes import router
version = 'v1'
version_prefix =f"/api/{version}"
app = FastAPI(
    title='Projects Manager',
    description='',
    version=version
)

register_error_handlers(app)
app.include_router(auth_router,prefix=f"{version_prefix}/user", tags=['users'])
app.include_router(projects_router,prefix=f"{version_prefix}/projects", tags=['projects'])
app.include_router(tasks_router,prefix=f"{version_prefix}", tags=['tasks'])
app.include_router(comments_router,prefix=f"{version_prefix}", tags=['comments'])
app.include_router(notification_router,prefix=f"{version_prefix}/notifications", tags=['notifications'])
app.include_router(audit_router,prefix=f"{version_prefix}/audit", tags=['audit'])
app.include_router(router,prefix=f"{version_prefix}", tags=['reports'])



