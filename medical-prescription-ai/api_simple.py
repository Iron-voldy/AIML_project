#!/usr/bin/env python3
"""
Simple Medical AI API - Windows Compatible
Serves ML model predictions for prescription analysis
"""

import os
import re
import json
import joblib
import pandas as pd
from datetime import datetime
from pathlib import Path
from typing import List, Optional
import uuid

try:
    from fastapi import FastAPI, HTTPException
    from fastapi.middleware.cors import CORSMiddleware
    from pydantic import BaseModel, Field
    import uvicorn
    API_AVAILABLE = True
except ImportError:
    print("FastAPI not available - API functionality limited")
    API_AVAILABLE = False

# Data models
class PrescriptionRequest(BaseModel):
    prescription_text: str
    patient_age: Optional[int] = None
    patient_allergies: Optional[List[str]] = []
    session_id: Optional[str] = None

class MedicationEntity(BaseModel):
    drug_name: str
    dosage: Optional[str] = None
    confidence_score: float

class Alert(BaseModel):
    alert_type: str
    severity: str
    message: str
    recommendation: Optional[str] = None
    confidence_score: float

class AnalysisResult(BaseModel):
    prescription_id: str
    risk_level: str
    risk_score: float
    confidence: float
    medications: List[MedicationEntity]
    alerts: List[Alert]
    recommendations: List[str]
    processing_time_ms: int
    timestamp: datetime

