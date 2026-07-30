"""Aggregates every v1 endpoint router into a single APIRouter mounted by main.py."""
from fastapi import APIRouter

from app.api.v1.endpoints import auth, chat, faq, health, ingest, movies, search

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(chat.router)
api_router.include_router(ingest.router)
api_router.include_router(movies.router)
api_router.include_router(search.router)
api_router.include_router(faq.router)
