from typing import List, Dict, Optional
from backend.database.models import Disease, Symptom, DiseaseSymptom
from sqlalchemy.orm import Session
from sqlalchemy import or_

def get_disease_info(db: Session, query: str) -> Dict:
    """Get comprehensive disease information."""
    # Search in disease names and descriptions
    disease = db.query(Disease).filter(
        or_(
            Disease.name.ilike(f"%{query}%"),
            Disease.scientific_name.ilike(f"%{query}%")
        )
    ).first()
    
    if not disease:
        return None
    
    # Get symptoms
    symptoms = []
    for ds in disease.symptoms:
        symptom = {
            "name": ds.symptom.name,
            "frequency": ds.frequency,
            "typical_onset": ds.typical_onset
        }
        symptoms.append(symptom)
    
    # Get treatment protocols
    treatments = []
    for protocol in disease.treatment_protocols:
        treatment = {
            "name": protocol.name,
            "steps": protocol.steps,
            "medications": protocol.medications
        }
        treatments.append(treatment)
    
    return {
        "name": disease.name,
        "scientific_name": disease.scientific_name,
        "description": disease.description,
        "symptoms": symptoms,
        "treatments": treatments,
        "risk_factors": disease.risk_factors,
        "prevention": disease.preventive_measures,
        "prognosis": disease.prognosis
    }

def format_disease_response(disease_info: Dict) -> str:
    """Format disease information into a readable response."""
    response = f"Here's what I know about {disease_info['name']}:\n\n"
    
    # Add description
    response += f"Description:\n{disease_info['description']}\n\n"
    
    # Add symptoms
    response += "Common Symptoms:\n"
    for symptom in disease_info['symptoms']:
        response += f"- {symptom['name']} ({symptom['frequency']})"
        if symptom['typical_onset']:
            response += f": {symptom['typical_onset']}"
        response += "\n"
    response += "\n"
    
    # Add treatments if available
    if disease_info['treatments']:
        response += "Treatment Approach:\n"
        for treatment in disease_info['treatments']:
            response += f"- {treatment['name']}:\n"
            for step in treatment['steps']:
                response += f"  * {step}\n"
            response += "\n"
    
    # Add prevention if available
    if disease_info['prevention']:
        response += f"Prevention:\n{disease_info['prevention']}\n\n"
    
    # Add risk factors if available
    if disease_info['risk_factors']:
        response += f"Risk Factors:\n{disease_info['risk_factors']}\n\n"
    
    # Add prognosis if available
    if disease_info['prognosis']:
        response += f"Prognosis:\n{disease_info['prognosis']}\n"
    
    response += "\nNote: This information is for educational purposes only. Please consult a healthcare professional for medical advice."
    
    return response

def get_symptom_matches(db: Session, symptoms: List[str]) -> List[Dict]:
    """Find diseases matching given symptoms."""
    matching_diseases = []
    
    for symptom_name in symptoms:
        diseases = db.query(Disease).join(DiseaseSymptom).join(Symptom).filter(
            Symptom.name.ilike(f"%{symptom_name}%")
        ).all()
        
        for disease in diseases:
            matching_diseases.append({
                "name": disease.name,
                "matching_symptom": symptom_name,
                "confidence": get_symptom_match_confidence(disease, symptoms)
            })
    
    return sorted(matching_diseases, key=lambda x: x['confidence'], reverse=True)

def get_symptom_match_confidence(disease: Disease, symptoms: List[str]) -> float:
    """Calculate confidence score for symptom matching."""
    disease_symptoms = [ds.symptom.name.lower() for ds in disease.symptoms]
    matched_symptoms = sum(1 for s in symptoms if any(ds in s.lower() for ds in disease_symptoms))
    return matched_symptoms / len(disease_symptoms)