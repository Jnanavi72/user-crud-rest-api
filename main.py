

import traceback

from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pwdlib import PasswordHash

from database import get_db
from models import User
from schemas import (
    UserCreate,
    UserResponse,
    UserUpdate,
    UserStatusUpdate,
    LoginRequest,
)
from security import create_access_token, verify_access_token

app = FastAPI(title="User Management API with JWT Authentication")

password_hasher = PasswordHash.recommended()


# GET CURRENT USER FROM DATABASE
def get_current_user(
    token_data: dict = Depends(verify_access_token),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(
        User.id == token_data["user_id"]
    ).first()

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User account not found"
        )

    if user.status != "active":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive"
        )

    return {
        "user_id": user.id,
        "role": user.role
    }


# ADMIN PERMISSION CHECK
def require_admin(
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )

    return current_user


@app.get("/")
def home():
    return {"message": "My first REST API is working!"}


# LOGIN WITH JWT
@app.post("/login")
def login(
    credentials: LoginRequest,
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(
        User.email == str(credentials.email)
    ).first()

    if user is None or not user.password_hash:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    if not password_hasher.verify(
        credentials.password,
        user.password_hash
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    if user.status != "active":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive"
        )

    token = create_access_token(
        user_id=user.id,
        role=user.role
    )

    return {
        "access_token": token,
        "token_type": "bearer"
    }


# CREATE USER - PUBLIC REGISTRATION
@app.post("/users/", status_code=status.HTTP_201_CREATED)
def create_user(
    user: UserCreate,
    db: Session = Depends(get_db)
):
    try:
        existing_user = db.query(User).filter(
            User.email == str(user.email)
        ).first()

        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )

        hashed_password = password_hasher.hash(user.password)

        # Public registration always creates a normal user.
        new_user = User(
            first_name=user.first_name,
            last_name=user.last_name,
            email=str(user.email),
            age=user.age,
            phone_number=user.phone_number,
            password_hash=hashed_password,
            role="user",
            status="active"
        )

        db.add(new_user)
        db.commit()
        db.refresh(new_user)

        safe_user = UserResponse.model_validate(new_user)

        return {
            "success": True,
            "message": "User created successfully",
            "data": safe_user.model_dump(mode="json")
        }

    except HTTPException:
        raise

    except Exception:
        db.rollback()
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to create user"
        )


# GET ALL USERS - ADMIN ONLY
@app.get("/users/")
def get_users(
    skip: int = 0,
    limit: int = 10,
    search: str = "",
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_admin)
):
    if skip < 0 or limit < 1 or limit > 100:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="skip must be >= 0 and limit must be between 1 and 100"
        )

    query = db.query(User)

    if search:
        query = query.filter(
            (User.first_name.ilike(f"%{search}%")) |
            (User.last_name.ilike(f"%{search}%")) |
            (User.email.ilike(f"%{search}%"))
        )

    total = query.count()
    users = query.offset(skip).limit(limit).all()

    return {
        "success": True,
        "message": "Users retrieved successfully",
        "total": total,
        "skip": skip,
        "limit": limit,
        "data": [
            UserResponse.model_validate(user).model_dump(mode="json")
            for user in users
        ]
    }


# GET USER BY ID - OWN PROFILE OR ADMIN
@app.get("/users/{user_id}")
def get_user_by_id(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    if (
        current_user["role"] != "admin"
        and current_user["user_id"] != user_id
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only view your own profile"
        )

    user = db.query(User).filter(User.id == user_id).first()

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    return {
        "success": True,
        "message": "User retrieved successfully",
        "data": UserResponse.model_validate(user).model_dump(mode="json")
    }


# UPDATE USER - OWN PROFILE OR ADMIN
@app.put("/users/{user_id}")
def update_user(
    user_id: int,
    user_data: UserUpdate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    try:
        if (
            current_user["role"] != "admin"
            and current_user["user_id"] != user_id
        ):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only update your own profile"
            )

        user = db.query(User).filter(User.id == user_id).first()

        if user is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )

        existing_user = db.query(User).filter(
            User.email == str(user_data.email),
            User.id != user_id
        ).first()

        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )

        user.first_name = user_data.first_name
        user.last_name = user_data.last_name
        user.email = str(user_data.email)
        user.age = user_data.age
        user.phone_number = user_data.phone_number

        # Only an admin can change a role.
        requested_role = getattr(user_data, "role", None)

        if current_user["role"] == "admin" and requested_role is not None:
            if requested_role not in ("user", "admin"):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Role must be user or admin"
                )

            user.role = requested_role

        db.commit()
        db.refresh(user)

        return {
            "success": True,
            "message": "User updated successfully",
            "data": UserResponse.model_validate(user).model_dump(mode="json")
        }

    except HTTPException:
        raise

    except Exception:
        db.rollback()
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to update user"
        )


# UPDATE USER STATUS - ADMIN ONLY
@app.patch("/users/{user_id}/status")
def update_user_status(
    user_id: int,
    status_data: UserStatusUpdate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_admin)
):
    user = db.query(User).filter(User.id == user_id).first()

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    user.status = status_data.status
    db.commit()
    db.refresh(user)

    return {
        "success": True,
        "message": "User status updated successfully",
        "data": UserResponse.model_validate(user).model_dump(mode="json")
    }

# DELETE USER - ADMIN ONLY
@app.delete("/users/{user_id}")
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_admin)
):
    user = db.query(User).filter(User.id == user_id).first()

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    db.delete(user)
    db.commit()

    return {
        "success": True,
        "message": "User deleted successfully"
    }
