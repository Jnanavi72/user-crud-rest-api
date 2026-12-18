# JWT-Authentication in Python

A User Management REST API built using **Python, FastAPI, MySQL, and PyJWT**, implementing JSON Web Token (JWT) authentication, password hashing, protected endpoints, and role-based access control.

## 🚀 Features

- **JWT Token-Based Authentication** – Secure API access using signed access tokens.
- **User Registration** – Create user accounts with validated details.
- **User Login** – Verify credentials and generate JWT access tokens.
- **Password Hashing** – Hash passwords using `pwdlib` before storing them.
- **Protected Endpoints** – Require valid JWT tokens to access protected APIs.
- **Token Validation** – Handle missing, invalid, and expired tokens.
- **Role-Based Access Control** – Restrict administrative operations to admin users.
- **User Management** – Create, retrieve, update, change status, and delete users.
- **Search and Pagination** – Retrieve users using search and pagination parameters.
- **MySQL Integration** – Store user records in a relational database.
- **Postman Testing** – Test API functionality and authentication behavior.

## 🛠 Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming language |
| FastAPI | REST API framework |
| PyJWT | JWT token generation and verification |
| pwdlib | Secure password hashing and verification |
| MySQL | Relational database |
| SQLAlchemy | Object-relational mapping |
| PyMySQL | MySQL database driver |
| Pydantic | Request validation and response schemas |
| python-dotenv | Environment variable management |
| Uvicorn | ASGI application server |
| Postman | API testing |
| Git and GitHub | Version control and source-code hosting |

## 📁 Project Structure

```text
rest-api-project/
│
├── main.py
├── security.py
├── database.py
├── models.py
├── schemas.py
├── requirements.txt
├── README.md
├── .gitignore
│
└── User Management CRUD API-JWT.postman_collection.json
```

### File Responsibilities

| File | Description |
|---|---|
| `main.py` | Defines API endpoints, login, user operations, and access control dependencies. |
| `security.py` | Creates and verifies JWT tokens and validates bearer-token authentication. |
| `database.py` | Configures the database connection and SQLAlchemy session management. |
| `models.py` | Defines SQLAlchemy database models. |
| `schemas.py` | Defines Pydantic request and response schemas. |
| `requirements.txt` | Lists Python dependencies. |
| `.env` | Stores local configuration and secrets; excluded from Git. |
| `README.md` | Documents the project, setup, APIs, and authentication flow. |
| Postman collection | Contains saved API requests for testing. |

## 🔐 JWT Implementation – Detailed Explanation

### 1. What is JWT?

JWT stands for **JSON Web Token**. It is a compact, signed token used to carry claims between a client and a server.

In this project, JWT allows the API to authenticate users after login without requiring them to send their email and password with every request.

A JWT commonly consists of three parts:

```text
Header.Payload.Signature
```

- **Header:** Contains token metadata, including the signing algorithm.
- **Payload:** Contains claims such as the subject, role, and expiration time.
- **Signature:** Allows the server to verify that the token has not been altered.

A signed JWT is not automatically encrypted. Do not store passwords or other confidential information in its payload.

### 2. Security Module – `security.py`

**Purpose:** Handles token creation, bearer-token verification, and authentication failures.

The module uses PyJWT to encode and decode tokens and uses environment-based configuration for the signing secret and token settings.

#### Main responsibilities

| Responsibility | Description |
|---|---|
| Token generation | Creates a signed JWT after successful login. |
| Token claims | Includes the user identity, role, and expiration information as implemented. |
| Token decoding | Verifies the signature and decodes token claims. |
| Expiration checking | Rejects tokens that have expired. |
| Bearer authentication | Reads the token from the HTTP Authorization header. |
| Error handling | Rejects missing, invalid, or expired tokens with an authentication error. |

#### Token generation

The application calls `create_access_token` after verifying the user's login credentials.

Conceptually, the process is:

1. Obtain the authenticated user's identity.
2. Prepare the required token claims.
3. Set the expiration time.
4. Sign the claims using the configured secret and algorithm.
5. Return the encoded JWT to the client.

Example of the token-generation concept:

```python
import jwt
from datetime import datetime, timedelta, timezone

def create_access_token(data: dict, secret_key: str,
                        algorithm: str, expires_minutes: int):
    payload = data.copy()
    payload["exp"] = (
        datetime.now(timezone.utc)
        + timedelta(minutes=expires_minutes)
    )

    return jwt.encode(
        payload,
        secret_key,
        algorithm=algorithm
    )
```

