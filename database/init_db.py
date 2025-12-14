#!/usr/bin/env python3
"""
Initialize the database with required tables and sample data.
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
import json
from datetime import datetime

from config import settings
from database.models import Base, UserProfile, ChatHistory, ProductInteraction

def init_database():
    """Initialize database with tables"""
    print("🔄 Initializing database...")
    
    # Create engine
    engine = create_engine(settings.DATABASE_URL)
    
    # Create all tables
    Base.metadata.create_all(bind=engine)
    
    print("✅ Database tables created successfully!")
    
    # Create session
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    
    try:
        # Add sample user profile if none exists
        if db.query(UserProfile).count() == 0:
            sample_profile = UserProfile(
                skin_type="combination",
                concerns='["acne", "oiliness"]',
                age=25,
                budget="$$",
                allergies='["fragrance", "alcohol"]',
                skin_tone="medium",
                climate="temperate",
                routine_complexity="moderate",
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow()
            )
            db.add(sample_profile)
            db.commit()
            print("✅ Sample user profile added")
        
        # Add sample chat history
        if db.query(ChatHistory).count() == 0:
            sample_chat = ChatHistory(
                user_id=1,
                query="What's the best serum for oily skin?",
                response="For oily skin, look for serums with niacinamide and salicylic acid...",
                agent_used="beauty_expert",
                tokens_used=150,
                cost=0.0005,
                created_at=datetime.utcnow()
            )
            db.add(sample_chat)
            db.commit()
            print("✅ Sample chat history added")
        
        print("\n🎉 Database initialization complete!")
        print(f"📊 Database URL: {settings.DATABASE_URL}")
        print(f"📈 Tables created: {[t.name for t in Base.metadata.sorted_tables]}")
        
    except Exception as e:
        print(f"❌ Error during initialization: {str(e)}")
        db.rollback()
    finally:
        db.close()

def check_database_connection():
    """Check if database is accessible"""
    try:
        engine = create_engine(settings.DATABASE_URL)
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        print("✅ Database connection successful!")
        return True
    except Exception as e:
        print(f"❌ Database connection failed: {str(e)}")
        return False

if __name__ == "__main__":
    print("=" * 50)
    print("🧴 Beauty AI Assistant - Database Initialization")
    print("=" * 50)
    
    # Check connection first
    if not check_database_connection():
        print("\n⚠️  Please check your database configuration in .env file")
        print("For quick testing, you can use SQLite:")
        print('DATABASE_URL="sqlite:///./beauty_ai.db"')
        sys.exit(1)
    
    # Initialize database
    init_database()
    
    print("\n✅ Setup complete! Run 'streamlit run app.py' to start the app.")