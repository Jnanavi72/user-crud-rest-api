# User Management CRUD APIs

## Project Overview
A backend REST API for managing users, built using FastAPI, Python, SQLAlchemy, and MySQL.

## Technologies Used
- Python
- FastAPI
- MySQL
- SQLAlchemy
- Pydantic
- Argon2 password hashing
- Uvicorn

## Features
- Create a user
- Retrieve all users with pagination and search
- Retrieve a user by ID
- Update user details
- Update user status
- Delete a user
- Validate input and prevent duplicate email addresses
- Store passwords as secure hashes

## Project Setup
1. Install Python and MySQL.
2. Create and activate a Python virtual environment.
3. Install the project dependencies.
4. Configure the MySQL database connection in `database.py`.
5. Run the application:

`python -m uvicorn main:app --reload`

## API Documentation
Once the server is running, open:

`http://127.0.0.1:8000/docs`

## Database
Database: `user_management`

Table: `users`

## Testing
The APIs were tested using Swagger UI. The Postman collection contains the API requests and their test cases.