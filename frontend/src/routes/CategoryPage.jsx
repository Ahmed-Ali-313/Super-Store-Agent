import React from 'react';
import { useNavigate } from 'react-router-dom';
import { ShoppingCart, Sparkles, Smartphone, Package } from 'lucide-react';

function CategoryPage() {
  const navigate = useNavigate();

  const categories = [
    {
      id: 1,
      name: 'Grocery',
      icon: ShoppingCart,
      color: 'neon-blue',
      gradient: 'from-neon-blue to-cyan-400',
      description: 'Fresh & Pantry Items'
    },
    {
      id: 2,
      name: 'Skincare',
      icon: Sparkles,
      color: 'neon-purple',
      gradient: 'from-neon-purple to-pink-400',
      description: 'Beauty & Personal Care'
    },
    {
      id: 3,
      name: 'Electronics',
      icon: Smartphone,
      color: 'neon-cyan',
      gradient: 'from-neon-cyan to-blue-400',
      description: 'Tech & Gadgets'
    },
    {
      id: 4,
      name: 'All Products',
      icon: Package,
      color: 'neon-green',
      gradient: 'from-green-400 to-emerald-400',
      description: 'Browse Everything'
    }
  ];

  const handleCategoryClick = (categoryName) => {
    // Navigate to customer chat - user will type their own message
    navigate('/customer');
  };

  return (
    <div className="flex flex-col items-center justify-center min-h-screen bg-sidebar-bg relative p-8 overflow-y-auto">
      {/* Background glow effects */}
      <div className="absolute top-1/4 left-1/4 w-96 h-96 bg-neon-blue/20 rounded-full blur-[128px] pointer-events-none"></div>
      <div className="absolute bottom-1/4 right-1/4 w-96 h-96 bg-neon-purple/20 rounded-full blur-[128px] pointer-events-none"></div>

      <div className="z-10 w-full max-w-6xl space-y-16">
        {/* Heading */}
        <div className="text-center space-y-4">
          <h1 className="text-5xl md:text-7xl font-bold tracking-tight text-transparent bg-clip-text bg-gradient-to-r from-neon-blue to-neon-purple drop-shadow-[0_0_15px_rgba(0,243,255,0.5)] animate-pulse-slow">
            Browse Categories
          </h1>
          <p className="text-gray-400 text-xl md:text-2xl font-light">
            Select a category to start shopping with AI assistance
          </p>
        </div>

        {/* Category Buttons Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
          {categories.map((category) => {
            const IconComponent = category.icon;
            return (
              <button
                key={category.id}
                onClick={() => handleCategoryClick(category.name)}
                className="group relative h-64 rounded-2xl bg-chat-bg border-2 border-gray-800 hover:border-neon-blue transition-all duration-300 overflow-hidden"
              >
                {/* Glow effect on hover */}
                <div className={`absolute inset-0 bg-gradient-to-br ${category.gradient} opacity-0 group-hover:opacity-10 transition-opacity duration-300`}></div>
                
                {/* Content */}
                <div className="relative h-full flex flex-col items-center justify-center space-y-6 p-8">
                  <div className={`p-6 rounded-full bg-${category.color}/10 border-2 border-${category.color}/30 group-hover:border-${category.color} transition-all duration-300 group-hover:scale-110 group-hover:shadow-[0_0_30px_rgba(0,243,255,0.4)]`}>
                    <IconComponent className={`w-16 h-16 text-${category.color} group-hover:drop-shadow-[0_0_15px_rgba(0,243,255,0.6)]`} />
                  </div>
                  
                  <div className="text-center space-y-2">
                    <h2 className={`text-3xl font-bold text-transparent bg-clip-text bg-gradient-to-r ${category.gradient} group-hover:drop-shadow-[0_0_10px_rgba(0,243,255,0.5)]`}>
                      {category.name}
                    </h2>
                    <p className="text-gray-400 text-lg group-hover:text-gray-300 transition-colors">
                      {category.description}
                    </p>
                  </div>

                  {/* Arrow indicator */}
                  <div className="text-gray-600 group-hover:text-neon-blue text-2xl transform group-hover:translate-x-2 transition-all duration-300">
                    →
                  </div>
                </div>

                {/* Animated border effect */}
                <div className="absolute inset-0 rounded-2xl opacity-0 group-hover:opacity-100 transition-opacity duration-300 pointer-events-none">
                  <div className={`absolute inset-0 rounded-2xl bg-gradient-to-r ${category.gradient} blur-sm opacity-20`}></div>
                </div>
              </button>
            );
          })}
        </div>

        {/* Back button */}
        <div className="text-center">
          <button
            onClick={() => navigate('/')}
            className="text-gray-500 hover:text-neon-cyan transition-colors duration-300 text-lg font-mono"
          >
            ← BACK TO HOME
          </button>
        </div>
      </div>
    </div>
  );
}

export default CategoryPage;
