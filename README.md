# FastAPI Media API

A small social-style media app built with `FastAPI` for the backend and `Streamlit` for the frontend. Users can sign up, sign in, upload images or videos, view their feed, and delete their own posts.

## Stack

- `FastAPI` for the API
- `Streamlit` for the frontend UI
- `PostgreSQL` for persistence
- `SQLAlchemy` + `Alembic` for database access and migrations
- `ImageKit` for media storage
- `uv` for dependency and runtime management

## Features

- User signup and signin with JWT auth
- Upload image and video posts
- Personal feed for the signed-in user
- Delete your own posts
- Simple Streamlit frontend for auth, upload, and feed browsing

## Project Structure

```text
.
├── app/                  # FastAPI routes, auth, dependencies, upload logic
├── database/             # DB engine, ORM models, schemas
├── frontend/             # Streamlit frontend
├── models/               # Pydantic models
├── alembic/              # Database migrations
├── main.py               # Backend entrypoint
└── pyproject.toml
```

## Prerequisites

- Python `3.14+`
- `uv`
- PostgreSQL running locally
- An ImageKit account with API credentials

## Configuration

Create a `.env` file in the project root with:

```env
IMAGEKIT_PRIVATE_KEY=your_imagekit_private_key
IMAGEKIT_PUBLIC_KEY=your_imagekit_public_key
IMAGEKIT_URL=your_imagekit_url
IMAGEKIT_URL_ENDPOINT=your_imagekit_url_endpoint
DB_URL=postgresql+asyncpg://postgres:password@localhost:5432/media_api
BACKEND_BASE_URL=http://localhost:6969
```

Make sure a PostgreSQL database named `media_api` exists, or update `DB_URL` to match your local setup.

## Installation

```bash
uv sync
```

## Database Setup

Run migrations before starting the app:

```bash
uv run alembic upgrade head
```

## Running The Project

Backend:

```bash
uv run main.py
```

Frontend:

```bash
uv run streamlit run frontend/frontend.py
```

Backend runs on `http://localhost:6969`.

## Main API Endpoints

- `POST /auth/signup` - create a user
- `POST /auth/signin` - login and receive a JWT
- `GET /user/me` - get the current authenticated user
- `POST /upload` - upload a media post
- `GET /feed` - fetch the authenticated user's feed
- `DELETE /post/{post_id}` - delete one of the user's posts

## Notes

- The frontend currently points to `http://localhost:6969` for backend requests.
- Uploaded files are stored through ImageKit.
- Authentication uses bearer tokens.

## Possible Improvements

- Move secrets and database URL fully into environment variables
- Add validation and better error handling
- Add tests for auth, uploads, and feed behavior
- Support global feed, likes, comments, and profiles
