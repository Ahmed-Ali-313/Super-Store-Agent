import 'regenerator-runtime/runtime';
import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import './index.css';
import HomePage from './routes/HomePage.jsx';
import CategoryPage from './routes/CategoryPage.jsx';
import CustomerChat from './routes/CustomerChat.jsx';
import AdminChat from './routes/AdminChat.jsx';
import Login from './routes/Login.jsx';
import Register from './routes/Register.jsx';
import ErrorBoundary from './components/ErrorBoundary.jsx';
import { LoadingProvider } from './context/LoadingContext.jsx';
import { AuthProvider, useAuth } from './context/AuthContext.jsx';

// Protected Route Component
const ProtectedRoute = ({ children, allowedRole }) => {
  const { user, loading } = useAuth();

  if (loading) {
    return <div className="h-screen bg-black text-neon-cyan flex items-center justify-center font-mono">LOADING SYSTEM...</div>;
  }

  if (!user) {
    return <Navigate to="/" replace />;
  }

  if (allowedRole && user.role !== allowedRole) {
    // Redirect to their allowed home if role doesn't match
    return <Navigate to={user.role === 'admin' ? '/admin' : '/customer'} replace />;
  }

  return children;
};

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <ErrorBoundary>
      <LoadingProvider>
        <AuthProvider>
          <BrowserRouter>
            <Routes>
              <Route path="/" element={<HomePage />} />
              <Route path="/login" element={<Login />} />
              <Route path="/register" element={<Register />} />
              
              <Route 
                path="/categories" 
                element={
                  <ProtectedRoute allowedRole="customer">
                    <CategoryPage />
                  </ProtectedRoute>
                } 
              />
              
              <Route 
                path="/customer" 
                element={
                  <ProtectedRoute allowedRole="customer">
                    <CustomerChat />
                  </ProtectedRoute>
                } 
              />
              
              <Route 
                path="/admin" 
                element={
                  <ProtectedRoute allowedRole="admin">
                    <AdminChat />
                  </ProtectedRoute>
                } 
              />
            </Routes>
          </BrowserRouter>
        </AuthProvider>
      </LoadingProvider>
    </ErrorBoundary>
  </StrictMode>,
);