import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { Eye, EyeOff } from 'lucide-react';

function Register() {
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [role, setRole] = useState('customer');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();
  const { register } = useAuth();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    const result = await register(name, password, role, email || null);
    if (result.success) {
      if (role === 'admin') {
        navigate('/admin');
      } else {
        navigate('/categories');
      }
    } else {
      // Handle error message properly
      const errorMsg = typeof result.message === 'string' 
        ? result.message 
        : result.message?.detail || 'Registration failed. Please try again.';
      setError(errorMsg);
    }
    setLoading(false);
  };

  return (
    <div className="flex min-h-screen items-center justify-center bg-black bg-opacity-95" style={{ fontFamily: 'Poppins, sans-serif' }}>
       <div className="absolute inset-0 pointer-events-none bg-[linear-gradient(rgba(188,19,254,0.05)_1px,transparent_1px),linear-gradient(90deg,rgba(188,19,254,0.05)_1px,transparent_1px)] bg-[size:40px_40px]"></div>

      <div className="z-10 w-full max-w-md p-8 bg-gray-900 border border-neon-magenta shadow-[0_0_20px_#bc13fe55] rounded-lg">
        <h2 className="text-3xl font-bold text-center mb-8 text-neon-magenta text-shadow-neon tracking-widest">NEW USER REGISTRATION</h2>
        
        {error && (
          <div className="mb-4 p-3 border border-red-500 bg-red-900/30 text-red-400 text-sm">
            ERROR: {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-6">
          <div>
            <label className="block text-purple-400 text-base mb-2 uppercase tracking-wider font-medium">Full Name <span className="text-red-400">*</span></label>
            <input
              type="text"
              value={name}
              onChange={(e) => setName(e.target.value)}
              className="w-full bg-black border border-gray-700 text-neon-magenta p-3 focus:outline-none focus:border-neon-magenta focus:shadow-[0_0_10px_#bc13fe] transition-all text-base"
              placeholder="Enter your full name"
              required
            />
          </div>
          
          <div>
            <label className="block text-purple-400 text-base mb-2 uppercase tracking-wider font-medium">Email Address <span className="text-gray-500 text-xs">(Optional)</span></label>
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="w-full bg-black border border-gray-700 text-neon-magenta p-3 focus:outline-none focus:border-neon-magenta focus:shadow-[0_0_10px_#bc13fe] transition-all text-base"
              placeholder="your.email@example.com"
            />
            <p className="text-xs text-gray-500 mt-2 italic">📧 Provide your email to receive updates on new arrivals, exclusive deals, and restocked items.</p>
          </div>
          
          <div>
            <label className="block text-purple-400 text-base mb-2 uppercase tracking-wider font-medium">Password <span className="text-red-400">*</span></label>
            <div className="relative">
              <input
                type={showPassword ? "text" : "password"}
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="w-full bg-black border border-gray-700 text-neon-magenta p-3 pr-10 focus:outline-none focus:border-neon-magenta focus:shadow-[0_0_10px_#bc13fe] transition-all text-base"
                required
              />
              <button
                type="button"
                onClick={() => setShowPassword(!showPassword)}
                className="absolute right-3 top-1/2 transform -translate-y-1/2 text-neon-magenta hover:text-white transition-colors"
              >
                {showPassword ? <EyeOff size={20} /> : <Eye size={20} />}
              </button>
            </div>
          </div>

          <div>
             <label className="block text-purple-400 text-base mb-2 uppercase tracking-wider font-medium">Clearance Level</label>
             <select 
                value={role}
                onChange={(e) => setRole(e.target.value)}
                className="w-full bg-black border border-gray-700 text-neon-magenta p-3 focus:outline-none focus:border-neon-magenta focus:shadow-[0_0_10px_#bc13fe] transition-all appearance-none text-base"
             >
                <option value="customer">CUSTOMER</option>
                <option value="admin">ADMINISTRATOR</option>
             </select>
          </div>

          <button
            type="submit"
            disabled={loading}
            className="w-full py-3 bg-neon-magenta/20 border border-neon-magenta text-neon-magenta font-bold tracking-widest hover:bg-neon-magenta/40 hover:shadow-[0_0_20px_#bc13fe] transition-all uppercase text-base"
          >
            {loading ? 'REGISTERING...' : 'INITIATE REGISTRATION'}
          </button>
        </form>
        
        <div className="mt-6 text-center">
          <p className="text-gray-500 text-base">
            ALREADY REGISTERED? <Link to="/login" className="text-neon-cyan hover:text-white hover:underline decoration-neon-cyan decoration-2 underline-offset-4 ml-2">LOGIN NOW</Link>
          </p>
        </div>
      </div>
    </div>
  );
}

export default Register;
