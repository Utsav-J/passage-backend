# BookMate Backend

Backend API for BookMate - A social e-book reading platform built with FastAPI.

## Features

- **Authentication**: JWT-based authentication with user registration and login
- **Books Management**: Users can add, view, and delete their books
- **Mates System**: Friend requests and acceptance system
- **Snippet Sharing**: Share text snippets from books with mates
- **User Search**: Search for users by username or email

## Tech Stack

- **Framework**: FastAPI
- **Database**: SQLite (for MVP)
- **ORM**: SQLAlchemy
- **Migrations**: Alembic
- **Authentication**: JWT (PyJWT)
- **Password Hashing**: bcrypt

## Setup

1. **Install dependencies**:
```bash
pip install -e .
```

Or if using uv:
```bash
uv sync
```

2. **Initialize Alembic** (if not already done):
```bash
alembic init alembic
```

3. **Create initial migration**:
```bash
alembic revision --autogenerate -m "initial schema"
```

4. **Apply migrations**:
```bash
alembic upgrade head
```

5. **Run the server**:
```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

### Expose Locally via ngrok

1. Install ngrok dependency (already listed in `pyproject.toml`)
2. Set your auth token (optional but recommended):
   ```bash
   setx NGROK_AUTHTOKEN "<your-token>"
   ```
   _(Use `export` on macOS/Linux)_
3. Start the backend with tunnelling:
   ```bash
   uv run python scripts/run_with_ngrok.py
   ```
   The script prints a public HTTPS URL that forwards to your local FastAPI server.

## API Documentation

Once the server is running, you can access:
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

## API Endpoints

### Authentication
- `POST /auth/register` - Register a new user
- `POST /auth/login` - Login and get access token
- `GET /auth/me` - Get current user profile (requires authentication)

### Users
- `GET /users/search?query=xyz` - Search users by username or email (requires authentication)

### Books
- `GET /books/my` - Get all books for current user (requires authentication)
- `POST /books/add` - Add a new book (requires authentication)
- `DELETE /books/{book_id}` - Delete a book (requires authentication)

### Mates
- `GET /mates` - Get all accepted mates (requires authentication)
- `GET /mates/requests` - Get all incoming pending mate requests (requires authentication)
- `POST /mates/add/{username}` - Send a mate request (requires authentication)
- `POST /mates/accept/{username}` - Accept a mate request (requires authentication)
- `POST /mates/reject/{username}` - Reject a pending mate request (requires authentication)
- `DELETE /mates/remove/{username}` - Remove a mate (requires authentication)

### Snippets
- `POST /snippets/send` - Send a snippet to a mate (requires authentication)
- `GET /snippets/received` - Get all received snippets (requires authentication)
- `GET /snippets/sent` - Get all sent snippets (requires authentication)
- `DELETE /snippets/{snippet_id}` - Delete a snippet (requires authentication)

## Authentication

All protected endpoints require a JWT token in the Authorization header:
```
Authorization: Bearer <access_token>
```

Access tokens do not expire automatically; users remain signed in until they choose to log out (e.g., by clearing the stored token on the client).

User-facing responses (e.g., `/auth/register`, `/auth/me`) include an optional `profile_image_url` string that should contain one of the frontend’s predefined avatar keys.

## Database

The SQLite database is stored at `app/data/bookmate.db`. The database is automatically created when you run the application for the first time.

## Project Structure

```
bookmate-backend/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI app entry point
│   ├── database.py          # Database engine and session
│   ├── models.py            # SQLAlchemy models
│   ├── schemas.py           # Pydantic schemas
│   ├── crud.py              # Database CRUD operations
│   ├── config.py            # Configuration
│   ├── routers/
│   │   ├── __init__.py
│   │   ├── auth.py          # Authentication routes
│   │   ├── users.py         # User routes
│   │   ├── books.py         # Book routes
│   │   ├── mates.py         # Mate routes
│   │   └── snippets.py      # Snippet routes
│   └── utils/
│       ├── __init__.py
│       └── auth_utils.py    # JWT and password utilities
├── alembic/                 # Database migrations
├── alembic.ini              # Alembic configuration
├── pyproject.toml           # Project dependencies
└── README.md
```

## Development

To run in development mode with auto-reload:
```bash
uvicorn app.main:app --reload
```

## Notes

- The backend is configured to run on `localhost:8000` for MVP testing
- CORS is enabled for all origins (change in production)
- JWT secret key is set to a default value (change in production via environment variable)

