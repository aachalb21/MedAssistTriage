#!/usr/bin/env python3
"""
Seed the Supabase database with triage and treatment data
"""
from supabase import create_client
import os
from dotenv import load_dotenv
from datetime import datetime, timedelta
import random

# Load environment variables
load_dotenv('.env.local')

url = os.getenv('NEXT_PUBLIC_SUPABASE_URL')
key = os.getenv('NEXT_PUBLIC_SUPABASE_ANON_KEY')

print(f"🔌 Connecting to Supabase: {url}")

# Create Supabase client
supabase = create_client(url, key)

# Get patients
patients_response = supabase.table('patients').select('*').execute()
patients = patients_response.data

print(f"📊 Found {len(patients)} patients in database")

# Create triage assessments for some patients
triage_assessments = []
symptoms_options = [
    ["chest pain", "shortness of breath"],
    ["fever", "cough"],
    ["abdominal pain", "nausea"],
    ["headache", "dizziness"],
    ["back pain", "numbness"]
]

complaints = [
    "Chest pain radiating to left arm",
    "Severe headache with vision changes",
    "Difficulty breathing",
    "Abdominal pain and vomiting",
    "High fever and chills"
]

# Create 5-7 triage assessments
for i, patient in enumerate(patients[:7]):
    triage_level = random.choice(['Immediate', 'Urgent', 'Delayed'])
    
    # Adjust vitals based on triage level
    if triage_level == 'Immediate':
        hr = random.randint(110, 140)
        spo2 = random.randint(85, 92)
        temp = random.uniform(38.5, 40.0)
    elif triage_level == 'Urgent':
        hr = random.randint(90, 110)
        spo2 = random.randint(92, 96)
        temp = random.uniform(37.5, 38.5)
    else:
        hr = random.randint(60, 90)
        spo2 = random.randint(96, 100)
        temp = random.uniform(36.5, 37.5)
    
    assessment = {
        "id": f"triage-{i+1:04d}",
        "patient_id": patient['id'],
        "chief_complaint": random.choice(complaints),
        "symptoms": random.choice(symptoms_options),
        "vitals": {
            "heartRate": hr,
            "bloodPressure": f"{random.randint(110, 160)}/{random.randint(70, 100)}",
            "temperature": round(temp, 1),
            "oxygenSaturation": spo2,
            "respiratoryRate": random.randint(12, 24)
        },
        "triage_level": triage_level,
        "ai_confidence": round(random.uniform(85.0, 98.0), 2),
        "recommended_actions": ["Monitor vitals", "Conduct full assessment", "Prepare for examination"],
        "assessment_time": (datetime.now() - timedelta(minutes=random.randint(10, 120))).isoformat()
    }
    triage_assessments.append(assessment)

print(f"📝 Creating {len(triage_assessments)} triage assessments...")

try:
    triage_result = supabase.table('triage_assessments').upsert(triage_assessments).execute()
    print(f"✅ Successfully added {len(triage_result.data)} triage assessments!")
except Exception as e:
    print(f"❌ Error adding triage: {e}")

# Create treatment plans for some patients
treatment_plans = []
diagnoses = [
    "Acute Myocardial Infarction",
    "Pneumonia",
    "Gastroenteritis",
    "Migraine",
    "Musculoskeletal Injury"
]

medications_options = [
    [
        {"name": "Aspirin", "dosage": "325 mg", "frequency": "Once daily", "duration": "Ongoing"},
        {"name": "Lisinopril", "dosage": "10 mg", "frequency": "Once daily", "duration": "30 days"}
    ],
    [
        {"name": "Amoxicillin", "dosage": "500 mg", "frequency": "3 times daily", "duration": "10 days"},
        {"name": "Ibuprofen", "dosage": "400 mg", "frequency": "As needed", "duration": "7 days"}
    ],
    [
        {"name": "Ondansetron", "dosage": "4 mg", "frequency": "Every 8 hours", "duration": "3 days"},
        {"name": "Oral Rehydration", "dosage": "As needed", "frequency": "Continuous", "duration": "Until resolved"}
    ]
]

# Create 4-6 treatment plans
for i, patient in enumerate(patients[:6]):
    plan = {
        "id": f"treatment-{i+1:04d}",
        "patient_id": patient['id'],
        "diagnosis": random.choice(diagnoses),
        "medications": random.choice(medications_options),
        "ai_confidence": round(random.uniform(85.0, 95.0), 2),
        "status": random.choice(['Active', 'Active', 'Active', 'Completed']),
        "created_at": (datetime.now() - timedelta(hours=random.randint(1, 48))).isoformat()
    }
    treatment_plans.append(plan)

print(f"💊 Creating {len(treatment_plans)} treatment plans...")

try:
    treatment_result = supabase.table('treatment_plans').upsert(treatment_plans).execute()
    print(f"✅ Successfully added {len(treatment_result.data)} treatment plans!")
    
    print("\n" + "="*60)
    print("✅ Database seeding complete!")
    print("="*60)
    print(f"📊 Patients: {len(patients)}")
    print(f"🚑 Triage Assessments: {len(triage_assessments)}")
    print(f"💊 Treatment Plans: {len(treatment_plans)}")
    print("="*60)
    
except Exception as e:
    print(f"❌ Error adding treatments: {e}")
