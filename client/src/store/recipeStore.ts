import { create } from 'zustand';
import type { Recipe, PaginatedResponse } from '@/types';
import apiClient from '@/api/client';

interface RecipeState {
  recipes: Recipe[];
  currentRecipe: Recipe | null;
  total: number;
  page: number;
  pageSize: number;
  isLoading: boolean;
  filters: {
    search?: string;
    syndrome?: string;
    season?: string;
    difficulty?: string;
    meal_type?: string;
  };
  fetchRecipes: () => Promise<void>;
  fetchRecipe: (id: string) => Promise<void>;
  setFilters: (filters: Partial<RecipeState['filters']>) => void;
  setPage: (page: number) => void;
}

export const useRecipeStore = create<RecipeState>((set, get) => ({
  recipes: [],
  currentRecipe: null,
  total: 0,
  page: 1,
  pageSize: 20,
  isLoading: false,
  filters: {},

  fetchRecipes: async () => {
    set({ isLoading: true });
    try {
      const { filters, page, pageSize } = get();
      const params: Record<string, string | number> = { page, page_size: pageSize };
      if (filters.search) params.search = filters.search;
      if (filters.syndrome) params.syndrome = filters.syndrome;
      if (filters.season) params.season = filters.season;
      if (filters.difficulty) params.difficulty = filters.difficulty;
      if (filters.meal_type) params.meal_type = filters.meal_type;

      const { data: res } = await apiClient.get('/recipes', { params });
      set({ recipes: res.data.items, total: res.data.total, isLoading: false });
    } catch {
      set({ isLoading: false });
    }
  },

  fetchRecipe: async (id: string) => {
    set({ isLoading: true, currentRecipe: null });
    try {
      const { data: res } = await apiClient.get(`/recipes/${id}`);
      set({ currentRecipe: res.data, isLoading: false });
    } catch {
      set({ isLoading: false });
    }
  },

  setFilters: (filters) => {
    set((state) => ({ filters: { ...state.filters, ...filters }, page: 1 }));
    get().fetchRecipes();
  },

  setPage: (page) => {
    set({ page });
    get().fetchRecipes();
  },
}));
