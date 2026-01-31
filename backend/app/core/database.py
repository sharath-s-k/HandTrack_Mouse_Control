"""
Database Configuration and Connection
"""

from motor.motor_asyncio import AsyncIOMotorClient
from pymongo.errors import ConnectionFailure
import logging
from config import settings

logger = logging.getLogger(__name__)

# Global database client
client: AsyncIOMotorClient = None
database = None

async def init_db():
    """Initialize database connection"""
    global client, database
    
    try:
        client = AsyncIOMotorClient(
            settings.MONGODB_URL,
            serverSelectionTimeoutMS=5000
        )
        
        # Test connection
        await client.admin.command('ping')
        
        database = client[settings.MONGODB_DB_NAME]
        
        # Create indexes
        await create_indexes()
        
        logger.info(f"Connected to MongoDB: {settings.MONGODB_DB_NAME}")
        
    except ConnectionFailure as e:
        logger.error(f"Failed to connect to MongoDB: {e}")
        raise

async def close_db():
    """Close database connection"""
    global client
    
    if client:
        client.close()
        logger.info("MongoDB connection closed")

async def create_indexes():
    """Create database indexes"""
    try:
        # Users collection indexes
        await database.users.create_index("username", unique=True)
        await database.users.create_index("email", unique=True)
        
        # Sessions collection indexes
        await database.sessions.create_index("user_id")
        await database.sessions.create_index("session_id", unique=True)
        await database.sessions.create_index("expires_at", expireAfterSeconds=0)
        
        # Gesture logs collection indexes
        await database.gesture_logs.create_index("user_id")
        await database.gesture_logs.create_index("session_id")
        await database.gesture_logs.create_index("timestamp")
        
        logger.info("Database indexes created")
        
    except Exception as e:
        logger.warning(f"Error creating indexes: {e}")

def get_database():
    """Get database instance"""
    return database

