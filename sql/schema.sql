-- Create patients table for MedAssistAI
-- Run this in Supabase SQL Editor

CREATE TABLE IF NOT EXISTS patients (
  id TEXT PRIMARY KEY,
  first_name TEXT NOT NULL,
  last_name TEXT NOT NULL,
  dob DATE,
  gender TEXT,
  email TEXT,
  phone TEXT,
  notes TEXT,
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Create index on email for faster lookups
CREATE INDEX IF NOT EXISTS idx_patients_email ON patients(email);

-- Create index on created_at for sorting
CREATE INDEX IF NOT EXISTS idx_patients_created_at ON patients(created_at DESC);

-- Create trigger to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
  NEW.updated_at = NOW();
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER update_patients_updated_at
  BEFORE UPDATE ON patients
  FOR EACH ROW
  EXECUTE FUNCTION update_updated_at_column();

-- Create triage_assessments table
CREATE TABLE IF NOT EXISTS triage_assessments (
  id TEXT PRIMARY KEY,
  patient_id TEXT REFERENCES patients(id) ON DELETE CASCADE,
  chief_complaint TEXT NOT NULL,
  symptoms TEXT[],
  vitals JSONB NOT NULL,
  triage_level TEXT NOT NULL CHECK (triage_level IN ('Immediate', 'Urgent', 'Delayed')),
  ai_confidence NUMERIC(5, 2),
  recommended_actions TEXT[],
  assessment_time TIMESTAMPTZ DEFAULT NOW(),
  created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_triage_patient_id ON triage_assessments(patient_id);
CREATE INDEX IF NOT EXISTS idx_triage_level ON triage_assessments(triage_level);
CREATE INDEX IF NOT EXISTS idx_triage_assessment_time ON triage_assessments(assessment_time DESC);

-- Create treatment_plans table
CREATE TABLE IF NOT EXISTS treatment_plans (
  id TEXT PRIMARY KEY,
  patient_id TEXT REFERENCES patients(id) ON DELETE CASCADE,
  diagnosis TEXT NOT NULL,
  ai_confidence NUMERIC(5, 2),
  medications JSONB,
  status TEXT DEFAULT 'Active' CHECK (status IN ('Active', 'Completed', 'Discontinued')),
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_treatment_patient_id ON treatment_plans(patient_id);
CREATE INDEX IF NOT EXISTS idx_treatment_status ON treatment_plans(status);

CREATE TRIGGER update_treatment_plans_updated_at
  BEFORE UPDATE ON treatment_plans
  FOR EACH ROW
  EXECUTE FUNCTION update_updated_at_column();

-- Create medical_images table for storing classification results
CREATE TABLE IF NOT EXISTS medical_images (
  id TEXT PRIMARY KEY,
  patient_id TEXT REFERENCES patients(id) ON DELETE CASCADE,
  image_type TEXT NOT NULL,
  image_url TEXT,
  classification_result JSONB,
  confidence NUMERIC(5, 2),
  created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_medical_images_patient_id ON medical_images(patient_id);
CREATE INDEX IF NOT EXISTS idx_medical_images_type ON medical_images(image_type);

COMMENT ON TABLE patients IS 'Main patient records';
COMMENT ON TABLE triage_assessments IS 'AI-powered triage assessments';
COMMENT ON TABLE treatment_plans IS 'Treatment plans and medications';
COMMENT ON TABLE medical_images IS 'Medical image classification results';
