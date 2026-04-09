from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import numpy as np
from PIL import Image
import io
import os
import json
import onnxruntime as ort
from datetime import datetime
import uuid
from dotenv import load_dotenv

# Load environment variables from .env.local
env_path = os.path.join(os.path.dirname(__file__), '.env.local')
if os.path.exists(env_path):
    load_dotenv(env_path)
    print(f"✅ Loaded environment from {env_path}")
else:
    print(f"⚠️  .env.local not found at {env_path}")

# Supabase setup
try:
    from supabase import create_client, Client
    SUPABASE_URL = os.getenv("NEXT_PUBLIC_SUPABASE_URL", "")
    SUPABASE_KEY = os.getenv("NEXT_PUBLIC_SUPABASE_ANON_KEY", "")
    
    if SUPABASE_URL and SUPABASE_KEY:
        supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
        print(f"✅ Supabase configured: {SUPABASE_URL}")
    else:
        supabase = None
        print("⚠️  Supabase credentials not found in environment")
except ImportError:
    print("⚠️  supabase-py not installed. Database features disabled.")
    supabase = None

app = FastAPI(title="MedAssistAI Backend API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load model info
model_info_path = os.path.join(os.path.dirname(__file__), "MedicalImageClassifier", "utils", "model_info.json")
with open(model_info_path, 'r') as f:
    MODEL_INFO = json.load(f)

# Cache for loaded ONNX models
LOADED_MODELS = {}

# Pydantic models for API
class PatientCreate(BaseModel):
    first_name: str
    last_name: str
    dob: Optional[str] = None
    gender: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    notes: Optional[str] = None

class TriageAssessment(BaseModel):
    patient_id: str
    chief_complaint: str
    symptoms: List[str]
    vitals: Dict[str, Any]

class TreatmentPlan(BaseModel):
    patient_id: str
    diagnosis: str
    medications: List[Dict[str, Any]]

# Helper functions
def load_onnx_model(model_path: str):
    """Load ONNX model and cache it"""
    if model_path not in LOADED_MODELS:
        full_path = os.path.join(os.path.dirname(__file__), "MedicalImageClassifier", model_path)
        if not os.path.exists(full_path):
            raise FileNotFoundError(f"Model not found: {full_path}")
        LOADED_MODELS[model_path] = ort.InferenceSession(full_path)
    return LOADED_MODELS[model_path]

def preprocess_image(image: Image.Image, target_size: int = 224) -> np.ndarray:
    """Preprocess image for ONNX model"""
    # Resize to target size
    image = image.resize((target_size, target_size))
    
    # Convert to RGB if needed
    if image.mode != 'RGB':
        image = image.convert('RGB')
    
    # Convert to numpy array and normalize
    image_array = np.array(image).astype(np.float32) / 255.0
    
    # Transpose to CHW format (channels first)
    image_array = np.transpose(image_array, (2, 0, 1))
    
    # Add batch dimension
    image_array = np.expand_dims(image_array, axis=0)
    
    return image_array

def get_llm_analysis(task_name: str, class_id: int, confidence: float, model_info: dict) -> tuple:
    """Generate detailed medical analysis"""
    try:
        # Get class information
        class_info = model_info[task_name]["class_info"][str(class_id)]
        class_name = class_info["class"]
        class_desc = class_info["desc"]
        
        # Generate confidence statement
        if confidence > 95:
            confidence_statement = "The model has very high confidence in this diagnosis."
        elif confidence > 85:
            confidence_statement = "The model has high confidence in this diagnosis."
        elif confidence > 70:
            confidence_statement = "The model has moderate confidence in this diagnosis."
        else:
            confidence_statement = "The model has low confidence. Consider additional testing or expert consultation."
        
        analysis = f"{class_desc}\n\n{confidence_statement}"
        
        return class_name, analysis
    except Exception as e:
        print(f"Error generating analysis: {str(e)}")
        return f"Class {class_id}", "Unable to generate detailed analysis."

# API Endpoints

@app.get("/")
def root():
    return {
        "message": "MedAssistAI Backend API",
        "version": "1.0.0",
        "endpoints": {
            "patients": "/api/patients",
            "triage": "/api/triage",
            "treatment": "/api/treatment",
            "predict": "/api/predict",
            "tasks": "/api/tasks"
        }
    }

@app.get("/api/tasks")
def get_available_tasks():
    """Get list of available medical imaging tasks"""
    tasks = []
    for task_name, task_data in MODEL_INFO.items():
        tasks.append({
            "name": task_name,
            "model": task_data["model_name"],
            "classes": len(task_data.get("class_info", {}))
        })
    return {"tasks": tasks}

@app.post("/api/predict")
async def predict_image(image: UploadFile = File(...), task: str = Form(...)):
    """
    Classify medical image using ONNX model
    """
    try:
        # Find matching task
        task_key = None
        for key in MODEL_INFO.keys():
            if task.lower() in key.lower() or key.lower() in task.lower():
                task_key = key
                break
        
        if not task_key:
            raise HTTPException(status_code=400, detail=f"Unknown task: {task}")
        
        task_data = MODEL_INFO[task_key]
        
        # Load model
        model = load_onnx_model(task_data["model_path"])
        
        # Read and preprocess image
        contents = await image.read()
        img = Image.open(io.BytesIO(contents))
        img_array = preprocess_image(img)
        
        # Run inference
        input_name = model.get_inputs()[0].name
        output_name = model.get_outputs()[0].name
        outputs = model.run([output_name], {input_name: img_array})
        
        # Get predictions
        logits = outputs[0][0]
        probabilities = np.exp(logits) / np.sum(np.exp(logits))
        predicted_class = int(np.argmax(probabilities))
        confidence = float(probabilities[predicted_class] * 100)
        
        # Generate analysis
        class_name, analysis = get_llm_analysis(task_key, predicted_class, confidence, MODEL_INFO)
        
        return {
            "success": True,
            "task": task_key,
            "class_name": class_name,
            "class_id": predicted_class,
            "confidence": round(confidence, 2),
            "analysis": analysis,
            "probabilities": {
                str(i): round(float(p * 100), 2) 
                for i, p in enumerate(probabilities)
            }
        }
        
    except Exception as e:
        print(f"Error in prediction: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Patient endpoints
@app.get("/api/patients")
async def get_patients():
    """Get all patients"""
    if not supabase:
        raise HTTPException(status_code=503, detail="Database not configured")
    
    try:
        response = supabase.table("patients").select("*").order("created_at", desc=True).execute()
        return {"patients": response.data}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/patients")
async def create_patient(patient: PatientCreate):
    """Create new patient"""
    if not supabase:
        raise HTTPException(status_code=503, detail="Database not configured")
    
    try:
        patient_data = patient.dict()
        patient_data["id"] = f"patt-{uuid.uuid4().hex[:8]}"
        patient_data["created_at"] = datetime.utcnow().isoformat()
        
        response = supabase.table("patients").insert(patient_data).execute()
        return {"success": True, "patient": response.data[0]}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/patients/{patient_id}")
async def get_patient(patient_id: str):
    """Get patient by ID"""
    if not supabase:
        raise HTTPException(status_code=503, detail="Database not configured")
    
    try:
        response = supabase.table("patients").select("*").eq("id", patient_id).execute()
        if not response.data:
            raise HTTPException(status_code=404, detail="Patient not found")
        return {"patient": response.data[0]}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Triage endpoints
@app.post("/api/triage")
async def create_triage_assessment(assessment: TriageAssessment):
    """Create AI-powered triage assessment"""
    if not supabase:
        raise HTTPException(status_code=503, detail="Database not configured")
    
    try:
        # AI triage logic (simplified)
        vitals = assessment.vitals
        
        # Calculate triage level based on vitals
        critical_signs = 0
        if vitals.get("heartRate", 0) > 120 or vitals.get("heartRate", 0) < 50:
            critical_signs += 1
        if vitals.get("oxygenSaturation", 100) < 90:
            critical_signs += 2
        if vitals.get("temperature", 37) > 39:
            critical_signs += 1
        
        if critical_signs >= 2:
            triage_level = "Immediate"
            confidence = 92.5
        elif critical_signs == 1:
            triage_level = "Urgent"
            confidence = 87.3
        else:
            triage_level = "Delayed"
            confidence = 85.0
        
        triage_data = {
            "id": f"triage-{uuid.uuid4().hex[:8]}",
            "patient_id": assessment.patient_id,
            "chief_complaint": assessment.chief_complaint,
            "symptoms": assessment.symptoms,
            "vitals": vitals,
            "triage_level": triage_level,
            "ai_confidence": confidence,
            "recommended_actions": ["Monitor vitals", "Conduct full assessment"],
            "assessment_time": datetime.utcnow().isoformat()
        }
        
        response = supabase.table("triage_assessments").insert(triage_data).execute()
        return {"success": True, "assessment": response.data[0]}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/triage/{patient_id}")
async def get_patient_triage(patient_id: str):
    """Get triage assessments for patient"""
    if not supabase:
        raise HTTPException(status_code=503, detail="Database not configured")
    
    try:
        response = supabase.table("triage_assessments").select("*").eq("patient_id", patient_id).order("assessment_time", desc=True).execute()
        return {"assessments": response.data}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Treatment endpoints
@app.post("/api/treatment")
async def create_treatment_plan(plan: TreatmentPlan):
    """Create treatment plan"""
    if not supabase:
        raise HTTPException(status_code=503, detail="Database not configured")
    
    try:
        plan_data = {
            "id": f"treatment-{uuid.uuid4().hex[:8]}",
            "patient_id": plan.patient_id,
            "diagnosis": plan.diagnosis,
            "medications": plan.medications,
            "ai_confidence": 88.5,
            "status": "Active",
            "created_at": datetime.utcnow().isoformat()
        }
        
        response = supabase.table("treatment_plans").insert(plan_data).execute()
        return {"success": True, "plan": response.data[0]}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/treatment/{patient_id}")
async def get_patient_treatments(patient_id: str):
    """Get treatment plans for patient"""
    if not supabase:
        raise HTTPException(status_code=503, detail="Database not configured")
    
    try:
        response = supabase.table("treatment_plans").select("*").eq("patient_id", patient_id).order("created_at", desc=True).execute()
        return {"plans": response.data}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/treatment")
async def get_all_treatments():
    """Get all treatment plans"""
    if not supabase:
        raise HTTPException(status_code=503, detail="Database not configured")
    
    try:
        response = supabase.table("treatment_plans").select("*").order("created_at", desc=True).execute()
        return {"plans": response.data}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/triage")
async def get_all_triage():
    """Get all triage assessments"""
    if not supabase:
        raise HTTPException(status_code=503, detail="Database not configured")
    
    try:
        response = supabase.table("triage_assessments").select("*").order("assessment_time", desc=True).execute()
        return {"assessments": response.data}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/dashboard/stats")
async def get_dashboard_stats():
    """Get dashboard statistics"""
    if not supabase:
        raise HTTPException(status_code=503, detail="Database not configured")
    
    try:
        # Get counts
        patients_response = supabase.table("patients").select("*", count='exact').execute()
        triage_response = supabase.table("triage_assessments").select("*", count='exact').execute()
        treatment_response = supabase.table("treatment_plans").select("*", count='exact').execute()
        
        # Count critical cases (Immediate triage level)
        critical_cases = sum(1 for t in triage_response.data if t.get("triage_level") == "Immediate")
        
        # Triage distribution
        triage_distribution = {"Immediate": 0, "Urgent": 0, "Delayed": 0}
        for t in triage_response.data:
            level = t.get("triage_level", "Delayed")
            if level in triage_distribution:
                triage_distribution[level] += 1
        
        return {
            "total_patients": len(patients_response.data),
            "critical_cases": critical_cases,
            "total_triage": len(triage_response.data),
            "total_treatments": len(treatment_response.data),
            "triage_distribution": triage_distribution,
            "avg_wait_time": "18 min"  # Placeholder for now
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    print("\n" + "="*60)
    print("🚀 Starting MedAssistAI Backend API")
    print("="*60)
    print(f"📍 API will be available at: http://localhost:8503")
    print(f"📚 API documentation at: http://localhost:8503/docs")
    print(f"🔌 Supabase connected: {supabase is not None}")
    print(f"🤖 ONNX models location: MedicalImageClassifier/onnx_models/")
    print("="*60 + "\n")
    uvicorn.run("backend_api:app", host="0.0.0.0", port=8503, reload=True)
