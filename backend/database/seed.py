"""
Initialize the database with seed data for diseases, symptoms, and health resources.
"""
from datetime import datetime
from sqlalchemy.orm import Session
from backend.database.database import get_db
from backend.database.models import Disease, Symptom, DiseaseSymptom, HealthResource, DiseaseResource

def create_initial_symptoms(db: Session):
    """Create common symptoms."""
    symptoms = [
        {
            "name": "Fever",
            "description": "An abnormally high body temperature, usually above 38°C (100.4°F)",
            "severity_indicator": "moderate",
            "require_immediate_attention": False
        },
        {
            "name": "Chest Pain",
            "description": "Pain or discomfort in the chest area that may indicate heart problems",
            "severity_indicator": "severe",
            "require_immediate_attention": True
        },
        {
            "name": "Headache",
            "description": "Pain in the head or upper neck area",
            "severity_indicator": "mild",
            "require_immediate_attention": False
        },
        {
            "name": "Shortness of Breath",
            "description": "Difficulty breathing or catching your breath",
            "severity_indicator": "severe",
            "require_immediate_attention": True
        },
        {
            "name": "Fatigue",
            "description": "Feeling of tiredness, exhaustion, or lack of energy",
            "severity_indicator": "mild",
            "require_immediate_attention": False
        }
    ]
    
    db_symptoms = []
    for symptom in symptoms:
        db_symptom = Symptom(**symptom)
        db.add(db_symptom)
        db_symptoms.append(db_symptom)
    
    db.commit()
    return db_symptoms

def create_initial_diseases(db: Session):
    """Create common diseases with detailed information."""
    diseases = [
        {
            "name": "Type 2 Diabetes",
            "scientific_name": "Diabetes mellitus type 2",
            "description": "A chronic condition that affects how your body metabolizes sugar (glucose)",
            "causes": "Combination of genetics and lifestyle factors",
            "risk_factors": "Obesity, Physical inactivity, Age over 45, Family history",
            "diagnosis_methods": "Blood sugar tests (A1C test, Fasting blood sugar test)",
            "treatment": "Lifestyle changes, Medication, Regular monitoring",
            "preventive_measures": "Healthy diet, Regular exercise, Weight management",
            "complications": "Heart disease, Nerve damage, Kidney damage, Vision problems",
            "prognosis": "Manageable with proper treatment and lifestyle changes",
            "severity_level": "moderate",
            "is_contagious": False,
            "transmission_routes": "Not transmissible",
            "typical_duration": "Chronic (lifelong)",
            "affected_populations": "Adults over 45, Overweight individuals",
            "review_status": "approved"
        },
        {
            "name": "Hypertension",
            "scientific_name": "Essential hypertension",
            "description": "Persistently elevated blood pressure in the arteries",
            "causes": "Multiple factors including genetics, diet, and lifestyle",
            "risk_factors": "Age, Family history, Obesity, High sodium intake",
            "diagnosis_methods": "Blood pressure measurements, Medical history",
            "treatment": "Lifestyle changes, Medications",
            "preventive_measures": "Low-sodium diet, Regular exercise, Stress management",
            "complications": "Heart disease, Stroke, Kidney damage",
            "prognosis": "Controllable with proper treatment",
            "severity_level": "moderate",
            "is_contagious": False,
            "transmission_routes": "Not transmissible",
            "typical_duration": "Chronic (lifelong)",
            "affected_populations": "Adults, Elderly",
            "review_status": "approved"
        }
    ]
    
    db_diseases = []
    for disease in diseases:
        db_disease = Disease(**disease, last_reviewed=datetime.utcnow())
        db.add(db_disease)
        db_diseases.append(db_disease)
    
    db.commit()
    return db_diseases

def create_disease_symptoms(db: Session, diseases: list, symptoms: list):
    """Create relationships between diseases and symptoms."""
    relationships = [
        # Type 2 Diabetes symptoms
        {
            "disease": diseases[0],
            "symptom": symptoms[4],  # Fatigue
            "frequency": "very common",
            "typical_onset": "Gradual",
            "notes": "Often one of the first noticeable symptoms"
        },
        # Hypertension symptoms
        {
            "disease": diseases[1],
            "symptom": symptoms[1],  # Chest Pain
            "frequency": "common",
            "typical_onset": "Variable",
            "notes": "May indicate severe hypertension or complications"
        }
    ]
    
    for rel in relationships:
        db_rel = DiseaseSymptom(
            disease_id=rel["disease"].id,
            symptom_id=rel["symptom"].id,
            frequency=rel["frequency"],
            typical_onset=rel["typical_onset"],
            notes=rel["notes"]
        )
        db.add(db_rel)
    
    db.commit()

def create_health_resources(db: Session, diseases: list):
    """Create health awareness resources."""
    resources = [
        {
            "title": "Understanding Type 2 Diabetes",
            "content": "Comprehensive guide to managing type 2 diabetes...",
            "summary": "Learn about causes, symptoms, and management of type 2 diabetes",
            "category": "Disease Management",
            "subcategory": "Diabetes",
            "source": "National Health Institute",
            "author": "Dr. Jane Smith",
            "publication_date": datetime.utcnow(),
            "last_reviewed": datetime.utcnow(),
            "verified": True,
            "tags": "diabetes,chronic disease,blood sugar,lifestyle",
            "reading_level": "intermediate"
        },
        {
            "title": "Hypertension Prevention Guide",
            "content": "Complete guide to preventing and managing high blood pressure...",
            "summary": "Essential information about hypertension prevention and control",
            "category": "Prevention",
            "subcategory": "Cardiovascular Health",
            "source": "Heart Health Association",
            "author": "Dr. John Doe",
            "publication_date": datetime.utcnow(),
            "last_reviewed": datetime.utcnow(),
            "verified": True,
            "tags": "hypertension,blood pressure,heart health,prevention",
            "reading_level": "basic"
        }
    ]
    
    db_resources = []
    for resource in resources:
        db_resource = HealthResource(**resource)
        db.add(db_resource)
        db_resources.append(db_resource)
    
    db.commit()
    
    # Link resources to diseases
    for i, resource in enumerate(db_resources):
        db_rel = DiseaseResource(
            disease_id=diseases[i].id,
            resource_id=resource.id,
            relevance_type="primary"
        )
        db.add(db_rel)
    
    db.commit()
    return db_resources

def main():
    """Initialize the database with seed data."""
    db = next(get_db())
    
    print("Creating initial symptoms...")
    symptoms = create_initial_symptoms(db)
    
    print("Creating initial diseases...")
    diseases = create_initial_diseases(db)
    
    print("Creating disease-symptom relationships...")
    create_disease_symptoms(db, diseases, symptoms)
    
    print("Creating health resources...")
    create_health_resources(db, diseases)
    
    print("Database initialization complete!")