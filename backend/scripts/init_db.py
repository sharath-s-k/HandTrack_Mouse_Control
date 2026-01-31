"""
Database Initialization Script
Creates indexes and optionally an admin user
"""

import asyncio
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.database import init_db, close_db, get_database
from app.core.security import get_password_hash
from config import settings

async def create_admin_user():
    """Create default admin user"""
    db = get_database()
    
    admin_username = "admin"
    admin_password = "admin123"  # Change in production!
    admin_email = "admin@virtualmouse.com"
    
    # Check if admin exists
    existing = await db.users.find_one({"username": admin_username})
    if existing:
        print(f"Admin user '{admin_username}' already exists")
        return
    
    # Create admin user
    admin_user = {
        "username": admin_username,
        "email": admin_email,
        "password": get_password_hash(admin_password),
        "full_name": "Administrator",
        "is_active": True,
        "is_admin": True
    }
    
    result = await db.users.insert_one(admin_user)
    print(f"Admin user created: {admin_username} (ID: {result.inserted_id})")
    print(f"Default password: {admin_password}")
    print("⚠️  Please change the admin password in production!")

async def main():
    """Main initialization function"""
    print("Initializing database...")
    
    try:
        await init_db()
        print("✓ Database connected")
        
        print("\nCreating indexes...")
        # Indexes are created automatically in init_db()
        print("✓ Indexes created")
        
        print("\nCreating admin user...")
        await create_admin_user()
        
        print("\n✓ Database initialization complete!")
        
    except Exception as e:
        print(f"✗ Error: {e}")
        sys.exit(1)
    finally:
        await close_db()

if __name__ == "__main__":
    asyncio.run(main())