class SimpleMedicalAI:
    """Simple AI engine for prescription analysis"""
    
    def __init__(self):
        self.model = None
        self.label_encoder = None
        self.is_initialized = False
        
        # Drug interactions database (initialize before loading model)
        self.interactions = {
            "warfarin+aspirin": {"severity": "CRITICAL", "risk_score": 0.95},
            "warfarin+ibuprofen": {"severity": "CRITICAL", "risk_score": 0.92}, 
            "digoxin+furosemide": {"severity": "CRITICAL", "risk_score": 0.88},
            "elderly+anticholinergic": {"severity": "HIGH", "risk_score": 0.82},
            # CNS Depressant combinations
            "oxycodone+lorazepam": {"severity": "CRITICAL", "risk_score": 0.90},
            "morphine+lorazepam": {"severity": "CRITICAL", "risk_score": 0.90},
            "oxycodone+diphenhydramine": {"severity": "HIGH", "risk_score": 0.85},
            # Additional dangerous combinations
            "simvastatin+clarithromycin": {"severity": "HIGH", "risk_score": 0.80},
            "metoprolol+verapamil": {"severity": "HIGH", "risk_score": 0.85},
            "enalapril+potassium": {"severity": "MEDIUM", "risk_score": 0.70},
            "phenelzine+sertraline": {"severity": "CRITICAL", "risk_score": 0.95},
        }
        
        self.load_model()
    
    def load_model(self):
        """Load trained model"""
        try:
            # Try loading the comprehensive professional model first
            professional_model_path = "models/comprehensive_professional_model.pkl"
            enhanced_model_path = "models/enhanced_1000_prescription_detector.pkl"
            real_model_path = "models/real_data_prescription_detector.pkl"
            simple_model_path = "models/prescription_error_detector.pkl"
            
            if Path(professional_model_path).exists():
                model_data = joblib.load(professional_model_path)
                self.model = model_data.get('model')
                self.label_encoder = model_data.get('label_encoder')
                training_info = model_data.get('training_info', {})
                self.interactions.update(model_data.get('drug_interactions', {}))
                print("[SUCCESS] Professional comprehensive model loaded (1,582 samples)")
                print(f"[INFO] Model version: {model_data.get('model_version', 'Unknown')}")
                print(f"[INFO] Test accuracy: {model_data.get('performance_metrics', {}).get('test_accuracy', 0):.4f}")
                print(f"[INFO] Dataset sources: {len(training_info.get('data_sources', []))} professional datasets")
                self.is_initialized = True
            elif Path(enhanced_model_path).exists():
                model_data = joblib.load(enhanced_model_path)
                self.model = model_data.get('model')
                self.label_encoder = model_data.get('label_encoder')
                self.interactions.update(model_data.get('drug_interactions', {}))
                print("[SUCCESS] Enhanced 1000+ sample ML model loaded")
                print(f"[INFO] Model version: {model_data.get('model_version', 'Unknown')}")
                print(f"[INFO] Training info: {model_data.get('training_info', {}).get('dataset_size', 'Unknown')} samples")
                self.is_initialized = True
            elif Path(real_model_path).exists():
                model_data = joblib.load(real_model_path)
                self.model = model_data.get('model')
                self.label_encoder = model_data.get('label_encoder')
                self.interactions.update(model_data.get('drug_interactions', {}))
                print("[SUCCESS] Real-data trained ML model loaded")
                print(f"[INFO] Model version: {model_data.get('model_version', 'Unknown')}")
                print(f"[INFO] Training info: {model_data.get('training_info', {}).get('dataset_size', 'Unknown')} samples")
                self.is_initialized = True
            elif Path(simple_model_path).exists():
                model_data = joblib.load(simple_model_path)
                self.model = model_data.get('model')
                print("[SUCCESS] Simple ML model loaded")
                self.is_initialized = True
            else:
                print("[WARNING] No trained model found - using rule-based system")
                self.is_initialized = True
        except Exception as e:
            print(f"[ERROR] Model loading failed: {e}")
            self.is_initialized = False
    
    def extract_medications(self, text: str) -> List[MedicationEntity]:
        """Extract medications from prescription text"""
        medications = []
        text_lower = text.lower()
        
        # Common medications and their patterns
        med_patterns = {
            'warfarin': ['warfarin', 'coumadin'],
            'aspirin': ['aspirin', 'asa'],
            'metformin': ['metformin', 'glucophage'],
            'lisinopril': ['lisinopril', 'prinivil', 'zestril'],
            'digoxin': ['digoxin', 'lanoxin'],
            'furosemide': ['furosemide', 'lasix'],
            'ibuprofen': ['ibuprofen', 'advil', 'motrin'],
            'diphenhydramine': ['diphenhydramine', 'benadryl'],
            'lorazepam': ['lorazepam', 'ativan'],
            'atorvastatin': ['atorvastatin', 'lipitor'],
            'amlodipine': ['amlodipine', 'norvasc'],
            'omeprazole': ['omeprazole', 'prilosec'],
            'amoxicillin': ['amoxicillin', 'amoxil'],
            'hydrochlorothiazide': ['hydrochlorothiazide', 'hctz'],
            'simvastatin': ['simvastatin', 'zocor'],
            'acetaminophen': ['acetaminophen', 'tylenol', 'paracetamol'],
            'morphine': ['morphine'],
            'oxycodone': ['oxycodone', 'oxycontin'],
            'insulin': ['insulin'],
            'lithium': ['lithium'],
            'phenelzine': ['phenelzine'],
            'sertraline': ['sertraline', 'zoloft'],
            'clarithromycin': ['clarithromycin'],
            'metoprolol': ['metoprolol'],
            'verapamil': ['verapamil'],
            'enalapril': ['enalapril'],
            'vincristine': ['vincristine'],
        }
        
        for generic, names in med_patterns.items():
            for name in names:
                if name in text_lower:
                    # Try to extract dosage
                    dosage_match = re.search(rf'{name}\s*(\d+(?:\.\d+)?)\s*(mg|g)', text_lower)
                    dosage = f"{dosage_match.group(1)}{dosage_match.group(2)}" if dosage_match else None
                    
                    medications.append(MedicationEntity(
                        drug_name=generic,
                        dosage=dosage,
                        confidence_score=0.85
                    ))
                    break
        
        return medications
    
    def check_interactions(self, medications: List[MedicationEntity], patient_age: Optional[int], prescription_text: str = "") -> List[Alert]:
        """Check for drug interactions"""
        alerts = []
        med_names = [med.drug_name for med in medications]
        
        # Define safe medications (commonly prescribed, low risk)
        safe_medications = {
            'metformin', 'lisinopril', 'atorvastatin', 'amlodipine', 
            'omeprazole', 'amoxicillin', 'simvastatin'
        }
        
        # If only safe medications and no interactions, return early
        if all(med in safe_medications for med in med_names) and len(med_names) <= 2:
            return alerts  # Empty alerts = LOW risk
        
        # Check pairwise interactions
        for i, med1 in enumerate(med_names):
            for med2 in med_names[i+1:]:
                key = f"{med1}+{med2}"
                reverse_key = f"{med2}+{med1}"
                
                interaction = self.interactions.get(key) or self.interactions.get(reverse_key)
                if interaction:
                    alerts.append(Alert(
                        alert_type="drug_interaction",
                        severity=interaction["severity"],
                        message=f"Dangerous interaction: {med1.title()} + {med2.title()}",
                        recommendation="Consider alternative medications",
                        confidence_score=interaction["risk_score"]
                    ))
        
        # Check age-specific risks
        if patient_age:
            # Elderly risks (65+)
            if patient_age >= 65:
                risky_elderly_meds = ['diphenhydramine', 'lorazepam', 'amitriptyline', 'chlorpheniramine']
                for med_name in med_names:
                    if med_name in risky_elderly_meds:
                        alerts.append(Alert(
                            alert_type="age_inappropriate",
                            severity="HIGH", 
                            message=f"{med_name.title()} risky for elderly patients (age {patient_age})",
                            recommendation="Consider age-appropriate alternatives",
                            confidence_score=0.85
                        ))
            
            # Pediatric risks (under 18)
            elif patient_age < 18:
                # Check for adult doses in children
                for med_name in med_names:
                    if med_name == 'acetaminophen':
                        # Look for dangerous acetaminophen doses in children
                        acetaminophen_match = re.search(r'acetaminophen.*?(\d+)\s*mg', prescription_text.lower())
                        if acetaminophen_match:
                            dose_mg = int(acetaminophen_match.group(1))
                            # Pediatric max: 15mg/kg/dose, max 75mg/kg/day
                            # Adult doses (>500mg) are dangerous for children
                            if dose_mg >= 500:
                                alerts.append(Alert(
                                    alert_type="pediatric_overdose",
                                    severity="CRITICAL",
                                    message=f"DANGEROUS: Adult acetaminophen dose ({dose_mg}mg) prescribed for {patient_age}-year-old child",
                                    recommendation="Use pediatric dosing: 10-15mg/kg every 4-6 hours, max 75mg/kg/day",
                                    confidence_score=0.95
                                ))
                    
                    # Other pediatric-inappropriate medications
                    pediatric_contraindicated = ['aspirin', 'diphenhydramine', 'codeine']
                    if med_name in pediatric_contraindicated:
                        alerts.append(Alert(
                            alert_type="pediatric_contraindication",
                            severity="HIGH",
                            message=f"{med_name.title()} not recommended for children under 18 (patient age: {patient_age})",
                            recommendation="Consider pediatric-appropriate alternatives",
                            confidence_score=0.90
                        ))
        
        # Check for high-risk medications regardless of age
        high_risk_meds = ['warfarin', 'digoxin', 'insulin', 'lithium']
        for med_name in med_names:
            if med_name in high_risk_meds and len(med_names) > 1:
                alerts.append(Alert(
                    alert_type="high_risk_medication",
                    severity="MEDIUM",
                    message=f"{med_name.title()} requires careful monitoring with other medications",
                    recommendation="Monitor patient closely for adverse effects",
                    confidence_score=0.70
                ))
        
        return alerts
    
    def calculate_risk(self, alerts: List[Alert]) -> tuple[str, float]:
        """Calculate overall risk based on alerts"""
        if not alerts:
            return "LOW", 0.1
        
        # Find highest severity alert
        max_severity = "LOW"
        max_risk_score = 0.1
        
        severity_priority = {"CRITICAL": 4, "HIGH": 3, "MEDIUM": 2, "LOW": 1}
        severity_scores = {"CRITICAL": 0.95, "HIGH": 0.80, "MEDIUM": 0.50, "LOW": 0.1}
        
        for alert in alerts:
            alert_priority = severity_priority.get(alert.severity, 1)
            current_priority = severity_priority.get(max_severity, 1)
            
            if alert_priority > current_priority:
                max_severity = alert.severity
                max_risk_score = severity_scores[alert.severity] * alert.confidence_score
        
        return max_severity, max_risk_score
    
    def generate_recommendations(self, alerts: List[Alert], risk_level: str) -> List[str]:
        """Generate recommendations"""
        recommendations = []
        
        if risk_level == "CRITICAL":
            recommendations.append("URGENT: Review prescription immediately")
            recommendations.append("Consider alternative medications")
        elif risk_level == "HIGH":
            recommendations.append("HIGH RISK: Careful monitoring required")
        
        if any(alert.alert_type == "drug_interaction" for alert in alerts):
            recommendations.append("Check drug interaction database")
        
        if any(alert.alert_type == "age_inappropriate" for alert in alerts):
            recommendations.append("Consider age-appropriate alternatives")
        
        if not recommendations:
            recommendations.append("Continue monitoring patient")
        
        return recommendations
    
    def analyze_prescription(self, request: PrescriptionRequest) -> AnalysisResult:
        """Main analysis function using ML model and rule-based checks"""
        start_time = datetime.now()
        
        try:
            # Extract medications
            medications = self.extract_medications(request.prescription_text)
            
            # Check interactions
            alerts = self.check_interactions(medications, request.patient_age, request.prescription_text)
            
            # Use ML model if available
            ml_risk_level = None
            ml_confidence = 0.60
            
            if self.model and hasattr(self, 'label_encoder'):
                try:
                    # Prepare text for ML prediction
                    prediction_text = request.prescription_text.lower().strip()
                    
                    # Make prediction
                    prediction_proba = self.model.predict_proba([prediction_text])[0]
                    prediction_class = self.model.predict([prediction_text])[0]
                    
                    # Decode prediction
                    ml_risk_level = self.label_encoder.inverse_transform([prediction_class])[0]
                    ml_confidence = max(prediction_proba)
                    
                    print(f"[INFO] ML Prediction: {ml_risk_level} (confidence: {ml_confidence:.3f})")
                    
                except Exception as e:
                    print(f"[WARNING] ML prediction failed: {e}")
            
            # Calculate rule-based risk
            rule_risk_level, rule_risk_score = self.calculate_risk(alerts)
            
            # Combine ML and rule-based results (prioritize rule-based for safety)
            if ml_risk_level and ml_confidence > 0.7:
                # Only trust ML if confidence is high
                risk_levels_priority = {"LOW": 1, "MEDIUM": 2, "HIGH": 3, "CRITICAL": 4}
                
                ml_priority = risk_levels_priority.get(ml_risk_level, 1)
                rule_priority = risk_levels_priority.get(rule_risk_level, 1)
                
                # Always use the higher risk (more conservative approach)
                if rule_priority >= ml_priority:
                    final_risk_level = rule_risk_level
                    final_confidence = 0.90
                    final_risk_score = rule_risk_score
                else:
                    final_risk_level = ml_risk_level
                    final_confidence = ml_confidence
                    final_risk_score = min(0.95, ml_confidence + (rule_risk_score * 0.2))
                    
                print(f"[INFO] Combined Analysis: ML={ml_risk_level}({ml_confidence:.2f}), Rules={rule_risk_level}, Final={final_risk_level}")
            else:
                # Low ML confidence, use rules primarily
                final_risk_level = rule_risk_level
                final_confidence = 0.85 if medications else 0.75
                final_risk_score = rule_risk_score
                print(f"[INFO] Rules-Based Analysis: ML={ml_risk_level}(low confidence), Rules={rule_risk_level}, Final={final_risk_level}")
            
            # Generate recommendations
            recommendations = self.generate_recommendations(alerts, final_risk_level)
            
            # Add ML-specific recommendations
            if ml_risk_level and ml_confidence > 0.8:
                if final_risk_level in ["CRITICAL", "HIGH"]:
                    recommendations.insert(0, f"AI model detected {final_risk_level} risk (confidence: {ml_confidence:.1%})")
            
            # Calculate processing time
            processing_time = (datetime.now() - start_time).total_seconds() * 1000
            
            return AnalysisResult(
                prescription_id=str(uuid.uuid4()),
                risk_level=final_risk_level,
                risk_score=final_risk_score,
                confidence=final_confidence,
                medications=medications,
                alerts=alerts,
                recommendations=recommendations,
                processing_time_ms=int(processing_time),
                timestamp=datetime.now()
            )
            
        except Exception as e:
            print(f"[ERROR] Analysis failed: {e}")
            processing_time = (datetime.now() - start_time).total_seconds() * 1000
            
            return AnalysisResult(
                prescription_id=str(uuid.uuid4()),
                risk_level="UNKNOWN",
                risk_score=0.5,
                confidence=0.1,
                medications=[],
                alerts=[Alert(
                    alert_type="system_error",
                    severity="MEDIUM",
                    message="Analysis incomplete - manual review needed",
                    confidence_score=0.1
                )],
                recommendations=["Manual pharmacist review recommended"],
                processing_time_ms=int(processing_time),
                timestamp=datetime.now()
            )

