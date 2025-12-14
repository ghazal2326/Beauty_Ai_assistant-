from sqlalchemy import Column, Integer, String, Float, Text, DateTime, JSON, Boolean
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()

class UserProfile(Base):
    """User profile model"""
    __tablename__ = "user_profiles"
    
    id = Column(Integer, primary_key=True, index=True)
    skin_type = Column(String(50), nullable=True)
    concerns = Column(Text, nullable=True)  # JSON string array
    age = Column(Integer, nullable=True)
    budget = Column(String(10), nullable=True)
    allergies = Column(Text, nullable=True)  # JSON string array
    skin_tone = Column(String(50), nullable=True)
    climate = Column(String(50), nullable=True)
    routine_complexity = Column(String(20), default="moderate")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class ChatHistory(Base):
    """Chat history model"""
    __tablename__ = "chat_history"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True)
    query = Column(Text, nullable=False)
    response = Column(Text, nullable=False)
    agent_used = Column(String(50))
    tokens_used = Column(Integer)
    cost = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)

class ProductInteraction(Base):
    """Product interaction tracking"""
    __tablename__ = "product_interactions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True)
    product_name = Column(String(255))
    brand = Column(String(100))
    action = Column(String(50))  # viewed, recommended, added_to_cart, purchased
    rating = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class LLMUsage(Base):
    """LLM usage tracking"""
    __tablename__ = "llm_usage"
    
    id = Column(Integer, primary_key=True, index=True)
    provider = Column(String(50))
    model = Column(String(100))
    prompt_tokens = Column(Integer)
    completion_tokens = Column(Integer)
    total_tokens = Column(Integer)
    cost = Column(Float)
    latency = Column(Float)  # in seconds
    success = Column(Boolean, default=True)
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)