This is an **illustrative example**, not a replacement for the configuration and function signatures in your existing `security.py`.

#### Token verification

Your application uses `verify_access_token` as a FastAPI dependency for protected endpoints.

Its responsibilities include:

1. Receive the bearer token from the request.
2. Decode the JWT using the configured secret and algorithm.
3. Verify the token signature.
4. Check token expiration.
5. Extract the authenticated user's claims.
6. Reject invalid or expired tokens with HTTP `401 Unauthorized`.

The dependency lets protected endpoints reuse the same authentication logic.

### 3. Login Endpoint – `main.py`

**Endpoint:** `POST /login`

**Purpose:** Authenticates a user and returns an access token when the credentials are valid.

The login process is:

1. Receive the user's email and password.
2. Find the user in the database.
3. Verify the submitted password against the stored password hash.
4. Reject invalid credentials.
5. Check whether the account is active.
6. Generate a JWT access token.
7. Return the token to the client.

The token is subsequently included in the Authorization header when calling protected APIs.

Example request:

```http
POST /login
Content-Type: application/json
```

Example request body:

```json
{
  "email": "user@example.com",
  "password": "your_test_password"
}
```

The exact request and response fields depend on the `LoginRequest` schema and the response returned by your implementation.

### 4. Password Hashing

The project uses `pwdlib` and `PasswordHash.recommended()` to hash passwords.

**Why password hashing is important:**

- Plaintext passwords should not be stored in the database.
- A password hash is used to verify the submitted password.
- The original password should not be returned in API responses.
- Login verification compares the submitted password against the stored hash.

The application hashes a password during user registration and verifies it during login.

Password hashing and JWT authentication are separate security mechanisms: hashing protects stored passwords, while JWT authenticates subsequent API requests.

### 5. Protected Endpoints

Protected endpoints use the shared `verify_access_token` dependency.

Example of the FastAPI dependency pattern:

```python
from fastapi import Depends

# Illustrative pattern
@app.get("/protected")
def protected_endpoint(
    current_user=Depends(verify_access_token)
):
    return {"message": "Authenticated request"}
```

This is a simplified example to explain dependency injection. Keep your existing endpoint implementations unchanged.

The API rejects requests with:

- A missing bearer token.
- An invalid or malformed token.
- An expired token.

Successful authentication establishes the identity and claims used by the endpoint. Authorization checks must additionally verify whether that user is permitted to perform the requested operation.

### 6. Role-Based Access Control

The application restricts selected operations based on the user's role.

| Operation | Access |
|---|---|
| Register a user | Public endpoint |
| Login | Public endpoint |
| Retrieve users | Authenticated user |
| Retrieve a user by ID | Authenticated user |
| Update user details | Authenticated user, subject to implemented authorization rules |
| Change user status | Admin only |
| Delete a user | Admin only |

New registrations are assigned the `user` role by the current implementation. Administrative actions require an appropriately authorized admin account.

Authentication answers **who is making the request**. Authorization answers **whether that user is allowed to perform the operation**.

## 🔄 Complete JWT Authentication Flow

### Step 1: User Registration

```text
Client
  |
  v
POST /users/
  |
  v
Validate request data
  |
  v
Hash password
  |
  v
Save user in MySQL
```

### Step 2: User Login

```text
Client
  |
  v
POST /login
  |
  v
Verify email and password
  |
  v
Check account status
  |
  v
Generate signed JWT
  |
  v
Return access token
```

### Step 3: Access a Protected Endpoint

```text
Client
  |
  | Authorization: Bearer <token>
  v
Protected API endpoint
  |
  v
verify_access_token
  |
  v
Validate signature and expiration
  |
  v
Check authorization if required
  |
  v
Process request
  |
  v
Return response
```

## ⚙️ Configuration

### Environment Variables

The project keeps sensitive configuration outside the Python source code using a local `.env` file.

Example JWT configuration:

