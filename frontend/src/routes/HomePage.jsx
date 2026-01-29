import React from 'react';
import { useNavigate } from 'react-router-dom';
import { Bot } from 'lucide-react';

function HomePage() {
  const navigate = useNavigate();

  return (
    <div className="flex flex-col items-center justify-center min-h-screen bg-sidebar-bg relative overflow-hidden">
      {/* Background glow effects */}
      <div className="absolute top-1/4 left-1/4 w-96 h-96 bg-neon-blue/20 rounded-full blur-[128px] pointer-events-none"></div>
      <div className="absolute bottom-1/4 right-1/4 w-96 h-96 bg-neon-purple/20 rounded-full blur-[128px] pointer-events-none"></div>

      <div className="z-10 text-center space-y-12">
        {/* Main Heading */}
        <div className="flex items-center justify-center gap-6">
          <Bot className="w-16 h-16 md:w-24 md:h-24 text-neon-blue animate-pulse-slow drop-shadow-[0_0_15px_rgba(0,243,255,0.5)]" />
          <h1 className="text-6xl md:text-8xl font-bold tracking-tight text-transparent bg-clip-text bg-gradient-to-r from-neon-blue to-neon-purple drop-shadow-[0_0_15px_rgba(0,243,255,0.5)] animate-pulse-slow">
            Super Mart Agent
          </h1>
        </div>
        
        <p className="text-gray-400 text-xl md:text-2xl max-w-2xl mx-auto font-light">
          Next-Generation Retail Intelligence Interface
        </p>

        {/* Buttons */}
        <div className="flex flex-col md:flex-row gap-8 justify-center items-center mt-12">
          <button
            onClick={() => navigate('/login')} // Redirects to login, which handles role routing
            className="w-64 h-20 text-2xl btn-neon btn-neon-blue flex items-center justify-center gap-3"
          >
            <span>👤</span> CUSTOMER
          </button>
          
          <button
            onClick={() => navigate('/login')} // Admin also logs in
            className="w-64 h-20 text-2xl btn-neon btn-neon-purple flex items-center justify-center gap-3"
          >
            <span>🛡️</span> ADMIN
          </button>
        </div>
      </div>
      
      <div className="absolute bottom-8 text-gray-600 text-sm">
        Powered by Gemini 2.5 • Neon Protocol v2.0
      </div>
    </div>
  );
}

export default HomePage;
