import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import './index.css';
// import reportWebVitals from './reportWebVitals'; // Placeholder for Web Vitals or similar performance monitoring
import HomePage from './routes/HomePage.jsx';
import CustomerChat from './routes/CustomerChat.jsx';
import AdminChat from './routes/AdminChat.jsx';
import { UserRoleProvider } from './context/UserRoleContext.jsx';
import ErrorBoundary from './components/ErrorBoundary.jsx';
import { LoadingProvider } from './context/LoadingContext.jsx'; // Import LoadingProvider

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <ErrorBoundary>
      <LoadingProvider> {/* Wrap with LoadingProvider */}
        <UserRoleProvider>
          <BrowserRouter>
            <Routes>
              <Route path="/" element={<HomePage />} />
              <Route path="/customer" element={<CustomerChat />} />
              <Route path="/admin" element={<AdminChat />} />
            </Routes>
          </BrowserRouter>
        </UserRoleProvider>
      </LoadingProvider>
    </ErrorBoundary>
  </StrictMode>,
);
