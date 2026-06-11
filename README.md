# Project Management API

A collaborative Project Management System built with FastAPI that allows teams to manage projects, tasks, comments, notifications, and user roles through a secure JWT-based authentication system.

## Features

### Authentication & Authorization

* User Registration
* JWT Authentication
* Email Verification
* Password Reset via Email
* Token Revocation (Logout)
* Role-Based Access Control (RBAC)

### Project Management

* Create Projects
* Update Projects
* Delete Projects
* View Project Details

### Team Management

* Add Members to Projects
* Remove Members
* Assign Roles
* Manage Permissions

### Task Management

* Create Tasks
* Update Tasks
* Delete Tasks
* Assign Tasks to Members
* Track Task Status

### Collaboration

* Task Comments
* Notifications
* Audit Logs

### Background Processing

* Email Sending using Celery
* Project Report Generation using Celery
* Redis Message Broker
* Auditlog 

---

## Tech Stack

* FastAPI
* PostgreSQL
* SQLModel
* Alembic
* Redis
* Celery
* JWT Authentication
* Pydantic
* SMTP Email Service

---

## Installation

### Clone Repository

```bash
git clone https://github.com/KOJAK00/Project_manager.git
cd Project_manager
```

### Create Virtual Environment

```bash
python -m venv venv
source venv/bin/activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

---

## Environment Variables

Create a `.env` file in the project root:

```env
DATABASE_URL=
JWT_SECRET = 
JWT_ALGORITHM = 
REDIS_HOST=
REDIS_PORT=

MAIL_USERNAME= 
MAIL_PASSWORD= 
MAIL_PORT= 
MAIL_SERVER=
MAIL_FROM=
MAIL_FROM_NAME=

DOMAIN=
```

---

## Database Setup

Run migrations:

```bash
alembic upgrade head
```

Seed sample data:

```bash
python -m seeders.seed
```

---

## Running the Application

Start FastAPI:

```bash
fastapi dev src/
```

---

## Running Celery Worker

```bash
celery -A src.celery_tasks.c_app worker
```

---

## API Documentation

Swagger UI:

```text
http://localhost:8000/docs
```

ReDoc:

```text
http://localhost:8000/redoc
```
---
### External API
The system integrates with the Nager.Date Public Holidays API. When creating tasks, due dates are validated against official public holidays to prevent scheduling work on non-working days.
---

## Demo Accounts

### Owner

Email:
[admin@test.com](mailto:admin@test.com)

Password:
password123

### Manager

Email:
[manager@test.com](mailto:manager@test.com)

Password:
password123

### Member

Email:
[member@test.com](mailto:member@test.com)

Password:
password123

### Viewer

Email:
[viewer@test.com](mailto:viewer@test.com)

Password:
password123

---

## License

This project was built for educational and portfolio purposes.