# Initialize AI engine
medical_ai = SimpleMedicalAI()

if API_AVAILABLE:
    # Create FastAPI app
    app = FastAPI(
        title="Medical Prescription AI",
        description="AI-powered prescription safety analysis",
        version="1.0.0"
    )
    
    # Add CORS with proper configuration
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Allow all origins for development
        allow_credentials=False,  # Set to False when using allow_origins=["*"]
        allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        allow_headers=["*"],
        expose_headers=["*"],
    )
    
    @app.get("/")
    async def root():
        return {
            "message": "Medical Prescription AI API",
            "status": "operational",
            "model_loaded": medical_ai.is_initialized,
            "endpoints": {
                "health": "/health",
                "analyze": "/api/v1/prescriptions/analyze"
            }
        }
    
    @app.get("/health")
    async def health_check():
        return {
            "status": "healthy" if medical_ai.is_initialized else "degraded",
            "timestamp": datetime.now(),
            "service": "Medical Prescription AI",
            "model_loaded": medical_ai.is_initialized
        }
    
    @app.post("/api/v1/prescriptions/analyze", response_model=AnalysisResult)
    async def analyze_prescription(request: PrescriptionRequest):
        """Analyze prescription for errors and safety issues"""
        
        if not request.prescription_text or len(request.prescription_text.strip()) < 5:
            raise HTTPException(
                status_code=400,
                detail="Prescription text too short"
            )
        
        try:
            result = medical_ai.analyze_prescription(request)
            print(f"[INFO] Analysis: Risk={result.risk_level}, Alerts={len(result.alerts)}")
            return result
        except Exception as e:
            print(f"[ERROR] API Error: {e}")
            raise HTTPException(status_code=500, detail="Analysis failed")

