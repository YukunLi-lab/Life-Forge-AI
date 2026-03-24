"""
Database models for Life Forge AI
"""

from datetime import datetime
from typing import Optional
from sqlalchemy import Column, String, Text, Integer, DateTime, Boolean, JSON, ForeignKey
from sqlalchemy.orm import relationship

from db.database import Base


class User(Base):
    """User model"""
    __tablename__ = "users"

    id = Column(String, primary_key=True)
    email = Column(String, unique=True, nullable=True)
    name = Column(String, nullable=True)
    avatar_url = Column(String, nullable=True)
    github_username = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    apps = relationship("ForgedApp", back_populates="author", cascade="all, delete-orphan")


class ForgedApp(Base):
    """Forged app model"""
    __tablename__ = "forged_apps"

    id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    prompt = Column(Text, nullable=False)
    code = Column(Text, nullable=False)
    status = Column(String, default="forging")  # forging, ready, deploying, deployed, error
    category = Column(String, nullable=True)
    tags = Column(JSON, default=list)
    forked_from = Column(String, ForeignKey("forged_apps.id"), nullable=True)
    author_id = Column(String, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    deployed_url = Column(String, nullable=True)
    github_repo = Column(String, nullable=True)
    forks_count = Column(Integer, default=0)
    likes_count = Column(Integer, default=0)
    is_public = Column(Boolean, default=True)

    # Relationships
    author = relationship("User", back_populates="apps")
    forked_app = relationship("ForgedApp", remote_side=[id], backref="forks")


class AgentRun(Base):
    """Agent execution tracking model"""
    __tablename__ = "agent_runs"

    id = Column(String, primary_key=True)
    app_id = Column(String, ForeignKey("forged_apps.id"), nullable=False)
    agent_type = Column(String, nullable=False)  # researcher, coder, tester, deployer
    status = Column(String, default="pending")  # pending, running, completed, failed
    progress = Column(Integer, default=0)
    message = Column(Text, nullable=True)
    result = Column(JSON, nullable=True)
    error = Column(Text, nullable=True)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class Template(Base):
    """App templates model"""
    __tablename__ = "templates"

    id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    category = Column(String, nullable=False)
    prompt_template = Column(Text, nullable=False)
    code_template = Column(Text, nullable=True)
    is_featured = Column(Boolean, default=False)
    usage_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
