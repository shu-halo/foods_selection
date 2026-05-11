import { Routes, Route, Navigate } from 'react-router-dom';
import MainLayout from '@/components/layout/MainLayout';
import AuthLayout from '@/components/layout/AuthLayout';
import AdminLayout from '@/components/layout/AdminLayout';

// 页面组件（当前为占位，逐步实现）
import HomePage from '@/pages/home/HomePage';
import Login from '@/pages/auth/Login';
import Register from '@/pages/auth/Register';
import ForgotPassword from '@/pages/auth/ForgotPassword';
import HealthProfile from '@/pages/profile/HealthProfile';
import DiagnosisHub from '@/pages/diagnosis/DiagnosisHub';
import Questionnaire from '@/pages/diagnosis/Questionnaire';
import DiagnosisResult from '@/pages/diagnosis/DiagnosisResult';
import RecipeList from '@/pages/recipes/RecipeList';
import RecipeDetail from '@/pages/recipes/RecipeDetail';
import RecommendationList from '@/pages/recommendation/RecommendationList';
import DietDiary from '@/pages/diary/DietDiary';
import DietRecordDetail from '@/pages/diary/DietRecordDetail';
import HealthDashboard from '@/pages/dashboard/HealthDashboard';
import AdminDashboard from '@/pages/admin/AdminDashboard';

export default function AppRoutes() {
  return (
    <Routes>
      {/* 认证页面 */}
      <Route element={<AuthLayout />}>
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />
        <Route path="/forgot-password" element={<ForgotPassword />} />
      </Route>

      {/* 主页面 */}
      <Route element={<MainLayout />}>
        <Route path="/" element={<HomePage />} />
        <Route path="/profile" element={<HealthProfile />} />
        <Route path="/diagnosis" element={<DiagnosisHub />} />
        <Route path="/diagnosis/:id/questionnaire" element={<Questionnaire />} />
        <Route path="/diagnosis/:id/result" element={<DiagnosisResult />} />
        <Route path="/recipes" element={<RecipeList />} />
        <Route path="/recipes/:id" element={<RecipeDetail />} />
        <Route path="/recommendations" element={<RecommendationList />} />
        <Route path="/diary" element={<DietDiary />} />
        <Route path="/diary/:id" element={<DietRecordDetail />} />
        <Route path="/dashboard" element={<HealthDashboard />} />
      </Route>

      {/* 管理后台 */}
      <Route element={<AdminLayout />}>
        <Route path="/admin" element={<AdminDashboard />} />
      </Route>

      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
