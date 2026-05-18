import strawberry
from typing import Optional


@strawberry.type
class UserType:
    id: int
    username: str
    email: str
    is_online: bool


@strawberry.type
class RoomType:
    id: int
    name: str
    created_by: int


@strawberry.type
class MessageType:
    id: int
    content: str
    user_id: int
    room_id: int
    username: str
    created_at: str


@strawberry.type
class AuthPayload:
    access_token: str
    user: UserType