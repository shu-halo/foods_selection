import { create } from 'zustand';
import type { DietRecord, DailySummary, SafetyAlert } from '@/types';
import apiClient from '@/api/client';

interface DiaryState {
  records: DietRecord[];
  currentRecord: DietRecord | null;
  dailySummary: DailySummary | null;
  alerts: SafetyAlert[];
  isLoading: boolean;
  date: string;
  fetchRecords: (date?: string) => Promise<void>;
  fetchRecord: (id: string) => Promise<void>;
  fetchSummary: (date?: string) => Promise<void>;
  fetchAlerts: () => Promise<void>;
  createRecord: (data: { recipe_id: string; servings: number; meal_type: string; notes?: string }) => Promise<void>;
  setDate: (d: string) => void;
}

export const useDiaryStore = create<DiaryState>((set, get) => ({
  records: [],
  currentRecord: null,
  dailySummary: null,
  alerts: [],
  isLoading: false,
  date: new Date().toISOString().slice(0, 10),

  fetchRecords: async (date) => {
    set({ isLoading: true });
    try {
      const d = date || get().date;
      const { data: res } = await apiClient.get('/diary/records', { params: { date: d } });
      set({ records: res.data, isLoading: false });
    } catch {
      set({ isLoading: false });
    }
  },

  fetchRecord: async (id) => {
    set({ isLoading: true, currentRecord: null });
    try {
      const { data: res } = await apiClient.get(`/diary/records/${id}`);
      set({ currentRecord: res.data, isLoading: false });
    } catch {
      set({ isLoading: false });
    }
  },

  fetchSummary: async (date) => {
    try {
      const d = date || get().date;
      const { data: res } = await apiClient.get('/diary/summary', { params: { date: d } });
      set({ dailySummary: res.data });
    } catch {}
  },

  fetchAlerts: async () => {
    try {
      const { data: res } = await apiClient.get('/diary/alerts');
      set({ alerts: res.data });
    } catch {}
  },

  createRecord: async (data) => {
    set({ isLoading: true });
    try {
      await apiClient.post('/diary/records', data);
      get().fetchRecords();
      get().fetchSummary();
      set({ isLoading: false });
    } catch {
      set({ isLoading: false });
    }
  },

  setDate: (d) => set({ date: d }),
}));
