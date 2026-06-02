from fastapi import APIRouter, Depends, status,BackgroundTasks
from .schemas import UserCreateModel, UserModel , UserLoginModel, PasswordResetConfirmModel,PasswordResetRequestModel
from src.db.main import get_session
from sqlmodel.ext.asyncio.session import AsyncSession
from .services import UserService
from .dependencies import get_current_user,IsVerified,AccessTokenBearer,RefreshTokenBearer
auth_router = APIRouter()
user_service = UserService()
isverified = IsVerified()
@auth_router.post(
    "/signup",  status_code=status.HTTP_201_CREATED
)
async def create_user_account(
    user_data: UserCreateModel,
    bg_tasks : BackgroundTasks,
    session: AsyncSession = Depends(get_session)
):
    
    return await user_service.create_user(user_data,bg_tasks,session)
@auth_router.get("/verify/{token}")
async def verify_user_account(token:str,session:AsyncSession=Depends(get_session)):
    
    return await user_service.verify_user_account(token,session)
@auth_router.post("/login")
async def login_users(
    login_data: UserLoginModel, session: AsyncSession = Depends(get_session)
):
    return await user_service.login_users(login_data,session)

@auth_router.get("/me", response_model=UserModel)
async def get_current_logged_user(
    user=Depends(get_current_user),  _: bool = Depends(isverified)
):
    return await user_service.get_current_logged_user(user,_)

@auth_router.post("/password-reset-request")
async def password_reset_request(email_data: PasswordResetRequestModel,
                                 bg_tasks:BackgroundTasks,
                                 session: AsyncSession = Depends(get_session)
):
    
    return await user_service.password_reset_request(email_data,bg_tasks,session)


@auth_router.post("/password-reset-confirm/{token}")
async def reset_account_password(
    token: str,
    passwords: PasswordResetConfirmModel,
    session: AsyncSession = Depends(get_session),
):
    
    return await user_service.reset_account_password(token,passwords,session)


@auth_router.get("/refresh_token")
async def get_new_access_token(token_details: dict = Depends(RefreshTokenBearer())):
    return await user_service.get_new_access_token(token_details)

@auth_router.get('/logout')
async def revoke_token(token_details:dict=Depends(AccessTokenBearer())):

    return await user_service.revoke_token(token_details)


