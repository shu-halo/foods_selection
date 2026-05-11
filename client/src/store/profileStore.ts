import { create } from 'zustand';
import type { HealthProfile, UserDisease, UserPreference, ConstitutionAssessment } from '@/types';
import apiClient from '@/api/client';

interface ProfileState {
  profile: HealthProfile | null;
  diseases: UserDisease[];
  preferences: UserPreference | null;
  constitutionAssessments: ConstitutionAssessment[];
  favorites: any[];
  isLoading: boolean;
  fetchProfile: () => Promise<void>;
  updateProfile: (data: Partial<HealthProfile>) => Promise<void>;
  fetchDiseases: () => Promise<void>;
  addDisease: (data: { disease_name: string; disease_type: string; severity: string; notes?: string }) => Promise<void>;
  deleteDisease: (id: string) => Promise<void>;
  fetchPreferences: () => Promise<void>;
  updatePreferences: (data: Partial<UserPreference>) => Promise<void>;
  fetchConstitution: () => Promise<void>;
  submitConstitution: (answers: Record<string, number>) => Promise<void>;
  fetchFavorites: () => Promise<void>;
  addFavorite: (recipeId: string) => Promise<void>;
  deleteFavorite: (recipeId: string) => Promise<void>;
}

export const useProfileStore = create<ProfileState>((set, get) => ({
  profile: null,
  diseases: [],
  preferences: null,
  constitutionAssessments: [],
  favorites: [],
  isLoading: false,

  fetchProfile: async () => {
    try {
      const { data: res } = await apiClient.get('/users/me/profile');
      set({ profile: res.data });
    } catch {}
  },

  updateProfile: async (data) => {
    try {
      const { data: res } = await apiClient.put('/users/me/profile', data);
      set({ profile: res.data });
    } catch {}
  },

  fetchDiseases: async () => {
    try {
      const { data: res } = await apiClient.get('/users/me/diseases');
      set({ diseases: res.data });
    } catch {}
  },

  addDisease: async (data) => {
    try {
      await apiClient.post('/users/me/diseases', data);
      get().fetchDiseases();
    } catch {}
  },

  deleteDisease: async (id) => {
    try {
      await apiClient.delete(`/users/me/diseases/${id}`);
      get().fetchDiseases();
    } catch {}
  },

  fetchPreferences: async () => {
    try {
      const { data: res } = await apiClient.get('/users/me/preferences');
      set({ preferences: res.data });
    } catch {}
  },

  updatePreferences: async (data) => {
    try {
      const { data: res } = await apiClient.put('/users/me/preferences', data);
      set({ preferences: res.data });
    } catch {}
  },

  fetchConstitution: async () => {
    try {
      const { data: res } = await apiClient.get('/users/me/constitution');
      set({ constitutionAssessments: res.data });
    } catch {}
  },

  submitConstitution: async (answers) => {
    try {
      const { data: res } = await apiClient.post('/users/me/constitution', { answers });
      set({ constitutionAssessments: res.data });
    } catch {}
  },

  fetchFavorites: async () => {
    try {
      const { data: res } = await apiClient.get('/users/me/favorites');
      set({ favorites: res.data });
    } catch {}
  },

  addFavorite: async (recipeId) => {
    try {
      await apiClient.post(`/users/me/favorites/${recipeId}`);
      get().fetchFavorites();
    } catch {}
  },

  deleteFavorite: async (recipeId) => {
    try {
      await apiClient.delete(`/users/me/favorites/${recipeId}`);
      get().fetchFavorites();
    } catch {}
  },
}));
