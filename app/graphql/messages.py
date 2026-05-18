import strawberry
from strawberry.types import Info
from sqlalchemy import select
from app.models.message import Message
from app.models.user import User
from app.core.security import decode_access_token
from app.graphql.types import MessageType
import json
from app.core.redis import redis
from typing import AsyncGenerator


@strawberry.type
class MessageQuery:
    @strawberry.field
    async def messages(self, info: Info, room_id: int) -> list[MessageType]:
        db = info.context["db"]
        result = await db.execute(
            select(Message, User.username)
            .join(User, Message.user_id == User.id)
            .where(Message.room_id == room_id)
            .order_by(Message.created_at)
        )
        rows = result.all()
        return [
            MessageType(
                id=msg.id,
                content=msg.content,
                user_id=msg.user_id,
                room_id=msg.room_id,
                username=username,
                created_at=msg.created_at.isoformat() if msg.created_at else "",
            )
            for msg, username in rows
        ]


@strawberry.type
class MessageMutation:
    @strawberry.mutation
    async def send_message(self, info: Info, content: str, room_id: int, token: str) -> MessageType:
        db = info.context["db"]
        payload = decode_access_token(token)
        if not payload:
            raise Exception("Invalid token")
        user_id = int(payload["sub"])

        user_result = await db.execute(select(User).where(User.id == user_id))
        user = user_result.scalar_one_or_none()
        if not user:
            raise Exception("User not found")

        message = Message(content=content, room_id=room_id, user_id=user_id)
        db.add(message)
        await db.commit()
        await db.refresh(message)

        created_at_str = message.created_at.isoformat() if message.created_at else ""

        await redis.publish(f"room:{room_id}", json.dumps({
            "id": message.id,
            "content": message.content,
            "user_id": message.user_id,
            "room_id": message.room_id,
            "username": user.username,
            "created_at": created_at_str,
        }))
        return MessageType(
            id=message.id,
            content=message.content,
            user_id=message.user_id,
            room_id=message.room_id,
            username=user.username,
            created_at=created_at_str,
        )


@strawberry.type
class MessageSubscription:
    @strawberry.subscription
    async def message_subscription(self, room_id: int) -> AsyncGenerator[MessageType, None]:
        pubsub = redis.pubsub()
        await pubsub.subscribe(f"room:{room_id}")
        try:
            async for message in pubsub.listen():
                if message["type"] == "message":
                    data = json.loads(message["data"])
                    yield MessageType(
                        id=data["id"],
                        content=data["content"],
                        user_id=data["user_id"],
                        room_id=data["room_id"],
                        username=data.get("username", "Unknown"),
                        created_at=data.get("created_at", ""),
                    )
        finally:
            await pubsub.unsubscribe(f"room:{room_id}")
