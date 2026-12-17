
import traceback

from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pwdlib import PasswordHash

from database import get_db
from models import User
from schemas import UserCreate, UserResponse, UserUpdate, UserStatusUpdate
app = FastAPI()

password_hasher = PasswordHash.recommended()


@app.get("/")
def home():
    return {"message": "My first REST API is working!"}


# CREATE USER
@app.post("/users/", status_code=status.HTTP_201_CREATED)
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    try:
        existing_user = db.query(User).filter(
            User.email == user.email
        ).first()

        if existing_user:
            raise HTTPException(
                status_code=400,
                detail="Email already registered"
            )

        hashed_password = password_hasher.hash(user.password)

        new_user = User(
            first_name=user.first_name,
            last_name=user.last_name,
            email=str(user.email),
            age=user.age,
            phone_number=user.phone_number,
            password_hash=hashed_password,
            role=user.role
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
            status_code=500,
            detail="Unable to create user"
        )

# GET ALL USERS WITH PAGINATION AND SEARCH
@app.get("/users/")
def get_users(
    skip: int = 0,
    limit: int = 10,
    search: str = "",
    db: Session = Depends(get_db)
):
    query = db.query(User)

    # Search by first name, last name, or email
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

# GET USER BY ID
@app.get("/users/{user_id}")
def get_user_by_id(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()

    if user is None:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    return {
        "success": True,
        "message": "User retrieved successfully",
        "data": UserResponse.model_validate(user).model_dump(mode="json")
    }

# UPDATE USER
@app.put("/users/{user_id}")
def update_user(
    user_id: int,
    user_data: UserUpdate,
    db: Session = Depends(get_db)
):
    try:
        user = db.query(User).filter(User.id == user_id).first()

        if user is None:
            raise HTTPException(
                status_code=404,
                detail="User not found"
            )

        existing_user = db.query(User).filter(
            User.email == str(user_data.email),
            User.id != user_id
        ).first()

        if existing_user:
            raise HTTPException(
                status_code=400,
                detail="Email already registered"
            )

        user.first_name = user_data.first_name
        user.last_name = user_data.last_name
        user.email = str(user_data.email)
        user.age = user_data.age
        user.phone_number = user_data.phone_number
        user.role = user_data.role

        db.commit()
        db.refresh(user)

        return {
            "success": True,
            "message": "User updated successfully",
            "data": UserResponse.model_validate(user).model_dump(mode="json")
        }

    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        traceback.print_exc()
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
 # UPDATE USER STATUS
@app.patch("/users/{user_id}/status")
def update_user_status(
    user_id: int,
    status_data: UserStatusUpdate,
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.id == user_id).first()

    if user is None:
        raise HTTPException(
            status_code=404,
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

# DELETE USER
@app.delete("/users/{user_id}")
def delete_user(
    user_id: int,
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.id == user_id).first()

    if user is None:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    db.delete(user)
    db.commit()

    return {
        "success": True,
        "message": "User deleted successfully"
    }