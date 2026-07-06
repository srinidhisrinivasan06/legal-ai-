from sqlalchemy import Column, String, Integer, Float, Text, DateTime, JSON
from sqlalchemy.sql import func
from app.core.database import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    username = Column(String, unique=True, index=True)
    email = Column(String, unique=True)
    hashed_password = Column(String)
    role = Column(String, default="lawyer")  # judge | lawyer | admin
    created_at = Column(DateTime, server_default=func.now())

class Case(Base):
    __tablename__ = "cases"
    id = Column(Integer, primary_key=True)
    case_id = Column(String, unique=True, index=True)
    title = Column(String, index=True)
    year = Column(Integer, index=True)
    jurisdiction = Column(String)
    crime_type = Column(String, index=True)
    ipc_sections = Column(JSON, default=list)
    summary = Column(Text)
    full_judgment = Column(Text)
    parties = Column(JSON)
    evidence = Column(Text)
    verdict = Column(String)
    sentence = Column(String)
    embedding = Column(JSON)
    created_at = Column(DateTime, server_default=func.now())

class AuditLog(Base):
    __tablename__ = "audit_logs"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer)
    action = Column(String)
    resource = Column(String)
    timestamp = Column(DateTime, server_default=func.now())