```env
SECRET_KEY=replace_with_a_secure_random_secret
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

Use the variable names expected by your existing `security.py`. Configure the MySQL connection using the variables or connection string expected by your `database.py`.

The values above are illustrative; use the algorithm and expiration setting configured in your actual project.

**Security rules:**

- Never upload your real `.env` file.
- Never hardcode your JWT secret or database password in Python files.
- Never publish real login credentials or live access tokens.
- Rotate any secret that has already been exposed.
- Use a strong, randomly generated secret appropriate for your signing algorithm.

## 🚀 Installation and Setup

### Prerequisites

- Python 3.10 or a compatible version for your installed dependencies
- MySQL Server
- Git
- Postman (optional, for API testing)

### 1. Clone the repository

```bash
git clone https://github.com/Jnanavi72/user-crud-rest-api.git
cd user-crud-rest-api
```

### 2. Create a virtual environment

On Windows PowerShell:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

If the project uses a MySQL database, ensure MySQL is installed and running.

### 4. Configure the database

Create or select the MySQL database used by your application. Configure the connection using the environment variable names and connection format expected by `database.py`.

Keep local database credentials in `.env`, and make sure `.env` is excluded by `.gitignore`.

### 5. Configure JWT settings

Create the local `.env` file and add the required JWT settings expected by `security.py`.

Use a secure secret generated for your own environment. Do not copy a real secret into this README.

### 6. Run the application

```bash
python -m uvicorn main:app --reload
```

When the server starts successfully, open:

- **Swagger UI:** http://127.0.0.1:8000/docs
- **ReDoc:** http://127.0.0.1:8000/redoc

## 📡 API Endpoints

| Method | Endpoint | Description | Authentication |
|---|---|---|---|
| POST | `/users/` | Create a user | Public |
| POST | `/login` | Authenticate and obtain a JWT | Public |
| GET | `/users/` | Retrieve users with search and pagination | Required |
| GET | `/users/{user_id}` | Retrieve a user by ID | Required |
| PUT | `/users/{user_id}` | Update user details | Required |
| PATCH | `/users/{user_id}/status` | Change user status | Admin only |
| DELETE | `/users/{user_id}` | Delete a user | Admin only |

### Authorization Header

For protected endpoints, send the token in this format:

```http
Authorization: Bearer <your_access_token>
```

Replace the placeholder with the token returned by the login endpoint. Never put a real token in this README.

### Search and Pagination

The users-list endpoint supports search and pagination parameters as implemented in `main.py`.

For example, if your parameter names are `search`, `skip`, and `limit`, a request can look like:

```http
GET /users/?search=John&skip=0&limit=10
```

Adjust the parameter names and values to match your actual endpoint definition.

## 🧪 Testing with Postman

The repository includes the exported collection:

`User Management CRUD API-JWT.postman_collection.json`

Import this file into Postman to run the saved API requests.

### Recommended test cases

| Test | Expected behavior |
|---|---|
| Register a user with valid data | User is created |
| Register with a duplicate email | Request is rejected |
| Login with valid credentials | Access token is returned |
| Login with invalid credentials | Authentication fails |
| Call a protected endpoint without a token | HTTP 401 |
| Call a protected endpoint with an invalid token | HTTP 401 |
| Call a protected endpoint with an expired token | HTTP 401 |
| Call an admin-only endpoint with a normal user token | HTTP 403 |
| Call an admin-only endpoint with an authorized admin token | Operation is allowed if other requirements are satisfied |

These are the expected behaviors to verify. The actual response should be confirmed by running each test against the application.

## 🔒 Security Considerations

- Passwords are hashed before storage.
- JWTs are signed and expiration is validated.
- Authentication dependencies are reused across protected endpoints.
- Administrative operations perform role checks.
- Secrets and database credentials are stored in local environment configuration.
- API responses should not expose password hashes or other sensitive information.
- A valid JWT does not automatically grant administrator privileges.
- HTTPS should be used when deploying the API beyond a local development environment.
- Authorization rules should ensure users cannot modify or access other users' data without permission.

## 🧠 Key Concepts Learned

### REST API

A REST API exposes resources through HTTP endpoints and methods such as GET, POST, PUT, PATCH, and DELETE.

### FastAPI

FastAPI provides routing, dependency injection, request validation, response handling, and automatically generated API documentation.

### SQLAlchemy

SQLAlchemy provides ORM functionality for working with relational database records through Python models and sessions.

### PyJWT

PyJWT provides functions to encode and decode JWTs and validate their signatures and registered claims, including expiration.

### Authentication vs. Authorization

Authentication verifies the caller's identity. Authorization checks the permissions associated with that identity.

### Password Hashing

Password hashing stores a one-way password representation rather than the original password.

### Postman

Postman makes it possible to send HTTP requests, inspect responses, test authentication behavior, and save reusable API requests in a collection.
