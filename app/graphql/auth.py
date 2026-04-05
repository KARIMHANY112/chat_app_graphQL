import strawberry
from sqlalchemy import select
from strawberry.types import Info
from app.models.user import User
from app.core.security import hash_password, verify_password, create_access_token
from app.graphql.types import AuthPayload, UserType


@strawberry.type
class AuthMutation:

    @strawberry.mutation
    async def register(self, info: Info, username: str, email: str, password: str) -> AuthPayload:
        db = info.context["db"]
        user = User(username=username, email=email, hashed_password=hash_password(password))
        db.add(user)
        await db.commit()
        await db.refresh(user)
        token = create_access_token({"sub": str(user.id)})
        return AuthPayload(
            access_token=token,
            user=UserType(id=user.id, username=user.username, email=user.email, is_online=user.is_online)
        )

    @strawberry.mutation
    async def login(self, info: Info, email: str, password: str) -> AuthPayload:
        db = info.context["db"]
        result = await db.execute(select(User).where(User.email == email))
        user = result.scalar_one_or_none()
        if not user or not verify_password(password, user.hashed_password):
            raise Exception("Invalid credentials")
        token = create_access_token({"sub": str(user.id)})
        return AuthPayload(
            access_token=token,
            user=UserType(id=user.id, username=user.username, email=user.email, is_online=user.is_online)
        )
