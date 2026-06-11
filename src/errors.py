from fastapi import Request,FastAPI,status
from typing import Any,Callable
from fastapi.responses import JSONResponse

class ProjectException(Exception):
    pass
class InvalidToken(ProjectException):
    """User has provided an invalid or expired token"""
    pass
class UserAlreadyExists(ProjectException):
    """User has provided an email for a user who exists during sign up."""
    pass
class InvalidCredentials(ProjectException):
    """User has provided wrong email or password during log in."""
    pass
class RefreshTokenRequired(ProjectException):
    """User has provided an access token when a refresh token is needed"""
    pass
class AccountNotVerified(ProjectException):
    """"account is not verifed"""
    pass
class AccessTokenRequired(ProjectException):
    """User has provided a refresh token when an access token is needed"""
    pass
class InsufficientPermission(ProjectException):
    """User does not have the necessary permissions to perform an action."""
    pass
class UserNotFound(ProjectException):
    """User Not found"""
    pass
class ProjectalreadyExists(ProjectException):
    """Project name already exists"""
    pass
class YoureNotMember(ProjectException):
    """Project name already exists"""
    pass
class ProjectNotFound(ProjectException):
    """Project doesnt exist"""
    pass
class MemberAlreadyExists(ProjectException):
    """Member is already exist"""
    pass
class MemberNotfound(ProjectException):
    """Member is not found"""
    pass
class TaskNotfound(ProjectException):
    """task is not found"""
    pass
class TaskAlreaadyAssigned(ProjectException):
    """task is already assigned to the same user"""
    pass
class UserNotInProject(ProjectException):
    """User isnot in this project"""
    pass
class NotificationNotFound(ProjectException):
    """Notification not found"""
    pass
class DueDateOnHoliday(ProjectException):
    """There's a public holiday in this day"""

def create_exception_handler(
    status_code: int, initial_detail: Any

) -> Callable[[Request, Exception], JSONResponse]:

    async def exception_handler(request: Request, exc: ProjectException):

        return JSONResponse(content=initial_detail, status_code=status_code)

    return exception_handler

def register_error_handlers(app: FastAPI):
    app.add_exception_handler(
        UserAlreadyExists,
        create_exception_handler(
            status_code=status.HTTP_409_CONFLICT,
            initial_detail={
                "message": "User with this informations already exists",
                "error_code": "user_exists",
            },
        ),
    )
    app.add_exception_handler(
        InvalidCredentials,
        create_exception_handler(
            status_code=status.HTTP_401_UNAUTHORIZED,
            initial_detail={
                "message": "Invalid Email Or Password",
                "error_code": "invalid_email_or_password",
            },
        ),
    )

    app.add_exception_handler(
        InvalidToken,
        create_exception_handler(
            status_code=status.HTTP_401_UNAUTHORIZED,
            initial_detail={
                "message": "Token is invalid Or expired",
                "resolution": "Please get new token",
                "error_code": "invalid_token",
            },
        ),
    )

    app.add_exception_handler(
        AccessTokenRequired,
        create_exception_handler(
            status_code=status.HTTP_401_UNAUTHORIZED,
            initial_detail={
                "message": "Please provide a valid access token",
                "resolution": "Please get an access token",
                "error_code": "access_token_required",
            },
        ),
    )

    app.add_exception_handler(
        InsufficientPermission,
        create_exception_handler(
            status_code=status.HTTP_403_FORBIDDEN,
            initial_detail={
                "message": "You do not have enough permissions to perform this action",
                "error_code": "insufficient_permissions",
            },
        ),
    )

    app.add_exception_handler(
        RefreshTokenRequired,
        create_exception_handler(
            status_code=status.HTTP_401_UNAUTHORIZED,
            initial_detail={
                "message": "Please provide a valid refresh token",
                "resolution": "Please get an refresh token",
                "error_code": "refresh_token_required",
            },
        ),
    )
    app.add_exception_handler(
        AccountNotVerified,
        create_exception_handler(
            status_code=status.HTTP_403_FORBIDDEN,
            initial_detail={
                "message": "Account is not verified yet",
                "error_code": "account_not_verifed",
                "resolution": "Please check your email for verification details"
            },
        ),
    )

    app.add_exception_handler(
        UserNotFound,
        create_exception_handler(
            status_code=status.HTTP_404_NOT_FOUND,
            initial_detail={
                "message": "User not found",
                "error_code": "user_not_found",
            },
        ),
    )

    app.add_exception_handler(
        ProjectalreadyExists,
        create_exception_handler(
            status_code=status.HTTP_409_CONFLICT,
            initial_detail={
                "message": "Project with this name already exists",
                "error_code": "Project_exists",
            },
        ),
    )
    
    app.add_exception_handler(
        YoureNotMember,
        create_exception_handler(
            status_code=status.HTTP_403_FORBIDDEN,
            initial_detail={
                "message": "You're not a member in this project",
                "error_code": "Not_A_Member",
            },
        ),
    )

    app.add_exception_handler(
        ProjectNotFound,
        create_exception_handler(
            status_code=status.HTTP_404_NOT_FOUND,
            initial_detail={
                "message": "Project Not Found",
                "error_code": "Project_Not_Found",
            },
        ),
    )

    app.add_exception_handler(
        MemberAlreadyExists,
        create_exception_handler(
            status_code=status.HTTP_409_CONFLICT,
            initial_detail={
                "message": "Member is already exists in this project",
                "error_code": "Member_Exists",
            },
        ),
    )
    
    app.add_exception_handler(
        MemberNotfound,
        create_exception_handler(
            status_code=status.HTTP_404_NOT_FOUND,
            initial_detail={
                "message": "Member is'nt assigned to this project",
                "error_code": "Member_Not_Found",
            },
        ),
    )

    app.add_exception_handler(
        TaskNotfound,
        create_exception_handler(
            status_code=status.HTTP_404_NOT_FOUND,
            initial_detail={
                "message": "Task is nout found",
                "error_code": "Task_Not_Found",
            },
        ),
    )

    app.add_exception_handler(
        TaskAlreaadyAssigned,
        create_exception_handler(
            status_code=status.HTTP_409_CONFLICT,
            initial_detail={
                "message": "Task is already assigned",
                "error_code": "Task_Found",
            },
        ),
    )

    app.add_exception_handler(
        UserNotInProject,
        create_exception_handler(
            status_code=status.HTTP_404_NOT_FOUND,
            initial_detail={
                "message": "User is not in this project",
                "error_code": "UserNot_InProject",
            },
        ),
    )

    app.add_exception_handler(
        NotificationNotFound,
        create_exception_handler(
            status_code=status.HTTP_404_NOT_FOUND,
            initial_detail={
                "message": "Notification not found",
                "error_code": "notification_not_found",
            },
        ),
    )
    app.add_exception_handler(
    DueDateOnHoliday,
    create_exception_handler(
        status_code=status.HTTP_400_BAD_REQUEST,
        initial_detail={
            "message": "Due date falls on an official public holiday",
            "error_code": "due_date_holiday",
        },
    ),
)