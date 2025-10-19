"""
FastAPI main application
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import os
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(
    title="AI Chat Interface API",
    description="Backend API for AI-powered chat interface",
    version="1.0.0"
)

# T066: Rate limiting middleware (60 requests/minute per IP)
from app.middleware.rate_limit import RateLimitMiddleware
app.add_middleware(RateLimitMiddleware, calls=60, period=60)

# CORS configuration
cors_origins = os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "AI Chat Interface API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}


# Import and register routers
from app.routers import chat, conversations

app.include_router(chat.router)
app.include_router(conversations.router)
