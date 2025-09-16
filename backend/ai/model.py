from transformers import AutoTokenizer, AutoModelForSequenceClassification, AutoModelForQuestionAnswering
import torch
from typing import Dict, List, Tuple, Optional
import numpy as np
from sqlalchemy.orm import Session
from backend.database.models import Disease, Symptom, DiseaseSymptom, HealthResource
from backend.database.database import get_db
from sqlalchemy import or_, and_
from backend.ai import disease_helper

class HealthChatbotAI:
    def __init__(self):
        try:
            # Initialize tokenizer and models
            self.tokenizer = AutoTokenizer.from_pretrained("bert-base-uncased", local_files_only=False)
            
            # Model for intent classification
            self.intent_model = AutoModelForSequenceClassification.from_pretrained(
                "bert-base-uncased",
                num_labels=7,  # Updated for new intents
                local_files_only=False
            )
            
            # Model for question answering
            self.qa_model = AutoModelForQuestionAnswering.from_pretrained(
                "bert-base-uncased",
                local_files_only=False
            )
        except Exception as e:
            print(f"Error loading AI models: {str(e)}")
            print("Loading fallback response mode...")
            self.fallback_mode = True
        else:
            self.fallback_mode = False
        
        self.intent_labels = [
            "disease_info",        # General disease information
            "symptom_check",       # Check symptoms
            "prevention_advice",   # Prevention methods
            "treatment_info",      # Treatment information
            "emergency_help",      # Emergency guidance
            "risk_assessment",     # Risk factors and complications
            "general_query"        # Other health queries
        ]
        
        # Get database session
        self.db: Session = next(get_db())

    def preprocess_text(self, text: str) -> Dict:
        """Preprocess input text for the model."""
        return self.tokenizer(
            text,
            padding=True,
            truncation=True,
            max_length=512,
            return_tensors="pt"
        )

    def classify_intent(self, text: str) -> Tuple[str, float]:
        """Classify the user's intent."""
        inputs = self.preprocess_text(text)
        outputs = self.intent_model(**inputs)
        probs = torch.nn.functional.softmax(outputs.logits, dim=-1)
        predicted_intent = torch.argmax(probs, dim=-1).item()
        confidence = probs[0][predicted_intent].item()
        
        return self.intent_labels[predicted_intent], confidence

    def get_response(self, text: str, context: str = "") -> Dict:
        """Generate a response based on user input."""
        text_lower = text.lower()
        
        # Check for emergency keywords first
        emergency_keywords = ["heart attack", "stroke", "bleeding", "unconscious", "breathing", "severe", "emergency"]
        if any(keyword in text_lower for keyword in emergency_keywords):
            return {
                "response": self.handle_emergency(text),
                "intent": "emergency_help",
                "confidence": 0.99
            }

        # Disease-specific queries
        diseases = ["diabetes", "covid", "cancer", "hypertension", "asthma"]
        if any(disease in text_lower for disease in diseases) or "symptoms" in text_lower:
            try:
                response = self.handle_disease_query(text, context)
                return {
                    "response": response,
                    "intent": "disease_info",
                    "confidence": 0.95,
                    "sources": ["Medical Knowledge Base", "WHO Guidelines"]
                }
            except Exception as e:
                print(f"Error handling disease query: {str(e)}")
                return {
                    "response": "I apologize, but I encountered an error processing your question about this condition. Please try rephrasing your question.",
                    "intent": "error",
                    "confidence": 0.0,
                    "sources": []
                }

        # Prevention queries
        if any(word in text_lower for word in ["prevent", "prevention", "avoid", "protect"]):
            response = self.handle_prevention_query(text)
            return {
                "response": response,
                "intent": "prevention_advice",
                "confidence": 0.9
            }

        # Symptom queries
        if any(word in text_lower for word in ["feeling", "pain", "ache", "fever", "cough", "headache"]):
            response = self.handle_symptom_query(text)
            return {
                "response": response,
                "intent": "symptom_check",
                "confidence": 0.9
            }

        # General health queries
        health_topics = ["diet", "exercise", "sleep", "nutrition", "workout", "lifestyle"]
        if any(topic in text_lower for topic in health_topics):
            response = self.handle_general_query(text)
            return {
                "response": response,
                "intent": "general_query",
                "confidence": 0.85
            }
            
        # If no specific match, provide a helpful response
        return {
            "response": """I can help you with information about:
1. Specific diseases (e.g., "What are the symptoms of diabetes?")
2. Health symptoms (e.g., "What should I do for a headache?")
3. Prevention tips (e.g., "How can I prevent the flu?")
4. General health topics (e.g., "Tips for better sleep")
5. Emergency guidance (for urgent situations)

Please ask a specific question about any of these topics.""",
            "intent": "general_query",
            "confidence": 0.7
        }
    def _format_symptoms(self, disease_symptoms: List[DiseaseSymptom]) -> str:
        """Format symptom information."""
        result = ""
        for ds in disease_symptoms:
            result += f"- {ds.symptom.name} ({ds.frequency})"
            if ds.typical_onset:
                result += f": Typically appears {ds.typical_onset}"
            result += "\n"
        return result

    def _format_risk_info(self, disease: Disease) -> str:
        """Format risk and complication information."""
        if not (disease.risk_factors or disease.complications):
            return ""
        
        result = "Additional Information:\n"
        if disease.risk_factors:
            result += f"\nRisk Factors: {disease.risk_factors}\n"
        if disease.complications:
            result += f"\nPotential Complications: {disease.complications}\n"
        return result

    def handle_disease_query(self, text: str, context: str = "") -> str:
        """Handle disease-related queries using database."""
        # Extract disease name from text (simple heuristic)
        words = text.lower().split()
        possible_diseases = [w for w in words if len(w) > 3]
        for disease_name in possible_diseases:
            disease_info = disease_helper.get_disease_info(self.db, disease_name)
            if disease_info:
                return disease_helper.format_disease_response(disease_info)
        return "I apologize, but I have limited information about this specific condition. For accurate medical information, please consult a healthcare professional or visit reputable health websites."

    def handle_symptom_query(self, text: str) -> str:
        """Handle symptom-related queries."""
        symptoms_info = {
            "fever": "If you have a fever:\n1. Rest and stay hydrated\n2. Take over-the-counter fever reducers\n3. Monitor your temperature\n4. Seek medical attention if fever is very high or persistent",
            "headache": "For headaches:\n1. Rest in a quiet, dark room\n2. Stay hydrated\n3. Try over-the-counter pain relievers\n4. Consider stress management techniques",
            "cough": "For coughs:\n1. Stay hydrated\n2. Try honey and warm liquids\n3. Use a humidifier\n4. Consider over-the-counter cough medicine",
        }
        
        for symptom, advice in symptoms_info.items():
            if symptom in text.lower():
                return advice
        
        return "To properly evaluate your symptoms, please provide more specific information or consult with a healthcare professional for an accurate diagnosis."

    def handle_prevention_query(self, text: str) -> str:
        """Handle prevention-related queries."""
        prevention_info = {
            "flu": """To prevent the flu:
1. Get vaccinated annually
2. Wash hands frequently
3. Avoid close contact with sick people
4. Cover your mouth when coughing
5. Stay home when you're sick
6. Maintain a healthy lifestyle""",
            "diabetes": """To prevent or manage diabetes:
1. Maintain a healthy weight
2. Exercise regularly
3. Eat a balanced diet
4. Limit sugar intake
5. Monitor blood sugar levels
6. Get regular check-ups""",
            "heart": """For heart disease prevention:
1. Exercise regularly
2. Maintain a healthy diet
3. Control blood pressure
4. Manage stress
5. Quit smoking
6. Limit alcohol consumption
7. Get regular check-ups"""
        }
        
        for condition, advice in prevention_info.items():
            if condition in text.lower():
                return advice
        
        return """General health prevention tips:
1. Maintain good hygiene
2. Exercise regularly
3. Eat a balanced diet
4. Get adequate sleep
5. Manage stress
6. Stay hydrated
7. Get regular health check-ups"""

    def handle_emergency(self, text: str) -> str:
        """Handle emergency situations."""
        emergency_keywords = ["heart attack", "stroke", "bleeding", "unconscious", "breathing", "severe", "emergency"]
        
        if any(keyword in text.lower() for keyword in emergency_keywords):
            return ("⚠️ EMERGENCY SITUATION ⚠️\n\n"
                   "Please call emergency services immediately:\n"
                   "- Emergency Services: 112\n"
                   "- Ambulance: 108\n\n"
                   "While waiting for help:\n"
                   "1. Stay calm\n"
                   "2. Keep the person still\n"
                   "3. Clear the area around them\n"
                   "4. Follow emergency operator instructions")
        
        return "For any medical emergency, please call emergency services immediately (112 in India). Don't wait for an online response."

    def handle_general_query(self, text: str) -> str:
        """Handle general health-related queries."""
        general_info = {
            "exercise": """Benefits of regular exercise:
1. Improves cardiovascular health
2. Helps maintain healthy weight
3. Reduces stress and anxiety
4. Strengthens muscles and bones
5. Improves sleep quality
Recommended: 150 minutes of moderate exercise per week.""",
            "diet": """Healthy diet guidelines:
1. Eat plenty of fruits and vegetables
2. Choose whole grains
3. Limit processed foods
4. Stay hydrated
5. Control portion sizes
6. Include lean proteins
7. Minimize sugar intake""",
            "sleep": """Good sleep habits:
1. Maintain a regular sleep schedule
2. Create a relaxing bedtime routine
3. Avoid screens before bed
4. Keep bedroom cool and dark
5. Aim for 7-9 hours of sleep
6. Avoid caffeine late in the day"""
        }
        
        for topic, info in general_info.items():
            if topic in text.lower():
                return info
        
        return "Please ask more specific health-related questions about diet, exercise, sleep, disease prevention, or specific symptoms."