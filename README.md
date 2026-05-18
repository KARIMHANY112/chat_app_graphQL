# Chat App GraphQL

A real-time chat API built with FastAPI, Strawberry GraphQL, PostgreSQL, and Redis. Supports JWT authentication, chat rooms, message history, and live subscriptions over WebSocket.

## Features

- **GraphQL API** — queries, mutations, and subscriptions via Strawberry + FastAPI
- **Real-time messaging** — WebSocket subscriptions powered by Redis Pub/Sub; messages are delivered instantly to all room subscribers
- **Authentication** — JWT-based register/login; tokens are verified on every mutation that writes data
- **Chat rooms** — create rooms and join existing ones
- **Presence** — track online/offline status per user with live subscription updates
- **Async throughout** — SQLAlchemy async + asyncpg driver; fully non-blocking

## Tech Stack

| Layer | Technology |
|---|---|
| API | FastAPI + Strawberry GraphQL |
| Database | PostgreSQL 16 (async via asyncpg) |
| Cache / Pub-Sub | Redis 7 |
| Auth | JWT (python-jose) + bcrypt (passlib) |
| Migrations | Alembic |
| Container | Docker + Docker Compose |
| CI/CD | GitHub Actions → Docker Hub → Kubernetes |

## GraphQL Schema

### Queries
| Query | Description |
|---|---|
| `rooms` | List all chat rooms |
| `messages(roomId)` | Message history for a room |
| `onlineUsers` | Currently online users |

### Mutations
| Mutation | Description |
|---|---|
| `register(username, email, password)` | Create account, returns JWT |
| `login(email, password)` | Sign in, returns JWT |
| `createRoom(name, token)` | Create a new room |
| `joinRoom(roomId, token)` | Join an existing room |
| `sendMessage(content, roomId, token)` | Send a message |
| `setOnline(userId, token)` | Mark user as online |
| `setOffline(userId, token)` | Mark user as offline |

### Subscriptions
| Subscription | Description |
|---|---|
| `messageSubscription(roomId)` | Live messages in a room |
| `presenceSubscription` | Live online/offline presence updates |

## Setup

### Prerequisites

- Docker & Docker Compose
- Python 3.12+ (for local dev without Docker)

### With Docker

```bash
git clone https://github.com/KARIMHANY112/chat_app_graphQL.git
cd chat_app_graphQL
cp .env.example .env   # fill in your values
docker-compose up --build
```

The API will be available at `http://localhost:8000/graphql`.

### Local Development

```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env      # fill in your values

# Start PostgreSQL and Redis (or use docker-compose for just the services)
docker-compose up postgres redis -d

# Run migrations
alembic upgrade head

# Start the app
uvicorn app.main:app --reload
```

### Environment Variables

```env
POSTGRES_USER=chat_user
POSTGRES_PASSWORD=chat_password
POSTGRES_DB=chat_db
DATABASE_URL=postgresql+asyncpg://chat_user:chat_password@localhost:5433/chat_db
REDIS_URL=redis://localhost:6379
SECRET_KEY=your_secret_key
```

## Project Structure

```
chat_app_graphQL/
├── app/
│   ├── core/
│   │   ├── redis.py        # Redis client
│   │   └── security.py     # JWT + password hashing
│   ├── graphql/
│   │   ├── schema.py       # Strawberry schema root
│   │   ├── auth.py         # Register / login mutations
│   │   ├── rooms.py        # Room queries & mutations
│   │   ├── messages.py     # Message queries, mutations & subscription
│   │   ├── presence.py     # Presence queries, mutations & subscription
│   │   └── types.py        # Strawberry types
│   ├── models/             # SQLAlchemy ORM models
│   ├── config.py
│   ├── database.py
│   └── main.py
├── alembic/                # Database migrations
├── k8s/                    # Kubernetes manifests
├── .github/workflows/      # CI/CD pipeline
├── docker-compose.yml
├── Dockerfile
└── requirements.txt
```

## Deployment

The project ships with a GitHub Actions workflow (`.github/workflows/deploy.yml`) that builds and pushes a Docker image to Docker Hub and deploys to Kubernetes on every push to `main`.

Kubernetes manifests are in `k8s/` and include: Namespace, app Deployment + Service, PostgreSQL StatefulSet, and Redis Deployment.
