from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import engine, Base
from routers import auth, users, books, mates, snippets

# Create database tables
Base.metadata.create_all(bind=engine)

# Create FastAPI app
app = FastAPI(
    title="BookMate API",
    description="Backend API for BookMate - A social e-book reading platform",
    version="1.0.0"
)

# CORS middleware for Flutter frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(books.router)
app.include_router(mates.router)
app.include_router(snippets.router)


@app.get("/")
def root():
    """Root endpoint."""
    return {
        "message": "Welcome to BookMate API",
        "docs": "/docs",
        "version": "1.0.0"
    }