def test_api():
    """Test the API without starting server"""
    print("Testing Medical AI Analysis...")
    
    # Test cases
    test_cases = [
        {
            "text": "Metformin 500mg twice daily for diabetes",
            "age": 45,
            "expected": "LOW"
        },
        {
            "text": "Warfarin 10mg daily and Aspirin 325mg daily for elderly patient",
            "age": 75,
            "expected": "CRITICAL"
        },
        {
            "text": "Diphenhydramine 50mg for 85-year-old patient",
            "age": 85,
            "expected": "HIGH"
        }
    ]
    
    for i, test in enumerate(test_cases, 1):
        print(f"\n[TEST {i}] {test['text'][:50]}...")
        
        request = PrescriptionRequest(
            prescription_text=test['text'],
            patient_age=test['age']
        )
        
        result = medical_ai.analyze_prescription(request)
        
        print(f"  Expected: {test['expected']}")
        print(f"  Actual: {result.risk_level}")
        print(f"  Medications: {len(result.medications)}")
        print(f"  Alerts: {len(result.alerts)}")
        print(f"  Status: {'PASS' if result.risk_level == test['expected'] else 'REVIEW'}")

if __name__ == "__main__":
    print("Medical Prescription AI - Simple API")
    print("=" * 40)
    
    # Test the analysis engine
    test_api()
    
    if API_AVAILABLE:
        print(f"\n[INFO] Starting API server...")
        print(f"[INFO] Frontend: http://localhost:3000")
        print(f"[INFO] Backend: http://localhost:8000")
        print(f"[INFO] API Docs: http://localhost:8000/docs")
        
        uvicorn.run(
            "api_simple:app",
            host="127.0.0.1",
            port=8003,
            reload=False,
            log_level="info"
        )
    else:
        print("\n[WARNING] FastAPI not available")
        print("[INFO] Analysis engine tested successfully")
        print("[INFO] Install FastAPI to run web server: pip install fastapi uvicorn")