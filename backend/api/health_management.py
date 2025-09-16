from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from backend.database.database import get_db
from backend.database.models_health import (
    TreatmentProtocol,
    EmergencyGuideline,
    MedicalReference,
    HealthTip,
    PreventiveCare
)
from backend.database.models import Disease, Symptom, DiseaseSymptom
from pydantic import BaseModel, Field

router = APIRouter()

# Pydantic models for request/response
class TreatmentProtocolBase(BaseModel):
    disease_id: int
    name: str
    description: str
    steps: List[str]
    medications: List[dict]
    precautions: str
    contraindications: str
    effectiveness_rate: float
    success_metrics: str

class EmergencyGuidelineBase(BaseModel):
    condition: str
    severity_level: str
    immediate_actions: List[str]
    do_and_donts: dict
    emergency_contacts: List[dict]
    response_time_critical: bool
    specialized_care_needed: bool
    notes: Optional[str] = None

class HealthTipBase(BaseModel):
    category: str
    title: str
    content: str
    evidence_level: str
    target_audience: List[str]
    implementation_difficulty: str
    expected_benefits: str
    references: List[int]

# Endpoints for Treatment Protocols
@router.post("/treatments/", response_model=TreatmentProtocolBase)
def create_treatment_protocol(protocol: TreatmentProtocolBase, db: Session = Depends(get_db)):
    db_protocol = TreatmentProtocol(**protocol.dict())
    db.add(db_protocol)
    db.commit()
    db.refresh(db_protocol)
    return db_protocol

@router.get("/treatments/{disease_id}", response_model=List[TreatmentProtocolBase])
def get_disease_treatments(disease_id: int, db: Session = Depends(get_db)):
    treatments = db.query(TreatmentProtocol).filter(TreatmentProtocol.disease_id == disease_id).all()
    return treatments

# Endpoints for Emergency Guidelines
@router.post("/emergency/", response_model=EmergencyGuidelineBase)
def create_emergency_guideline(guideline: EmergencyGuidelineBase, db: Session = Depends(get_db)):
    db_guideline = EmergencyGuideline(**guideline.dict())
    db.add(db_guideline)
    db.commit()
    db.refresh(db_guideline)
    return db_guideline

@router.get("/emergency/condition/{condition}", response_model=EmergencyGuidelineBase)
def get_emergency_guideline(condition: str, db: Session = Depends(get_db)):
    guideline = db.query(EmergencyGuideline).filter(EmergencyGuideline.condition == condition).first()
    if not guideline:
        raise HTTPException(status_code=404, detail="Emergency guideline not found")
    return guideline

# Endpoints for Health Tips
@router.post("/health-tips/", response_model=HealthTipBase)
def create_health_tip(tip: HealthTipBase, db: Session = Depends(get_db)):
    db_tip = HealthTip(**tip.dict())
    db.add(db_tip)
    db.commit()
    db.refresh(db_tip)
    return db_tip

@router.get("/health-tips/category/{category}", response_model=List[HealthTipBase])
def get_health_tips_by_category(category: str, db: Session = Depends(get_db)):
    tips = db.query(HealthTip).filter(HealthTip.category == category).all()
    return tips

# Enhanced search endpoints
@router.get("/search/symptoms/{query}")
def search_symptoms(query: str, db: Session = Depends(get_db)):
    symptoms = db.query(Symptom).filter(
        Symptom.name.ilike(f"%{query}%") | 
        Symptom.description.ilike(f"%{query}%")
    ).all()
    return symptoms

@router.get("/search/diseases/{query}")
def search_diseases(query: str, db: Session = Depends(get_db)):
    diseases = db.query(Disease).filter(
        Disease.name.ilike(f"%{query}%") |
        Disease.description.ilike(f"%{query}%") |
        Disease.symptoms.any(Symptom.name.ilike(f"%{query}%"))
    ).all()
    return diseases