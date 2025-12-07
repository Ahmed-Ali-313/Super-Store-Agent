import React from 'react';
import { useNavigate } from 'react-router-dom';
import { useUserRole } from '../context/UserRoleContext.jsx';

function HomePage() {
  const { setUserRole } = useUserRole();
  const navigate = useNavigate();

  const handleRoleSelect = (role) => {
    setUserRole(role);
    navigate(`/${role}`);
  };

  return (
    <div className="flex flex-col items-center justify-center min-h-screen bg-gray-100 dark:bg-gray-900 text-gray-900 dark:text-gray-100">
      {/* Placeholder for Logo */}
      <div className="text-5xl font-bold mb-4">🤖</div>
      <h1 className="text-4xl font-bold mb-4">Superstore Agent</h1>
      <p className="text-lg mb-8 text-center">Welcome to the Superstore Agent! Please select your role to continue.</p>
      <div className="flex space-x-4">
        <button
          onClick={() => handleRoleSelect('customer')}
          className="px-6 py-3 bg-blue-600 text-white rounded-lg shadow-md hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-opacity-75 transition duration-150 ease-in-out"
        >
          Customer
        </button>
        <button
          onClick={() => handleRoleSelect('admin')}
          className="px-6 py-3 bg-green-600 text-white rounded-lg shadow-md hover:bg-green-700 focus:outline-none focus:ring-2 focus:ring-green-500 focus:ring-opacity-75 transition duration-150 ease-in-out"
        >
          Admin
        </button>
      </div>
    </div>
  );
}

export default HomePage;
