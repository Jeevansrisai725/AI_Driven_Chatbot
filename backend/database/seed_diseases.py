from backend.database.database import SessionLocal
from backend.database.models import Disease, Symptom, DiseaseSymptom, HealthResource
from backend.database.models_health import TreatmentProtocol, EmergencyGuideline, HealthTip, PreventiveCare

def seed_diseases():
    db = SessionLocal()
    
    # Common Diseases Data
    diseases_data = [
        {
            "name": "Type 2 Diabetes",
            "scientific_name": "Diabetes mellitus type 2",
            "description": "A chronic condition that affects the way the body processes blood sugar (glucose).",
            "causes": "Primarily caused by insulin resistance and insufficient insulin production",
            "risk_factors": "Obesity, physical inactivity, family history, age over 45, high blood pressure",
            "diagnosis_methods": "Blood glucose tests, A1C test, glucose tolerance test",
            "prognosis": "Manageable with proper treatment and lifestyle changes",
            "symptoms": [
                {"name": "Increased thirst", "frequency": "very common", "typical_onset": "gradual"},
                {"name": "Frequent urination", "frequency": "very common", "typical_onset": "gradual"},
                {"name": "Increased hunger", "frequency": "common", "typical_onset": "gradual"},
                {"name": "Weight loss", "frequency": "common", "typical_onset": "gradual"},
                {"name": "Fatigue", "frequency": "very common", "typical_onset": "gradual"},
                {"name": "Blurred vision", "frequency": "common", "typical_onset": "variable"}
            ],
            "treatment": {
                "name": "Diabetes Management Protocol",
                "steps": [
                    "Blood sugar monitoring",
                    "Medication management",
                    "Diet control",
                    "Regular exercise",
                    "Regular check-ups"
                ],
                "medications": [
                    {"name": "Metformin", "type": "first-line medication"},
                    {"name": "Insulin", "type": "as needed"}
                ]
            }
        },
        {
            "name": "Hypertension",
            "scientific_name": "High Blood Pressure",
            "description": "A common condition where the long-term force of blood against artery walls is high enough to cause health problems.",
            "symptoms": [
                {"name": "Headaches", "frequency": "common", "typical_onset": "variable"},
                {"name": "Shortness of breath", "frequency": "common", "typical_onset": "during exertion"},
                {"name": "Nosebleeds", "frequency": "rare", "typical_onset": "sudden"},
                {"name": "Chest pain", "frequency": "common", "typical_onset": "variable"}
            ],
            "treatment": {
                "name": "Hypertension Management",
                "steps": [
                    "Regular blood pressure monitoring",
                    "Medication adherence",
                    "Lifestyle modifications",
                    "Stress management"
                ],
                "medications": [
                    {"name": "ACE inhibitors", "type": "primary medication"},
                    {"name": "Beta blockers", "type": "as needed"}
                ]
            }
        },
        {
            "name": "Asthma",
            "scientific_name": "Bronchial asthma",
            "description": "A condition that affects airways in the lungs, causing periodic episodes of wheezing, breathlessness, and coughing.",
            "symptoms": [
                {"name": "Wheezing", "frequency": "very common", "typical_onset": "variable"},
                {"name": "Shortness of breath", "frequency": "very common", "typical_onset": "variable"},
                {"name": "Chest tightness", "frequency": "common", "typical_onset": "during attacks"},
                {"name": "Coughing", "frequency": "very common", "typical_onset": "often at night"}
            ],
            "treatment": {
                "name": "Asthma Management Plan",
                "steps": [
                    "Identify and avoid triggers",
                    "Use prescribed inhalers correctly",
                    "Monitor peak flow",
                    "Follow action plan during attacks"
                ],
                "medications": [
                    {"name": "Short-acting beta agonists", "type": "rescue medication"},
                    {"name": "Inhaled corticosteroids", "type": "maintenance medication"}
                ]
            }
        }
    ]
    
    # Add data to database
    for disease_data in diseases_data:
        # Create disease
        disease = Disease(
            name=disease_data["name"],
            scientific_name=disease_data["scientific_name"],
            description=disease_data["description"]
        )
        db.add(disease)
        db.flush()  # Get disease ID
        
        # Add symptoms
        for symptom_data in disease_data["symptoms"]:
            # Check if symptom exists
            symptom = db.query(Symptom).filter_by(name=symptom_data["name"]).first()
            if not symptom:
                symptom = Symptom(name=symptom_data["name"])
                db.add(symptom)
                db.flush()
            
            # Create disease-symptom relationship
            disease_symptom = DiseaseSymptom(
                disease_id=disease.id,
                symptom_id=symptom.id,
                frequency=symptom_data["frequency"],
                typical_onset=symptom_data["typical_onset"]
            )
            db.add(disease_symptom)
        
        # Add treatment protocol
        treatment = disease_data["treatment"]
        protocol = TreatmentProtocol(
            disease_id=disease.id,
            name=treatment["name"],
            steps=treatment["steps"],
            medications=treatment["medications"]
        )
        db.add(protocol)
    
    # Add emergency guidelines
    emergency_guidelines = [
        {
            "condition": "Asthma Attack",
            "severity_level": "severe",
            "immediate_actions": [
                "Sit upright",
                "Take rescue inhaler (2-3 puffs)",
                "Practice breathing exercises",
                "Seek emergency care if no improvement"
            ],
            "response_time_critical": True
        },
        {
            "condition": "Diabetic Emergency",
            "severity_level": "severe",
            "immediate_actions": [
                "Check blood sugar",
                "If low, consume fast-acting sugar",
                "If high, check for ketones",
                "Seek immediate medical attention if severe symptoms"
            ],
            "response_time_critical": True
        }
    ]
    
    for guideline in emergency_guidelines:
        db_guideline = EmergencyGuideline(**guideline)
        db.add(db_guideline)
    
    # Commit all changes
    db.commit()
    db.close()

if __name__ == "__main__":
    print("Seeding disease database...")
    seed_diseases()
    print("Database seeding completed!")