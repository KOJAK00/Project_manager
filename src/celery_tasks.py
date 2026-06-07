from celery import Celery
from src.report import create_report
from src.mail import mail,create_message
from asgiref.sync import async_to_sync
import asyncio
from sqlmodel.ext.asyncio.session import AsyncSession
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
    
        