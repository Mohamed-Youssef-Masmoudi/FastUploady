# FastUploady

An asynchronous file-upload backend built with **FastAPI**, **PostgreSQL**, **Redis** and **RustFS** (S3-compatible object storage).

## Features

- Registration, login and logout with JWT access and refresh tokens
- Refresh-token rotation and token blacklisting in Redis
- Password hashing with bcrypt
- Each user can only access their own files
- File type detection from the file content (`python-magic`)
- Presigned URLs for large video uploads and for downloads

## Architecture

```mermaid
flowchart LR
    Client --> API[FastAPI]
    API --> DB[(PostgreSQL)]
    API --> Redis[(Redis)]
    API --> S3[(RustFS)]
    Client -. presigned URL .-> S3
```

## Project structure

```text
FastUploady/
├── AUTH/              # JWT creation, validation and blacklist
├── Users/             # User model, repository, service and routes
├── Media/             # File model, repository, service and routes
├── Redis/             # Connection and cache service
├── RustFs/            # S3 storage client
├── DatabaseConfig.py
├── dependencies.py
└── main.py
```

## Getting started

You need Python 3.12+, PostgreSQL, Redis, RustFS and the `libmagic` system library.

```bash
git clone https://github.com/Mohamed-Youssef-Masmoudi/FastUploady.git
python -m venv .venv
source .venv/bin/activate
pip install fastapi "uvicorn[standard]" python-multipart "sqlalchemy[asyncio]" asyncpg \
    pydantic-settings "pydantic[email]" redis pyjwt bcrypt boto3 python-magic python-dotenv
```

Create `FastUploady/.env`:

```env
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/MediaUpload

CORS_ORIGINS=["http://localhost:3000"]
CORS_ORIGINS_REGEX=[]
CORS_HEADERS=["Authorization","Content-Type"]

JWT_ACCESS=replace-with-a-long-random-secret
JWT_REFRESH=replace-with-another-long-random-secret

REDIS_URL_CACHE=redis://localhost:6379/0
REDIS_URL_TASK=redis://localhost:6379/1
REDIS_URL_RATELIMIT=redis://localhost:6379/2

RUST_URL=http://localhost:9000
RUST_ACCESS_KEY=your-access-key
RUST_SECRET_KEY=your-secret-key
RUST_BUCKET_NAME=media
```

Run the app from the folder that **contains** `FastUploady`:

```bash
uvicorn FastUploady.main:app --reload --env-file FastUploady/.env
```

API documentation: <http://localhost:8000/docs>

## API endpoints

| Method | Endpoint | Description | Auth |
|---|---|---|---|
| POST | `/api/users/register` | Create an account | No |
| POST | `/api/users/login` | Get access and refresh tokens | No |
| POST | `/api/users/refresh` | Get a new pair of tokens | Refresh token |
| GET | `/api/users/me` | Get the current user | Yes |
| POST | `/api/users/logout` | Revoke both tokens | Yes |
| POST | `/api/media/uploadSmall` | Upload a file through the server | Yes |
| POST | `/api/media/builtUrl` | Get an upload URL for a large video | Yes |
| POST | `/api/media/uploadLargeUrl?key=` | Confirm a large upload | Yes |
| GET | `/api/media` | List your files | Yes |
| GET | `/api/media/getfile?key=` | Get a download URL | Yes |
| DELETE | `/api/media?key=` | Delete a file | Yes |

## Upload limits

| Upload | Types | Maximum size |
|---|---|---|
| Through the server | PNG, JPEG, PDF, MP4 | 500 MB |
| Presigned URL | MP4 | 2000 MB |

## Roadmap

- Send only file metadata to `/api/media/builtUrl` (it currently receives the whole file)
- Add `requirements.txt`, Docker Compose and tests
- Add rate limiting
- Build a Next.js frontend
