import strawberry
from app.graphql.auth import AuthMutation
from app.graphql.rooms import RoomQuery, RoomMutation
from app.graphql.messages import MessageQuery, MessageMutation, MessageSubscription
from app.graphql.presence import PresenceQuery, PresenceMutation, PresenceSubscription

@strawberry.type
class Query(RoomQuery, MessageQuery, PresenceQuery):
    @strawberry.field
    def hello(self) -> str:
        return "Hello!"

@strawberry.type
class Mutation(AuthMutation, RoomMutation, MessageMutation, PresenceMutation):
    pass

@strawberry.type
class Subscription(MessageSubscription, PresenceSubscription):
    pass

schema = strawberry.Schema(query=Query, mutation=Mutation, subscription=Subscription)