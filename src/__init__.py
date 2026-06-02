from fastapi import FastAPI
from src.auth.routes import auth_router
from src.errors import register_error_handlers

version = 'v1'
version_prefix =f"/api/{version}"
app = FastAPI(
    title='Projects Manager',
    description='',
    version=version
)
register_error_handlers(app)
app.include_router(auth_router,prefix=f"{version_prefix}/user", tags=['users'])

