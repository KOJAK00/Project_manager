from celery import Celery,shared_task
from src.report import create_report
from src.mail import mail,create_message
from asgiref.sync import async_to_sync
from src.import_file import import_projects_async

c_app=Celery()

c_app.config_from_object('src.config')

@c_app.task()
def send_email(recipients:list[str],subject:str,body:str):
        message = create_message(
        recipient=recipients,
        subject=subject,
        body=body
    )

        async_to_sync(mail.send_message)(message)
        print("Email_sent")

@c_app.task(bind=True)
def generate_project_report1(self,project_id: int):
    return async_to_sync(create_report)(project_id)

@c_app.task
def import_projects(file_path: str):
    return async_to_sync(import_projects_async)(file_path)
