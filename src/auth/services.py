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

from .utils import hash_reset_code,generate_reset_code,create_access_token, verify_password,generate_password_hash,create_url_safe_token,decode_url_safe_token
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
    async def create_user(self, user_data: UserCreateModel,session: AsyncSession):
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
                                 session:AsyncSession):
        email = email_data.email
        user = await self.get_user_by_email(email, session)

        if not user:
            return JSONResponse(
            content={
                "message": (
                    "If an account exists, "
                    "a password reset code has been sent."
                )
            },
            status_code=200
        )
        code = generate_reset_code()
        user.reset_code_hash = hash_reset_code(code)
        user.reset_code_expires_at = (
        datetime.utcnow() + timedelta(minutes=10)
    )
        user.reset_code_attempts = 0
        await session.commit()

        

        html_message = f"""
        <h1>Password Reset</h1>
        <p>Your password reset code is:</p>
        <h2>{code}</h2>
        <p>This code expires in 10 minutes.</p>
        """

        send_email.delay(
        [email],
        "Password Reset Code",
        html_message
    ) 
        return JSONResponse(
            content={
                "message": "Please check your email for instructions to reset your password",
            },
            status_code=status.HTTP_200_OK,
        )

    async def reset_account_password(
    self,
    data,
    session: AsyncSession ,
):
        user = await self.get_user_by_email(
            data.email,
            session
        )

        if not user:
            raise UserNotFound()

        if data.new_password != data.confirm_new_password:
            raise HTTPException(
                status_code=400,
                detail="Passwords do not match"
            )

        if not user.reset_code_hash:
            raise HTTPException(
                status_code=400,
                detail="No active reset request"
            )

        if (
            user.reset_code_expires_at
            and datetime.utcnow() > user.reset_code_expires_at
        ):
            raise HTTPException(
                status_code=400,
                detail="Reset code expired"
            )

        if user.reset_code_attempts >= 5:
            raise HTTPException(
                status_code=400,
                detail="Too many attempts"
            )

        submitted_hash = hash_reset_code(data.code)

        if submitted_hash != user.reset_code_hash:
            user.reset_code_attempts += 1
            await session.commit()

            raise HTTPException(
                status_code=400,
                detail="Invalid reset code"
            )

        user.hashed_password = generate_password_hash(
            data.new_password
        )

        user.reset_code_hash = None
        user.reset_code_expires_at = None
        user.reset_code_attempts = 0

        await session.commit()

        return JSONResponse(
            content={
                "message":
                "Password reset successfully"
            },
            status_code=200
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
    