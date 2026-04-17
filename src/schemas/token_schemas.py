from pydantic import BaseModel, EmailStr
from typing import Optional


class TokenSchema(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str


class AuthSchema(BaseModel):
    email: EmailStr
    password: str

class SignUpSchema(BaseModel):
    email: EmailStr
    password: str


class RefreshTokenSchema(BaseModel):
    refresh_token: str


class SignUpResponseSchema(BaseModel):
    id: int
    email: str
    access_token: str
    refresh_token: str
    token_type: str
