from pydantic import BaseModel,EmailStr


class UserCreateModel(BaseModel):
    username: str 
    email: EmailStr 
    password: str

class UserModel (BaseModel):
    username: str
    is_verified: bool
    email: EmailStr

class UserLoginModel(BaseModel):
    username : str
    password : str 

class PasswordResetRequestModel(BaseModel):
    email: EmailStr


class PasswordResetConfirmModel(BaseModel):
    email: EmailStr
    code: str
    new_password: str
    confirm_new_password: str