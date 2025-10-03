from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from pymongo import MongoClient
from gridfs import GridFS
import motor.motor_asyncio
from app.config import settings

# PostgreSQL Database Setup
engine = create_engine(settings.DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# MongoDB Setup
mongodb_client = MongoClient(settings.MONGODB_URL)
mongodb_database = mongodb_client.document_chat_mongo
gridfs = GridFS(mongodb_database)

# Async MongoDB client for async operations
async_mongodb_client = motor.motor_asyncio.AsyncIOMotorClient(settings.MONGODB_URL)
async_mongodb_database = async_mongodb_client.document_chat_mongo


def get_db():
    """Dependency to get PostgreSQL database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_mongodb():
    """Dependency to get MongoDB database"""
    return mongodb_database


def get_gridfs():
    """Dependency to get GridFS instance"""
    return gridfs


async def get_async_mongodb():
    """Dependency to get async MongoDB database"""
    return async_mongodb_database
