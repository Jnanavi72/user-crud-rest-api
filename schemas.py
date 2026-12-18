from pydantic import BaseModel, EmailStr, Field
from typing import Literal
from datetime import datetime


class UserCreate(BaseModel):
    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    age: int = Field(ge=0, le=150)
    phone_number: str | None = None
    password: str = Field(min_length=8, max_length=128)
    role: Literal["user", "admin"] = "user"


class UserUpdate(BaseModel):
    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    age: int = Field(ge=0, le=150)
    phone_number: str | None = None
    role: Literal["user", "admin"] = "user"


class UserStatusUpdate(BaseModel):
    status: Literal["active", "inactive"]


class UserResponse(BaseModel):
    id: int
    first_name: str
    last_name: str
    email: EmailStr
    age: int
    phone_number: str | None
    role: str
    status: str
    created_at: datetime | None = None
    updated_at: datetime | None = None

    model_config = {"from_attributes": True}

class LoginRequest(BaseModel):
    email: EmailStr
    password: str
    