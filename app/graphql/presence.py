import json
import strawberry
import asyncio
from strawberry.types import Info
from sqlalchemy import select
from typing import AsyncGenerator
from app.models.user import User
from app.core.security import decode_access_token
from app.core.redis import redis
from app.graphql.types import UserType

@strawberry.type
class PresenceQuery:
    @strawberry.field
    async def online_users(self, info: Info) -> list[UserType]:
        db = info.context["db"]
        result = await db.execute(select(User).where(User.is_online == True))
        users = result.scalars().all()
        return [
            UserType(id=u.id, username=u.username, email=u.email, is_online=u.is_online)
            for u in users
        ]

@strawberry.type
class PresenceMutation:
    @strawberry.mutation
    async def set_online(self, info: Info, token: str) -> UserType:
        db = info.context["db"]
        payload = decode_access_token(token)
        if not payload:
            raise Exception("Invalid token")
        user_id = int(payload["sub"])
        result = await db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()
        if not user:
            raise Exception("User not found")
        user.is_online = True
        await db.commit()
        await db.refresh(user)
        await redis.publish("presence", json.dumps({
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "is_online": True
        }))
        return UserType(id=user.id, username=user.username, email=user.email, is_online=user.is_online)

    @strawberry.mutation
    async def set_offline(self, info: Info, token: str) -> UserType:
        db = info.context["db"]
        payload = decode_access_token(token)
        if not payload:
            raise Exception("Invalid token")
        user_id = int(payload["sub"])
        result = await db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()
        if not user:
            raise Exception("User not found")
        user.is_online = False
        await db.commit()
        await db.refresh(user)
        await redis.publish("presence", json.dumps({
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "is_online": False
        }))
        return UserType(id=user.id, username=user.username, email=user.email, is_online=user.is_online)

@strawberry.type
class PresenceSubscription:
    @strawberry.subscription
    async def presence_subscription(self) -> AsyncGenerator[UserType, None]:
        pubsub = redis.pubsub()
        await pubsub.subscribe("presence")
        try:
            async for message in pubsub.listen():
                if message["type"] == "message":
                    data = json.loads(message["data"])
                    yield UserType(
                        id=data["id"],
                        username=data["username"],
                        email=data["email"],
                        is_online=data["is_online"]
                    )
        finally:
            await pubsub.unsubscribe("presence")