import React from 'react';
import { Navigate, Route, Routes } from 'react-router-dom';
import { createTheme, ThemeProvider } from '@mui/material';
import Navbar from './components/Navbar';
import LoginPage from './pages/LoginPage';
import RegisterPage from './pages/RegisterPage';
import FarmsPage from './pages/FarmsPage';
import PredictionPage from './pages/PredictionPage';
import AdvisorPage from './pages/AdvisorPage';
import FarmerDashboard from './dashboards/FarmerDashboard';
import OfficerDashboard from './dashboards/OfficerDashboard';
import AdminDashboard from './dashboards/AdminDashboard';
import { AuthProvider } from './contexts/AuthContext';
import { LanguageProvider } from './contexts/LanguageContext';
import { useAuth } from './hooks/useAuth';

const theme = createTheme({
  palette: {
    primary: { main: '#1b5e20' },
    secondary: { main: '#00695c' },
    background: { default: '#f4faf5', paper: '#ffffff' },
  },
  shape: { borderRadius: 10 },
});

function ProtectedRoute({ children, roles }) {
  const { user } = useAuth();
  if (!user) return <Navigate to="/login" replace />;
  if (roles && !roles.includes(user.role)) return <Navigate to="/" replace />;
  return children;
}

function AppRoutes() {
  const { user } = useAuth();
  return (
    <>
      <Navbar />
      <Routes>
        <Route path="/login" element={<LoginPage />} />
        <Route path="/register" element={<RegisterPage />} />
        <Route
          path="/"
          element={
            <ProtectedRoute>
              {user?.role === 'admin' ? <AdminDashboard /> : user?.role === 'officer' ? <OfficerDashboard /> : <FarmerDashboard />}
            </ProtectedRoute>
          }
        />
        <Route path="/predict" element={<ProtectedRoute><PredictionPage /></ProtectedRoute>} />
        <Route path="/advisor" element={<ProtectedRoute><AdvisorPage /></ProtectedRoute>} />
        <Route path="/farms" element={<ProtectedRoute><FarmsPage /></ProtectedRoute>} />
        <Route path="/officer" element={<ProtectedRoute roles={['officer', 'admin']}><OfficerDashboard /></ProtectedRoute>} />
        <Route path="/admin" element={<ProtectedRoute roles={['admin']}><AdminDashboard /></ProtectedRoute>} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </>
  );
}

export default function App() {
  return (
    <ThemeProvider theme={theme}>
      <LanguageProvider>
        <AuthProvider>
          <AppRoutes />
        </AuthProvider>
      </LanguageProvider>
    </ThemeProvider>
  );
}
