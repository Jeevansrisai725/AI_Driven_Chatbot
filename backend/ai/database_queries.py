"""Methods for querying the health database."""
from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_
from backend.database.models import Disease, Symptom, DiseaseSymptom, HealthResource

def search_diseases(db: Session, query: str) -> List[Disease]:
    """Search for diseases by name or description."""
    return db.query(Disease).filter(
        or_(
            Disease.name.ilike(f"%{query}%"),
            Disease.scientific_name.ilike(f"%{query}%"),
            Disease.description.ilike(f"%{query}%")
        )
    ).all()

def get_disease_by_name(db: Session, name: str) -> Optional[Disease]:
    """Get a disease by its exact name."""
    return db.query(Disease).filter(
        or_(
            Disease.name == name,
            Disease.scientific_name == name
        )
    ).first()

def get_disease_symptoms(db: Session, disease_id: int) -> List[DiseaseSymptom]:
    """Get all symptoms for a disease with their relationship information."""
    return db.query(DiseaseSymptom).filter(
        DiseaseSymptom.disease_id == disease_id
    ).all()

def search_symptoms(db: Session, query: str) -> List[Symptom]:
    """Search for symptoms by name or description."""
    return db.query(Symptom).filter(
        or_(
            Symptom.name.ilike(f"%{query}%"),
            Symptom.description.ilike(f"%{query}%")
        )
    ).all()

def get_diseases_by_symptoms(db: Session, symptom_names: List[str]) -> List[Disease]:
    """Find diseases that match the given symptoms."""
    matching_symptoms = db.query(Symptom).filter(
        Symptom.name.in_(symptom_names)
    ).all()
    
    symptom_ids = [s.id for s in matching_symptoms]
    
    disease_symptoms = db.query(DiseaseSymptom).filter(
        DiseaseSymptom.symptom_id.in_(symptom_ids)
    ).all()
    
    disease_ids = list(set(ds.disease_id for ds in disease_symptoms))
    
    return db.query(Disease).filter(Disease.id.in_(disease_ids)).all()

def get_health_resources(db: Session, category: Optional[str] = None) -> List[HealthResource]:
    """Get health resources, optionally filtered by category."""
    query = db.query(HealthResource).filter(HealthResource.verified == True)
    if category:
        query = query.filter(HealthResource.category == category)
    return query.all()

def get_disease_resources(db: Session, disease_id: int) -> List[HealthResource]:
    """Get health resources related to a specific disease."""
    disease = db.query(Disease).filter(Disease.id == disease_id).first()
    if not disease:
        return []
    
    return [dr.resource for dr in disease.resources if dr.resource.verified]

def get_emergency_symptoms(db: Session) -> List[Symptom]:
    """Get symptoms that require immediate attention."""
    return db.query(Symptom).filter(
        Symptom.require_immediate_attention == True
    ).all()