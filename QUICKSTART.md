# 🚀 MedAssistAI - Quick Start Guide

## 📋 Prerequisites
- Python 3.8+ installed
- Node.js 16+ and npm installed
- Supabase account (free tier works)

## ⚡ 5-Minute Setup

### Step 1: Database Setup (2 minutes)
1. Login to your Supabase project at https://supabase.com
2. Go to **SQL Editor** → **New Query**
3. Copy and paste the entire contents of `sql/schema.sql`
4. Click **Run** (creates 4 tables with indexes)

### Step 2: Environment Configuration (1 minute)
1. Get your Supabase credentials:
   - Go to **Project Settings** → **API**
   - Copy your **Project URL**
   - Copy your **anon/public key**

2. Update `.env.local` in project root:
```bash
NEXT_PUBLIC_SUPABASE_URL=https://YOUR-PROJECT.supabase.co
NEXT_PUBLIC_SUPABASE_ANON_KEY=YOUR-ANON-KEY-HERE
```

3. Update `Pandas/.env.local`:
```bash
VITE_API_URL=http://localhost:8503
VITE_SUPABASE_URL=https://YOUR-PROJECT.supabase.co
VITE_SUPABASE_ANON_KEY=YOUR-ANON-KEY-HERE
```

### Step 3: Install Dependencies (2 minutes)

**Backend:**
```powershell
cd 'C:\Users\ommit\Downloads\aiml\AIML MINI'
pip install fastapi uvicorn python-multipart pydantic pillow numpy onnxruntime supabase python-dotenv requests
```

**Frontend:**
```powershell
cd Pandas
npm install
```

### Step 4: Seed Demo Data (30 seconds)
```powershell
# In project root
node scripts/seed_supabase.js
```

### Step 5: Run Everything (30 seconds)

**Terminal 1 - Backend:**
```powershell
cd 'C:\Users\ommit\Downloads\aiml\AIML MINI'
python backend_api.py
```
✅ Backend runs at: http://localhost:8503

**Terminal 2 - Frontend:**
```powershell
cd Pandas
npm run dev
```
✅ Frontend runs at: http://localhost:5173

---

## 🎉 You're Done!

### Test It:
1. Open http://localhost:5173
2. Login (any credentials work in demo mode)
3. Navigate to **Patients** page
4. You should see the seeded patient data!

### API Documentation:
Visit http://localhost:8503/docs for interactive API docs

---

## 📊 What You Can Do Now

### Frontend Features:
✅ Dashboard with analytics
✅ Patient management
✅ AI-powered triage
✅ Treatment plans
✅ Resource tracking

### Backend Features:
✅ Medical image classification (5 models)
✅ Patient CRUD operations
✅ Triage assessments
✅ Treatment plan management
✅ Real-time database integration

---

## 🔥 Quick Tests

### Test Backend Health:
```powershell
curl http://localhost:8503/
```

### Test ML Models:
```powershell
curl http://localhost:8503/api/tasks
```

### Test Patients API:
```powershell
curl http://localhost:8503/api/patients
```

---

## ⚠️ Troubleshooting

### "Supabase not configured"
- Check your `.env.local` has real credentials (not demo values)
- Make sure URL starts with `https://`

### "ONNX models not found"
- Verify `MedicalImageClassifier/onnx_models/` exists
- Check all 5 `.onnx` files are present

### Frontend can't connect
- Verify backend running on port 8503
- Check `VITE_API_URL` in frontend `.env.local`

---

## 📚 Next Steps

1. **Customize:** Update patient fields, add new features
2. **Deploy:** Follow `SETUP.md` for production deployment
3. **Test ML:** Upload medical images via API docs
4. **Expand:** Add authentication, more AI features

---

**Need Help?** Check `INTEGRATION_COMPLETE.md` for full documentation!
