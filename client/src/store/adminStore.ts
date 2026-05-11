import { create } from 'zustand';
import apiClient from '@/api/client';

interface AdminState {
  stats: Record<string, number> | null;
  recipes: any[];
  herbs: any[];
  ingredients: any[];
  syndromes: any[];
  rules: any[];
  isLoading: boolean;
  fetchStats: () => Promise<void>;
  fetchRecipes: () => Promise<void>;
  fetchHerbs: () => Promise<void>;
  fetchIngredients: () => Promise<void>;
  fetchSyndromes: () => Promise<void>;
  fetchRules: () => Promise<void>;
  createRecipe: (data: any) => Promise<void>;
  deleteRecipe: (id: string) => Promise<void>;
  createHerb: (data: any) => Promise<void>;
  deleteHerb: (id: string) => Promise<void>;
  createIngredient: (data: any) => Promise<void>;
  deleteIngredient: (id: string) => Promise<void>;
}

export const useAdminStore = create<AdminState>((set, get) => ({
  stats: null,
  recipes: [],
  herbs: [],
  ingredients: [],
  syndromes: [],
  rules: [],
  isLoading: false,

  fetchStats: async () => {
    try {
      const { data: res } = await apiClient.get('/admin/stats');
      set({ stats: res.data });
    } catch {}
  },

  fetchRecipes: async () => {
    try {
      const { data: res } = await apiClient.get('/admin/recipes');
      set({ recipes: res.data });
    } catch {}
  },

  fetchHerbs: async () => {
    try {
      const { data: res } = await apiClient.get('/admin/herbs');
      set({ herbs: res.data });
    } catch {}
  },

  fetchIngredients: async () => {
    try {
      const { data: res } = await apiClient.get('/admin/ingredients');
      set({ ingredients: res.data });
    } catch {}
  },

  fetchSyndromes: async () => {
    try {
      const { data: res } = await apiClient.get('/admin/syndromes');
      set({ syndromes: res.data });
    } catch {}
  },

  fetchRules: async () => {
    try {
      const { data: res } = await apiClient.get('/admin/rules');
      set({ rules: res.data });
    } catch {}
  },

  createRecipe: async (data) => {
    await apiClient.post('/admin/recipes', data);
    get().fetchRecipes();
    get().fetchStats();
  },

  deleteRecipe: async (id) => {
    await apiClient.delete(`/admin/recipes/${id}`);
    get().fetchRecipes();
    get().fetchStats();
  },

  createHerb: async (data) => {
    await apiClient.post('/admin/herbs', data);
    get().fetchHerbs();
    get().fetchStats();
  },

  deleteHerb: async (id) => {
    await apiClient.delete(`/admin/herbs/${id}`);
    get().fetchHerbs();
    get().fetchStats();
  },

  createIngredient: async (data) => {
    await apiClient.post('/admin/ingredients', data);
    get().fetchIngredients();
    get().fetchStats();
  },

  deleteIngredient: async (id) => {
    await apiClient.delete(`/admin/ingredients/${id}`);
    get().fetchIngredients();
    get().fetchStats();
  },
}));
