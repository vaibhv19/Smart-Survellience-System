import type { ReactNode } from 'react';
import { BrowserRouter, Navigate, Route, Routes, useLocation } from 'react-router-dom';
import { AppShell } from './components/AppShell';
import { AlertsProvider } from './context/AlertsContext';
import { AuthProvider, useAuth } from './context/AuthContext';
import { DashboardPage } from './pages/DashboardPage';
import { LoginPage } from './pages/LoginPage';
import { ViolationDetailPage } from './pages/ViolationDetailPage';
import { ViolationsPage } from './pages/ViolationsPage';

function ProtectedView({ children }: { children: ReactNode }) {
  const { user, loading } = useAuth();
  const location = useLocation();

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center text-xs text-slate-400">
        Verifying session...
      </div>
    );
  }

  if (!user) {
    return <Navigate to="/login" state={{ from: location.pathname }} replace />;
  }

  return <AppShell>{children}</AppShell>;
}

export function App() {
  return (
    <AuthProvider>
      <AlertsProvider>
        <BrowserRouter>
          <Routes>
            <Route path="/login" element={<LoginPage />} />
            <Route
              path="/dashboard"
              element={
                <ProtectedView>
                  <DashboardPage />
                </ProtectedView>
              }
            />
            <Route
              path="/violations"
              element={
                <ProtectedView>
                  <ViolationsPage />
                </ProtectedView>
              }
            />
            <Route
              path="/violations/:id"
              element={
                <ProtectedView>
                  <ViolationDetailPage />
                </ProtectedView>
              }
            />
            <Route path="*" element={<Navigate to="/dashboard" replace />} />
          </Routes>
        </BrowserRouter>
      </AlertsProvider>
    </AuthProvider>
  );
}

export default App;
