# MedAssistAI Setup Guide

## 1. Database Setup (Supabase)

### Run SQL Schema
1. Go to your Supabase project dashboard
2. Navigate to **SQL Editor**
3. Copy the contents of `sql/schema.sql`
4. Run the SQL script

This will create:
- `patients` table
- `triage_assessments` table  
- `treatment_plans` table
- `medical_images` table
- Indexes and triggers

### Seed Demo Data
```powershell
# Using Node.js seeder
node scripts/seed_supabase.js

# OR using TypeScript
npx ts-node scripts/seed_supabase.ts
```

## 2. Backend Setup

### Install Python Dependencies
```powershell
# Activate virtual environment (if you have one)
.\venv\Scripts\Activate.ps1

# Install requirements
pip install -r requirements.txt
```

### Configure Environment
Make sure `.env.local` has your Supabase credentials:
```bash
NEXT_PUBLIC_SUPABASE_URL=https://your-project.supabase.co
NEXT_PUBLIC_SUPABASE_ANON_KEY=your-anon-key
```

The backend will read these from environment or use dotenv.

### Run Backend API
```powershell
# From project root
python backend_api.py
```

API will run at: **http://localhost:8503**

### Test Endpoints
```powershell
# Health check
curl http://localhost:8503/

# Get available tasks
curl http://localhost:8503/api/tasks

# Get patients (requires DB setup)
curl http://localhost:8503/api/patients
```

## 3. Frontend Setup

### Install Dependencies
```powershell
cd Pandas
npm install
```

### Configure Environment
Create `.env.local` in `Pandas/`:
```bash
VITE_API_URL=http://localhost:8503
VITE_SUPABASE_URL=https://your-project.supabase.co
VITE_SUPABASE_ANON_KEY=your-anon-key
```

### Run Frontend
```powershell
npm run dev
```

Frontend will run at: **http://localhost:5173**

## 4. Test ML Model Integration

### Upload Test Image
1. Start backend: `python backend_api.py`
2. Use curl or Postman:

```powershell
# Example with curl (Windows)
curl -X POST http://localhost:8503/api/predict `
  -F "image=@path/to/medical_image.jpg" `
  -F "task=Blood Cell Classification"
```

### Available Tasks
- Blood Cell Classification
- Pneumonia Detection
- Skin Lesion Detection
- Retina Disease Classification
- Breast Cancer Classification

## 5. Full Stack Test

### Start Everything
```powershell
# Terminal 1: Backend
python backend_api.py

# Terminal 2: Frontend
cd Pandas
npm run dev
```

### Test Flow
1. Open http://localhost:5173
2. Login (use mock credentials)
3. Navigate to Patients page - should load from database
4. Try Dashboard, Triage, Treatment pages

## Troubleshooting

### Backend won't start
- Check Python version (3.8+)
- Verify onnxruntime installed: `pip list | Select-String onnx`
- Check ONNX models exist in `MedicalImageClassifier/onnx_models/`

### Frontend can't connect
- Verify backend running on port 8503
- Check CORS in browser console
- Verify VITE_API_URL in `.env.local`

### Database errors
- Check Supabase credentials
- Verify schema created (run `sql/schema.sql`)
- Check table names match code

### Model prediction errors
- Verify ONNX models downloaded
- Check image format (JPG/PNG)
- Try different image sizes

## API Documentation

### Patients
- `GET /api/patients` - List all patients
- `POST /api/patients` - Create patient
- `GET /api/patients/{id}` - Get patient details

### Triage
- `POST /api/triage` - Create triage assessment
- `GET /api/triage/{patient_id}` - Get patient triage history

### Treatment
- `POST /api/treatment` - Create treatment plan
- `GET /api/treatment/{patient_id}` - Get patient treatments

### ML Prediction
- `POST /api/predict` - Classify medical image
- `GET /api/tasks` - List available tasks

## Production Deployment

### Backend
- Deploy to: Railway, Render, or AWS Lambda
- Update CORS allowed origins
- Use environment variables for secrets

### Frontend
- Deploy to: Vercel or Netlify
- Update VITE_API_URL to production backend
- Enable build optimizations

### Database
- Supabase is already cloud-hosted
- Enable Row Level Security (RLS) for production
- Add proper authentication
