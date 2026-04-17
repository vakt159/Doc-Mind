from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from src.auth.security import get_password_hash
from src.exceptions.user_exceptions import UserNotFoundException
from src.models.user import User


async def check_if_user_registered(db: AsyncSession, email: str):
    try:
        result = await db.execute(select(User).where(User.email == email))
        existing_user = result.scalar_one_or_none()
        if existing_user:
            raise UserNotFoundException("Email already registered")
        return False
    except SQLAlchemyError:
        await db.rollback()
        raise

async def create_user(db:AsyncSession, password:str, email:str):
    hashed_password = get_password_hash(password)
    new_user = User(
        email=email,
        hashed_password=hashed_password,
    )
    try:
      db.add(new_user)
      await db.commit()
      await db.refresh(new_user)
      return new_user
    except SQLAlchemyError:
        await db.rollback()
        raise


async def get_user_by_email(db:AsyncSession, email:str):
    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()
    if user is None:
        raise UserNotFoundException("User with such email doesn't exist")
    return user