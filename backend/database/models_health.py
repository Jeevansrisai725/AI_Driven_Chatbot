from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, Text, Boolean, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from backend.database.database import Base

class TreatmentProtocol(Base):
    __tablename__ = "treatment_protocols"
    
    id = Column(Integer, primary_key=True, index=True)
    disease_id = Column(Integer, ForeignKey("diseases.id"))
    name = Column(String(200))
    description = Column(Text)
    steps = Column(JSON)  # JSON array of treatment steps
    medications = Column(JSON)  # JSON array of medications
    precautions = Column(Text)
    contraindications = Column(Text)
    effectiveness_rate = Column(Float)
    success_metrics = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    disease = relationship("Disease", backref="treatment_protocols")

class EmergencyGuideline(Base):
    __tablename__ = "emergency_guidelines"
    
    id = Column(Integer, primary_key=True, index=True)
    condition = Column(String(200))
    severity_level = Column(String(20))  # critical, severe, moderate, mild
    immediate_actions = Column(JSON)  # JSON array of immediate steps
    do_and_donts = Column(JSON)
    emergency_contacts = Column(JSON)
    response_time_critical = Column(Boolean, default=False)
    specialized_care_needed = Column(Boolean, default=False)
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class MedicalReference(Base):
    __tablename__ = "medical_references"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(300))
    authors = Column(JSON)  # JSON array of authors
    publication = Column(String(200))
    publication_date = Column(DateTime)
    doi = Column(String(100))
    url = Column(String(500))
    citation_count = Column(Integer)
    abstract = Column(Text)
    keywords = Column(JSON)  # JSON array of keywords
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class HealthTip(Base):
    __tablename__ = "health_tips"
    
    id = Column(Integer, primary_key=True, index=True)
    category = Column(String(100))  # nutrition, exercise, mental health, etc.
    title = Column(String(200))
    content = Column(Text)
    evidence_level = Column(String(20))  # strong, moderate, limited
    target_audience = Column(JSON)  # JSON array of applicable groups
    implementation_difficulty = Column(String(20))  # easy, moderate, challenging
    expected_benefits = Column(Text)
    references = Column(JSON)  # JSON array of reference IDs
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class PreventiveCare(Base):
    __tablename__ = "preventive_care"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200))
    description = Column(Text)
    target_conditions = Column(JSON)  # JSON array of condition IDs
    recommended_frequency = Column(String(100))
    age_group = Column(String(50))
    gender_specific = Column(String(20))  # male, female, all
    lifestyle_factors = Column(JSON)
    effectiveness_rating = Column(Float)
    implementation_steps = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)