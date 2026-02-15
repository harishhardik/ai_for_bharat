import { useState } from 'react';
import { Link, useLocation } from 'react-router-dom';
import './Layout.css';

function Layout({ children, user, onLogout }) {
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const location = useLocation();

  const navItems = [
    { path: '/dashboard', icon: '📊', label: 'Dashboard' },
    { path: '/concepts', icon: '💡', label: 'Concepts' },
    { path: '/code-editor', icon: '💻', label: 'Code Editor' },
    { path: '/learning-path', icon: '🎯', label: 'Learning Path' },
    { path: '/tasks', icon: '✓', label: 'Tasks' },
    { path: '/mentor', icon: '🎓', label: 'Mentor Mode' },
    { path: '/snippets', icon: '📝', label: 'Snippets' }
  ];

  return (
    <div className="layout">
      <nav className="navbar">
        <div className="navbar-left">
          <button 
            className="menu-toggle"
            onClick={() => setSidebarOpen(!sidebarOpen)}
            aria-label="Toggle sidebar"
          >
            ☰
          </button>
          <h1 className="app-title">AI Learning Assistant</h1>
        </div>
        <div className="navbar-right">
          <span className="user-name">{user?.name}</span>
          <button onClick={onLogout} className="btn-logout">
            Logout
          </button>
        </div>
      </nav>

      <div className="main-container">
        <aside className={`sidebar ${sidebarOpen ? 'open' : 'closed'}`}>
          <ul className="nav-list">
            {navItems.map((item) => (
              <li key={item.path}>
                <Link
                  to={item.path}
                  className={`nav-item ${location.pathname === item.path ? 'active' : ''}`}
                >
                  <span className="nav-icon">{item.icon}</span>
                  {sidebarOpen && <span className="nav-label">{item.label}</span>}
                </Link>
              </li>
            ))}
          </ul>
        </aside>

        <main className="content">
          {children}
        </main>
      </div>
    </div>
  );
}

export default Layout;
