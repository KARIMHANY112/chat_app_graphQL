import strawberry
from strawberry.types import Info
from sqlalchemy import select
from app.models.room import Room
from app.core.security import decode_access_token
from app.graphql.types import RoomType

@strawberry.type
class RoomQuery:
    @strawberry.field
    async def rooms(self, info: Info) -> list[RoomType]:
        db = info.context["db"]
        result = await db.execute(select(Room))
        rooms = result.scalars().all()
        return [
            RoomType(id=room.id, name=room.name, created_by=room.created_by)
            for room in rooms
        ]

@strawberry.type
class RoomMutation:
    @strawberry.mutation
    async def create_room(self, info: Info, name: str, token: str) -> RoomType:
        db = info.context["db"]
        payload = decode_access_token(token)
        if not payload:
            raise Exception("Invalid token")
        user_id = int(payload["sub"])
        room = Room(name=name, created_by=user_id)
        db.add(room)
        await db.commit()
        await db.refresh(room)
        return RoomType(id=room.id, name=room.name, created_by=room.created_by)

    @strawberry.mutation
    async def join_room(self, info: Info, room_id: int, token: str) -> RoomType:
        db = info.context["db"]
        payload = decode_access_token(token)
        if not payload:
            raise Exception("Invalid token")
        result = await db.execute(select(Room).where(Room.id == room_id))
        room = result.scalar_one_or_none()
        if not room:
            raise Exception("Room not found")
        return RoomType(id=room.id, name=room.name, created_by=room.created_by)