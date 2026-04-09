// API service for MedAssistAI backend
const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8503';

export interface Patient {
  id: string;
  first_name: string;
  last_name: string;
  dob?: string;
  gender?: string;
  email?: string;
  phone?: string;
  notes?: string;
  created_at?: string;
}

export interface TriageAssessment {
  id?: string;
  patient_id: string;
  chief_complaint: string;
  symptoms: string[];
  vitals: {
    heartRate: number;
    bloodPressure: string;
    temperature: number;
    oxygenSaturation: number;
    respiratoryRate: number;
  };
  triage_level?: string;
  ai_confidence?: number;
  recommended_actions?: string[];
}

export interface TreatmentPlan {
  id?: string;
  patient_id: string;
  diagnosis: string;
  medications: Array<{
    name: string;
    dosage: string;
    frequency: string;
    duration: string;
  }>;
  ai_confidence?: number;
  status?: string;
}

export interface PredictionResult {
  success: boolean;
  task: string;
  class_name: string;
  class_id: number;
  confidence: number;
  analysis: string;
  probabilities: Record<string, number>;
}

class APIService {
  private baseUrl: string;

  constructor(baseUrl: string = API_BASE_URL) {
    this.baseUrl = baseUrl;
  }

  // Patient endpoints
  async getPatients(): Promise<Patient[]> {
    const response = await fetch(`${this.baseUrl}/api/patients`);
    if (!response.ok) throw new Error('Failed to fetch patients');
    const data = await response.json();
    return data.patients;
  }

  async getPatient(id: string): Promise<Patient> {
    const response = await fetch(`${this.baseUrl}/api/patients/${id}`);
    if (!response.ok) throw new Error('Failed to fetch patient');
    const data = await response.json();
    return data.patient;
  }

  async createPatient(patient: Omit<Patient, 'id' | 'created_at'>): Promise<Patient> {
    const response = await fetch(`${this.baseUrl}/api/patients`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(patient),
    });
    if (!response.ok) throw new Error('Failed to create patient');
    const data = await response.json();
    return data.patient;
  }

  // Triage endpoints
  async createTriageAssessment(assessment: TriageAssessment): Promise<TriageAssessment> {
    const response = await fetch(`${this.baseUrl}/api/triage`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(assessment),
    });
    if (!response.ok) throw new Error('Failed to create triage assessment');
    const data = await response.json();
    return data.assessment;
  }

  async getPatientTriage(patientId: string): Promise<TriageAssessment[]> {
    const response = await fetch(`${this.baseUrl}/api/triage/${patientId}`);
    if (!response.ok) throw new Error('Failed to fetch triage assessments');
    const data = await response.json();
    return data.assessments;
  }

  // Treatment endpoints
  async createTreatmentPlan(plan: TreatmentPlan): Promise<TreatmentPlan> {
    const response = await fetch(`${this.baseUrl}/api/treatment`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(plan),
    });
    if (!response.ok) throw new Error('Failed to create treatment plan');
    const data = await response.json();
    return data.plan;
  }

  async getPatientTreatments(patientId: string): Promise<TreatmentPlan[]> {
    const response = await fetch(`${this.baseUrl}/api/treatment/${patientId}`);
    if (!response.ok) throw new Error('Failed to fetch treatment plans');
    const data = await response.json();
    return data.plans;
  }

  async getAllTreatments(): Promise<TreatmentPlan[]> {
    const response = await fetch(`${this.baseUrl}/api/treatment`);
    if (!response.ok) throw new Error('Failed to fetch treatment plans');
    const data = await response.json();
    return data.plans;
  }

  async getAllTriage(): Promise<TriageAssessment[]> {
    const response = await fetch(`${this.baseUrl}/api/triage`);
    if (!response.ok) throw new Error('Failed to fetch triage assessments');
    const data = await response.json();
    return data.assessments;
  }

  async getDashboardStats(): Promise<any> {
    const response = await fetch(`${this.baseUrl}/api/dashboard/stats`);
    if (!response.ok) throw new Error('Failed to fetch dashboard stats');
    return await response.json();
  }

  // Medical image prediction
  async predictImage(imageFile: File, task: string): Promise<PredictionResult> {
    const formData = new FormData();
    formData.append('image', imageFile);
    formData.append('task', task);

    const response = await fetch(`${this.baseUrl}/api/predict`, {
      method: 'POST',
      body: formData,
    });
    
    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Prediction failed');
    }
    
    return await response.json();
  }

  // Get available tasks
  async getAvailableTasks(): Promise<Array<{ name: string; model: string; classes: number }>> {
    const response = await fetch(`${this.baseUrl}/api/tasks`);
    if (!response.ok) throw new Error('Failed to fetch tasks');
    const data = await response.json();
    return data.tasks;
  }

  // Health check
  async healthCheck(): Promise<boolean> {
    try {
      const response = await fetch(`${this.baseUrl}/`);
      return response.ok;
    } catch {
      return false;
    }
  }
}

export const apiService = new APIService();
export default apiService;
