import strawberry
from strawberry.types import Info
from sqlalchemy import select
from app.models.message import Message
from app.core.security import decode_access_token
from app.graphql.types import MessageType
import json
from app.core.redis import redis
import asyncio
from typing import AsyncGenerator

@strawberry.type
class MessageQuery:
    @strawberry.field
    async def messages(self, info: Info, room_id: int) -> list[MessageType]:
        db = info.context["db"]
        result = await db.execute(select(Message).where(Message.room_id == room_id))
        messages = result.scalars().all()
        return [
            MessageType(
                id=message.id,
                content=message.content,
                user_id=message.user_id,
                room_id=message.room_id
            )
            for message in messages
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
        message = Message(content=content, room_id=room_id, user_id=user_id)
        db.add(message)
        await db.commit()
        await db.refresh(message)
        await redis.publish(f"room:{room_id}", json.dumps({
              "id": message.id,
              "content": message.content,
              "user_id": message.user_id,
              "room_id": message.room_id
               }))
        return MessageType(
            id=message.id,
            content=message.content,
            user_id=message.user_id,
            room_id=message.room_id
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
                        room_id=data["room_id"]
                    )
        finally:
            await pubsub.unsubscribe(f"room:{room_id}")        