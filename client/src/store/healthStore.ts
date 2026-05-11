import { create } from 'zustand';
import apiClient from '@/api/client';

interface DashboardData {
  weekly_recipe_count: number;
  avg_daily_calories: number;
  constitution_score: number;
  alert_count: number;
  nutrition_data: { name: string; value: number }[];
  herb_trend: number[];
  diagnosis_history: { date: string; syndrome: string; confidence: number }[];
}

interface DailyQuote {
  quote_text: string;
  source: string;
  suitable_season: string;
}

interface HealthState {
  dashboard: DashboardData | null;
  dailyQuote: DailyQuote | null;
  isLoading: boolean;
  fetchDashboard: () => Promise<void>;
  fetchDailyQuote: () => Promise<void>;
}

export const useHealthStore = create<HealthState>((set) => ({
  dashboard: null,
  dailyQuote: null,
  isLoading: false,

  fetchDashboard: async () => {
    set({ isLoading: true });
    try {
      const { data: res } = await apiClient.get('/health/dashboard');
      set({ dashboard: res.data, isLoading: false });
    } catch {
      set({ isLoading: false });
    }
  },

  fetchDailyQuote: async () => {
    try {
      const { data: res } = await apiClient.get('/health/daily-quote');
      set({ dailyQuote: res.data });
    } catch {}
  },
}));
