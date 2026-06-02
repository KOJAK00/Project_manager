from fastapi import status,BackgroundTasks,HTTPException
from src.db.models import User
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession
from src.errors import UserAlreadyExists,InvalidCredentials,InvalidToken,UserNotFound
from .schemas import UserCreateModel,UserLoginModel,UserModel
from src.db.redis import add_jti_to_blocklist
from fastapi.responses import JSONResponse
from datetime import timedelta,datetime
from src.celery_tasks import send_email
from src.config import Config

from .utils import create_access_token, verify_password,generate_password_hash,create_url_safe_token,decode_url_safe_token
REFRESH_TOKEN_EXPIRY=2 

class UserService:
    async def get_user_by_email(self, email: str, session: AsyncSession):
        statement = select(User).where(User.email == email)

        result = await session.exec(statement)

        return result.first()
    
    async def get_user_by_username(self, username: str, session: AsyncSession):
        statement = select(User).where(User.username == username)

        result = await session.exec(statement)

        return result.first()
    
    async def user_exists(self, email , session: AsyncSession):
        user = await self.get_user_by_email(email, session)

        return True if user is not None  else False
    
    async def username_exists(self, username, session: AsyncSession):
        user = await self.get_user_by_username(username, session)

        return True if user is not None  else False
    
    async def update_user(self,user:User,user_data:dict,session:AsyncSession):

        for k,v in user_data.items():
            setattr(user,k,v)

        await session.commit()  

        return user
    async def create_user(self, user_data: UserCreateModel,bg_tasks : BackgroundTasks,session: AsyncSession):
        email = user_data.email
        user_data_dict = user_data.model_dump()

        new_user = User(**user_data_dict)
        new_user.hashed_password = generate_password_hash(user_data_dict["password"])
        
        if await self.user_exists(new_user.email,session):
            raise UserAlreadyExists()
        
        if await self.username_exists(new_user.username,session):
            raise UserAlreadyExists()
    
        session.add(new_user)


        await session.commit()

        token = create_url_safe_token({"email":email})

        link =f"http://{Config.DOMAIN}/api/v1/user/verify/{token}"
        new_user:UserModel
        html_message = f"""
        <h1>Verify your email</h1>
        <p>Please click this <a href="{link}">link</a> to verify your email</p>

    """
        emails = [email]
        subject= "Welcome to app"
        send_email.delay(emails,subject,html_message)  

        return {
            "messagee":"Account Created! check email to verify your account",
            "user":new_user
        }
    async def verify_user_account(self,token:str,session:AsyncSession):
    
        token_data = decode_url_safe_token(token)

        if token_data is None:
            raise InvalidToken
        user_email = token_data.get('email')

        if user_email:
            user = await self.get_user_by_email(user_email,session)

            if not user:
                raise UserNotFound() 
            
            await self.update_user(user,{'is_verified':True},session)
            
            return JSONResponse(
                content={"message":"Account has been succefully verified"},
                status_code=status.HTTP_200_OK
            )
        return JSONResponse(
            content={"message":"error occured during verification"},
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
    
    async def password_reset_request(self,email_data,
                                 bg_tasks:BackgroundTasks,session:AsyncSession):
        email = email_data.email
        if not await self.user_exists(email,session):
            raise UserNotFound()
        token = create_url_safe_token({"email": email})

        link = f"http://{Config.DOMAIN}/api/v1/user/password-reset-confirm/{token}"

        html_message = f"""
        <h1>Reset Your Password</h1>
        <p>Please click this <a href="{link}">link</a> to Reset Your Password</p>
        """
        subject = "Reset Your Password"
        emails = [email]
        send_email.delay(emails,subject,html_message)  
        return JSONResponse(
            content={
                "message": "Please check your email for instructions to reset your password",
            },
            status_code=status.HTTP_200_OK,
        )

    async def reset_account_password(
    self,
    token: str,
    passwords, 
    session: AsyncSession ,
):
        new_password = passwords.new_password
        confirm_password = passwords.confirm_new_password

        if new_password != confirm_password:
            raise HTTPException(
                detail="Passwords do not match", status_code=status.HTTP_400_BAD_REQUEST
            )

        token_data = decode_url_safe_token(token)
        if token_data is None:
            raise InvalidToken()

        user_email = token_data.get("email")

        if user_email:
            user = await self.get_user_by_email(user_email, session)

            if not user:
                raise UserNotFound()

            passwd_hash = generate_password_hash(new_password)
            await self.update_user(user, {"hashed_password": passwd_hash}, session)

            return JSONResponse(
                content={"message": "Password reset Successfully"},
                status_code=status.HTTP_200_OK,
            )

        return JSONResponse(
            content={"message": "Error occured during password reset."},
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )
        
    async def login_users(
        self,login_data: UserLoginModel, session: AsyncSession 
    ):
        username = login_data.username
        password = login_data.password

        user = await self.get_user_by_username(username, session)

        if user is not None:
            password_valid = verify_password(password, user.hashed_password)

            if password_valid:
                access_token = create_access_token(
                    user_data={"email": user.email, "user_id": str(user.id)}
                )

                refresh_token = create_access_token(
                    user_data={"email": user.email, "user_id": str(user.id)},
                    refresh=True,
                    expiry=timedelta(days=REFRESH_TOKEN_EXPIRY),
                )

                return JSONResponse(
                    content={
                        "message": "Login successful",
                        "access_token": access_token,
                        "refresh_token": refresh_token,
                        "user": {"email": user.email, "id": str(user.id)},
                    }
                )

        raise InvalidCredentials()
    
    async def get_new_access_token(self,token_details):
        expiry_timestamp = token_details["exp"]

        if datetime.fromtimestamp(expiry_timestamp) > datetime.now():
            new_access_token = create_access_token(user_data=token_details["user"])

            return JSONResponse(content={"access_token": new_access_token})

        raise InvalidToken()
    
    async def get_current_logged_user(self,user,_):
        return user
    
    async def revoke_token(self,token_details):

        jti = token_details['jti']

        await add_jti_to_blocklist(jti)

        return JSONResponse(
            content={
                "message":"Logged Out Successfully"
            },
            status_code=status.HTTP_200_OK
        )
    