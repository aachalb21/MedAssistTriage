#!/usr/bin/env python3
"""
Seed the Supabase database with patient data
"""
from supabase import create_client
import os
import json
from dotenv import load_dotenv

# Load environment variables
load_dotenv('.env.local')

url = os.getenv('NEXT_PUBLIC_SUPABASE_URL')
key = os.getenv('NEXT_PUBLIC_SUPABASE_ANON_KEY')

print(f"🔌 Connecting to Supabase: {url}")

# Create Supabase client
supabase = create_client(url, key)

# Load patient data
with open('data/patients.json', 'r') as f:
    patients = json.load(f)

print(f"📊 Loading {len(patients)} patients...")

try:
    # Insert patients (upsert to avoid duplicates)
    result = supabase.table('patients').upsert(patients).execute()
    
    print(f"✅ Successfully added {len(result.data)} patients to database!")
    print("\n📋 Inserted patients:")
    for patient in result.data:
        print(f"  - {patient['first_name']} {patient['last_name']} (ID: {patient['id']})")
    
    # Verify by counting
    count_result = supabase.table('patients').select('*', count='exact').execute()
    print(f"\n✅ Total patients in database: {len(count_result.data)}")
    
except Exception as e:
    print(f"❌ Error: {e}")
    raise
