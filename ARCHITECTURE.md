Architecture
Project Structure

The project follows a modular layered architecture where each feature is isolated into its own module. This structure was chosen to improve maintainability, scalability, and separation of concerns.

Each module contains its own:

Schemas
Services
Routes
Dependencies (when needed)

This organization makes the codebase easier to navigate and allows new features to be added without affecting unrelated modules.

Business Logic

Business logic is implemented inside the Service Layer.

Instead of placing logic directly inside API routes, routes are kept lightweight and are only responsible for:

Receiving requests
Validating input
Calling services
Returning responses

Examples of business logic handled by services include:

User registration
Login and token generation
Project membership management
Role validation
Task assignment
Notification creation
Audit logging

This separation improves code reusability and makes testing easier.

Authentication

Authentication is implemented using JWT (JSON Web Tokens).

Login Flow
User submits credentials.
Credentials are validated.
An Access Token and Refresh Token are generated.
Tokens are returned to the client.
Protected Endpoints

Protected endpoints use custom authentication dependencies that:

Extract the JWT token.
Validate the token signature.
Check token expiration.
Verify that the token has not been revoked.
Token Revocation

Redis is used to maintain a token blacklist.

When a user logs out:

The token JTI is stored in Redis.
Future requests using the revoked token are rejected.

Role-Based Access Control (RBAC)

Project permissions are managed through the ProjectMember model.

Each project member is assigned one of the following roles:

OWNER
MANAGER
MEMBER
VIEWER

Authorization checks are implemented using custom dependencies.

Before performing protected actions, the system verifies:

The user belongs to the project.
The user has the required role.

This ensures that users can only perform actions allowed by their assigned permissions.


BackgroundTasks Usage

FastAPI BackgroundTasks are used for lightweight asynchronous operations that should not delay API responses.

Examples include:

Creating audit log entries

These operations are quick to execute and do not require a dedicated worker process.


Celery Usage

Celery is used for heavier background operations that may take noticeable time to complete.

Examples include:

Sending verification emails
Sending password reset emails
Generating project reports

Redis is used as the message broker between the FastAPI application and Celery workers.

Using Celery prevents long-running tasks from blocking incoming API requests and improves overall application responsiveness.


Why Async?

The application uses asynchronous database sessions and asynchronous request handling.

This approach was chosen because most API operations are I/O bound rather than CPU bound.

Examples include:

Database queries
Redis operations
Authentication checks

Using async allows the server to handle multiple requests efficiently while waiting for external resources, resulting in better concurrency and resource utilization.


Challenges and Lessons Learned

The most challenging part of the project was integrating Celery with an asynchronous FastAPI application.

Celery tasks execute in a synchronous environment by default, while the application relies heavily on asynchronous database operations and services.

This required careful handling of the interaction between asynchronous and synchronous code, especially when:

Accessing the database from Celery tasks
Reusing service-layer functionality
Managing event loops correctly

Several issues related to async/sync boundaries, session management, and task execution had to be resolved before achieving a stable implementation.

This part of the project provided valuable experience in understanding how asynchronous applications interact with external task queues and background workers.