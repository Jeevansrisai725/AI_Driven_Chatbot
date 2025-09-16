from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, Text, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
from backend.database.database import Base

class Role(Base):
    __tablename__ = "roles"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), unique=True, index=True)
    description = Column(String(200))
    users = relationship("User", back_populates="role")

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True)
    email = Column(String(100), unique=True, index=True)
    full_name = Column(String(100))
    hashed_password = Column(String(100))
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    role_id = Column(Integer, ForeignKey("roles.id"))
    last_login = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    role = relationship("Role", back_populates="users")
    chats = relationship("ChatHistory", back_populates="user")
    sessions = relationship("UserSession", back_populates="user")

class UserSession(Base):
    __tablename__ = "user_sessions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    token = Column(String(500))
    ip_address = Column(String(50))
    user_agent = Column(String(200))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime)
    
    user = relationship("User", back_populates="sessions")

class Symptom(Base):
    __tablename__ = "symptoms"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), index=True)
    description = Column(Text)
    severity_indicator = Column(String(20))  # mild, moderate, severe
    require_immediate_attention = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    disease_symptoms = relationship("DiseaseSymptom", back_populates="symptom")

class Disease(Base):
    __tablename__ = "diseases"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), index=True)
    scientific_name = Column(String(200))
    description = Column(Text)
    causes = Column(Text)
    risk_factors = Column(Text)
    diagnosis_methods = Column(Text)
    treatment = Column(Text)
    preventive_measures = Column(Text)
    complications = Column(Text)
    prognosis = Column(Text)
    severity_level = Column(String(20))
    is_contagious = Column(Boolean, default=False)
    transmission_routes = Column(Text)
    typical_duration = Column(String(100))
    affected_populations = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_reviewed = Column(DateTime)
    review_status = Column(String(20))  # pending, reviewed, approved
    
    symptoms = relationship("DiseaseSymptom", back_populates="disease")
    resources = relationship("DiseaseResource", back_populates="disease")

class DiseaseSymptom(Base):
    __tablename__ = "disease_symptoms"
    
    id = Column(Integer, primary_key=True, index=True)
    disease_id = Column(Integer, ForeignKey("diseases.id"))
    symptom_id = Column(Integer, ForeignKey("symptoms.id"))
    frequency = Column(String(20))  # rare, common, very common
    typical_onset = Column(String(100))
    notes = Column(Text)
    
    disease = relationship("Disease", back_populates="symptoms")
    symptom = relationship("Symptom", back_populates="disease_symptoms")

class DiseaseResource(Base):
    __tablename__ = "disease_resources"
    
    id = Column(Integer, primary_key=True, index=True)
    disease_id = Column(Integer, ForeignKey("diseases.id"))
    resource_id = Column(Integer, ForeignKey("health_resources.id"))
    relevance_type = Column(String(50))  # primary, related, reference
    
    disease = relationship("Disease", back_populates="resources")
    resource = relationship("HealthResource", back_populates="diseases")

class ChatHistory(Base):
    __tablename__ = "chat_history"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    message = Column(Text)
    response = Column(Text)
    confidence_score = Column(Float)
    timestamp = Column(DateTime, default=datetime.utcnow)
    user = relationship("User", back_populates="chats")
    
class HealthResource(Base):
    __tablename__ = "health_resources"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200))
    content = Column(Text)
    summary = Column(Text)
    category = Column(String(50))
    subcategory = Column(String(50))
    source = Column(String(200))
    author = Column(String(100))
    publication_date = Column(DateTime)
    last_reviewed = Column(DateTime)
    verified = Column(Boolean, default=False)
    verification_notes = Column(Text)
    verified_by = Column(Integer, ForeignKey("users.id"))
    tags = Column(Text)  # Comma-separated tags
    url = Column(String(500))
    citation = Column(Text)
    reading_level = Column(String(20))  # basic, intermediate, advanced
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    diseases = relationship("DiseaseResource", back_populates="resource")
    verifier = relationship("User", foreign_keys=[verified_by])