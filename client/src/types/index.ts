// ========== 用户与认证 ==========

export interface User {
  id: string;
  username: string;
  email: string;
  role: 'user' | 'admin';
  is_active: boolean;
  created_at: string;
}

export interface LoginRequest {
  username: string;
  password: string;
}

export interface RegisterRequest {
  username: string;
  email: string;
  password: string;
}

export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

// ========== 健康档案 ==========

export interface HealthProfile {
  id: string;
  user_id: string;
  gender: 'male' | 'female';
  birth_date: string;
  height_cm: number;
  weight_kg: number;
  waist_cm: number;
  activity_level: number;
  daily_calorie_target: number;
  constitution_type_id?: string;
}

export interface UserDisease {
  id: string;
  user_id: string;
  disease_name: string;
  disease_type: 'chronic' | 'allergy';
  severity: 'low' | 'medium' | 'high';
  notes?: string;
}

export type TastePreference = '酸' | '苦' | '甘' | '辛' | '咸' | '清淡' | '麻辣';
export type CuisinePreference = '粤菜' | '川菜' | '鲁菜' | '苏菜' | '浙菜' | '闽菜' | '湘菜' | '家常';

export interface UserPreference {
  taste?: TastePreference[];
  cuisine?: CuisinePreference[];
  excluded_ingredients?: string[];
}

// ========== 体质 ==========

export interface ConstitutionType {
  id: string;
  name: string;
  description: string;
}

export interface ConstitutionQuestion {
  id: string;
  type_id: string;
  question_text: string;
  options: ConstitutionOption[];
  sort_order: number;
}

export interface ConstitutionOption {
  text: string;
  score: number;
}

export interface ConstitutionAssessment {
  id: string;
  user_id: string;
  type_id: string;
  score: number;
  assessed_at: string;
}

// ========== 辨证系统 ==========

export interface Symptom {
  id: string;
  name: string;
  category: string;
  description: string;
}

export interface SymptomQuestion {
  id: string;
  symptom_id: string;
  question_text: string;
  question_type: 'single' | 'multiple' | 'scale' | 'chain';
  options?: SymptomOption[];
  next_question_id?: string;
}

export interface SymptomOption {
  text: string;
  value: string;
  score: number;
  next_question_id?: string;
}

export interface SyndromeType {
  id: string;
  name: string;
  category: string;
  description: string;
}

export interface SyndromeRule {
  id: string;
  syndrome_type_id: string;
  symptom_id: string;
  rule_type: 'necessary' | 'sufficient' | 'exclusion';
  weight: number;
  condition_group: number;
}

export interface DiagnosisResult {
  syndrome_type: SyndromeType;
  score: number;
  max_score: number;
  confidence: number;
  matched_rules: string[];
  explanation: string;
}

// ========== 药膳与食材 ==========

export interface Recipe {
  id: string;
  name: string;
  description: string;
  calories: number;
  cooking_time: number;
  difficulty: '简单' | '中等' | '困难';
  steps: RecipeStep[];
  efficacy: string[];
  suitable_syndromes: string[];
  contraindications: string[];
  image_url?: string;
  popularity: number;
  season: '春' | '夏' | '秋' | '冬' | '通用';
  meal_type: '早餐' | '午餐' | '晚餐' | '加餐' | '饮品';
  ingredients: RecipeIngredient[];
  herbs: RecipeHerb[];
}

export interface RecipeStep {
  step: number;
  description: string;
  duration?: number;
}

export interface RecipeIngredient {
  ingredient: Ingredient;
  amount_g: number;
}

export interface RecipeHerb {
  herb: Herb;
  amount_g: number;
}

export interface Ingredient {
  id: string;
  name: string;
  category: string;
  calories_per_100g: number;
  protein: number;
  fat: number;
  carbs: number;
}

export interface Herb {
  id: string;
  name: string;
  nature: '寒' | '热' | '温' | '凉' | '平';
  flavor: '酸' | '苦' | '甘' | '辛' | '咸';
  meridian: string;
  efficacy: string;
  max_daily_g: number;
  contraindications: string[];
}

// ========== 推荐 ==========

export interface RecommendationResult {
  recipe: Recipe;
  score: number;
  score_breakdown: {
    syndrome_match: number;
    constitution_fit: number;
    season_fit: number;
    preference_match: number;
    popularity_norm: number;
  };
  warnings: string[];
}

export interface RecommendationRequest {
  calorie_control?: boolean;
  target_calories?: number;
  limit?: number;
}

// ========== 饮食日记 ==========

export interface DietRecord {
  id: string;
  user_id: string;
  recipe_id: string;
  recipe?: Recipe;
  servings: number;
  meal_type: string;
  recorded_at: string;
  notes?: string;
}

export interface DailySummary {
  date: string;
  total_calories: number;
  total_protein: number;
  total_fat: number;
  total_carbs: number;
  herb_intakes: HerbIntakeSummary[];
  alerts: SafetyAlert[];
}

export interface HerbIntakeSummary {
  herb_id: string;
  herb_name: string;
  total_amount_g: number;
  max_daily_g: number;
  is_over_threshold: boolean;
}

export interface SafetyAlert {
  id: string;
  alert_type: string;
  message: string;
  is_read: boolean;
  created_at: string;
}

// ========== 通用 ==========

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
}

export interface ApiResponse<T> {
  data: T;
  message: string;
  success: boolean;
}
