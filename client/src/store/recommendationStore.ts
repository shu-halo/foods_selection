import { create } from 'zustand';
import type { RecommendationResult } from '@/types';
import apiClient from '@/api/client';

interface RecommendationState {
  results: RecommendationResult[];
  isLoading: boolean;
  calorieControl: boolean;
  targetCalories: number | undefined;
  fetchRecommendations: () => Promise<void>;
  setCalorieControl: (v: boolean) => void;
  setTargetCalories: (v: number | undefined) => void;
}

export const useRecommendationStore = create<RecommendationState>((set, get) => ({
  results: [],
  isLoading: false,
  calorieControl: false,
  targetCalories: undefined,

  fetchRecommendations: async () => {
    set({ isLoading: true });
    try {
      const { calorieControl, targetCalories } = get();
      const { data: res } = await apiClient.post('/recommendations/personalized', {
        calorie_control: calorieControl,
        target_calories: targetCalories,
        limit: 12,
      });
      set({ results: res.data, isLoading: false });
    } catch {
      set({ isLoading: false });
    }
  },

  setCalorieControl: (v) => set({ calorieControl: v }),
  setTargetCalories: (v) => set({ targetCalories: v }),
}));
