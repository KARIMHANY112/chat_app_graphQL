from fastapi import FastAPI, Depends
from strawberry.fastapi import GraphQLRouter
from strawberry.subscriptions import GRAPHQL_TRANSPORT_WS_PROTOCOL, GRAPHQL_WS_PROTOCOL
from sqlalchemy.ext.asyncio import AsyncSession
from app.graphql.schema import schema
from app.database import get_db


async def get_context(db: AsyncSession = Depends(get_db)):
    return {"db": db}


app = FastAPI(title="Chat API")

graphql_app = GraphQLRouter(
    schema,
    context_getter=get_context,
    subscription_protocols=[GRAPHQL_TRANSPORT_WS_PROTOCOL, GRAPHQL_WS_PROTOCOL]
)

app.include_router(graphql_app, prefix="/graphql", tags=["graphql"])
