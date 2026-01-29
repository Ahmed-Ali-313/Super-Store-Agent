import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { Eye, EyeOff } from 'lucide-react';

function Login() {
  const [identifier, setIdentifier] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();
  const { login } = useAuth();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    const result = await login(identifier, password);
    if (result.success) {
      const user = JSON.parse(localStorage.getItem('user'));
      if (user.role === 'admin') {
        navigate('/admin');
      } else {
        navigate('/categories');
      }
    } else {
      // Handle error message properly
      const errorMsg = typeof result.message === 'string' 
        ? result.message 
        : result.message?.detail || 'Login failed. Please try again.';
      setError(errorMsg);
    }
    setLoading(false);
  };

  return (
    <div className="flex min-h-screen items-center justify-center bg-black bg-opacity-95" style={{ fontFamily: 'Poppins, sans-serif' }}>
      {/* Grid background */}
      <div className="absolute inset-0 pointer-events-none bg-[linear-gradient(rgba(0,243,255,0.05)_1px,transparent_1px),linear-gradient(90deg,rgba(0,243,255,0.05)_1px,transparent_1px)] bg-[size:40px_40px]"></div>
      
      <div className="z-10 w-full max-w-md p-8 bg-gray-900 border border-neon-cyan shadow-[0_0_20px_#00f3ff55] rounded-lg">
        <h2 className="text-3xl font-bold text-center mb-8 text-neon-cyan text-shadow-neon tracking-widest">SYSTEM LOGIN</h2>
        
        {error && (
          <div className="mb-4 p-3 border border-red-500 bg-red-900/30 text-red-400 text-sm">
            ERROR: {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-6">
          <div>
            <label className="block text-neon-blue text-base mb-2 uppercase tracking-wider font-medium">Name or Email</label>
            <input
              type="text"
              value={identifier}
              onChange={(e) => setIdentifier(e.target.value)}
              className="w-full bg-black border border-gray-700 text-neon-cyan p-3 focus:outline-none focus:border-neon-cyan focus:shadow-[0_0_10px_#00f3ff] transition-all text-base"
              placeholder="Your name or email"
              required
            />
          </div>
          
          <div>
            <label className="block text-neon-blue text-base mb-2 uppercase tracking-wider font-medium">Access Key (Password)</label>
            <div className="relative">
              <input
                type={showPassword ? "text" : "password"}
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="w-full bg-black border border-gray-700 text-neon-cyan p-3 pr-10 focus:outline-none focus:border-neon-cyan focus:shadow-[0_0_10px_#00f3ff] transition-all text-base"
                placeholder="••••••••"
                required
              />
              <button
                type="button"
                onClick={() => setShowPassword(!showPassword)}
                className="absolute right-3 top-1/2 transform -translate-y-1/2 text-neon-cyan hover:text-white transition-colors"
              >
                {showPassword ? <EyeOff size={20} /> : <Eye size={20} />}
              </button>
            </div>
          </div>

          <button
            type="submit"
            disabled={loading}
            className="w-full py-3 bg-neon-cyan/20 border border-neon-cyan text-neon-cyan font-bold tracking-widest hover:bg-neon-cyan/40 hover:shadow-[0_0_20px_#00f3ff] transition-all uppercase text-base"
          >
            {loading ? 'AUTHENTICATING...' : 'ACCESS SYSTEM'}
          </button>
        </form>
        
        <div className="mt-6 text-center">
          <p className="text-gray-500 text-base">
            NEW USER? <Link to="/register" className="text-neon-magenta hover:text-white hover:underline decoration-neon-magenta decoration-2 underline-offset-4 ml-2">INITIALIZE PROTOCOL</Link>
          </p>
        </div>
      </div>
    </div>
  );
}

export default Login;
