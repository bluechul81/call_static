import React from 'react';
import { BrowserRouter as Router, Routes, Route, Link, useLocation } from 'react-router-dom';
import Dashboard from './pages/Dashboard';
import QueryPage from './pages/QueryPage';
import ComparePage from './pages/ComparePage';

// 네비게이션 컴포넌트
function Navigation() {
  const location = useLocation();
  
  const navItems = [
    { path: '/', label: '대시보드', icon: '📊' },
    { path: '/query', label: '데이터 조회', icon: '🔍' },
    { path: '/compare', label: '예측 비교', icon: '📈' },
  ];
  
  return (
    <nav className="bg-blue-800 text-white shadow-lg">
      <div className="max-w-7xl mx-auto px-4">
        <div className="flex items-center justify-between h-16">
          <div className="flex items-center">
            <span className="text-xl font-bold">📞 콜센터 콜량 예측 시스템</span>
          </div>
          <div className="flex space-x-4">
            {navItems.map((item) => (
              <Link
                key={item.path}
                to={item.path}
                className={`px-3 py-2 rounded-md text-sm font-medium transition-colors ${
                  location.pathname === item.path
                    ? 'bg-blue-900 text-white'
                    : 'text-blue-100 hover:bg-blue-700'
                }`}
              >
                {item.icon} {item.label}
              </Link>
            ))}
          </div>
        </div>
      </div>
    </nav>
  );
}

function App() {
  return (
    <Router>
      <div className="min-h-screen bg-gray-100">
        <Navigation />
        <main className="max-w-7xl mx-auto py-6 px-4">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/query" element={<QueryPage />} />
            <Route path="/compare" element={<ComparePage />} />
          </Routes>
        </main>
        <footer className="bg-gray-800 text-gray-400 py-4 text-center text-sm">
          © 2024 콜센터 콜량 예측 시스템 v1.0.0
        </footer>
      </div>
    </Router>
  );
}

export default App;
