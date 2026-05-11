import { create } from 'zustand';
import type { Symptom, SymptomQuestion, DiagnosisResult } from '@/types';
import apiClient from '@/api/client';

interface DiagnosisState {
  symptoms: Symptom[];
  currentSymptom: Symptom | null;
  questions: SymptomQuestion[];
  currentQuestionIndex: number;
  answers: Record<string, string | string[]>;
  result: DiagnosisResult | null;
  history: DiagnosisResult[];

  loadSymptoms: () => Promise<void>;
  startDiagnosis: (symptomId: string) => Promise<void>;
  answerQuestion: (questionId: string, answer: string | string[]) => void;
  submitDiagnosis: () => Promise<void>;
  loadHistory: () => Promise<void>;
  reset: () => void;
}

export const useDiagnosisStore = create<DiagnosisState>((set, get) => ({
  symptoms: [],
  currentSymptom: null,
  questions: [],
  currentQuestionIndex: 0,
  answers: {},
  result: null,
  history: [],

  loadSymptoms: async () => {
    const { data } = await apiClient.get('/diagnosis/symptoms');
    set({ symptoms: data });
  },

  startDiagnosis: async (symptomId) => {
    const symptom = get().symptoms.find((s) => s.id === symptomId) || null;
    const { data } = await apiClient.get(`/diagnosis/symptoms/${symptomId}/questions`);
    set({ currentSymptom: symptom, questions: data, currentQuestionIndex: 0, answers: {}, result: null });
  },

  answerQuestion: (questionId, answer) => {
    set((state) => ({
      answers: { ...state.answers, [questionId]: answer },
      currentQuestionIndex: state.currentQuestionIndex + 1,
    }));
  },

  submitDiagnosis: async () => {
    const { data } = await apiClient.post('/diagnosis/evaluate', { answers: get().answers });
    set({ result: data });
  },

  loadHistory: async () => {
    const { data } = await apiClient.get('/diagnosis/history');
    set({ history: data });
  },

  reset: () => set({ currentSymptom: null, questions: [], currentQuestionIndex: 0, answers: {}, result: null }),
}));
