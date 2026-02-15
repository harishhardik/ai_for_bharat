import { useState, useContext } from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider, AuthContext } from './context/AuthContext';
import ErrorBoundary from './components/ErrorBoundary';
import Login from './components/Login';
import Register from './components/Register';
import Layout from './components/Layout';
import Dashboard from './components/Dashboard';
import ConceptExplorer from './components/ConceptExplorer';
import CodeEditor from './components/CodeEditor';
import LearningPath from './components/LearningPath';
import TaskManager from './components/TaskManager';
import MentorChat from './components/MentorChat';
import Snippets from './components/Snippets';
import './App.css';

function AppContent() {
  const { user, token, isAuthenticated, login, logout } = useContext(AuthContext);
  const [authMode, setAuthMode] = useState('login');

  if (!isAuthenticated) {
    return authMode === 'login' ? (
      <Login 
        onLogin={(userData, authToken) => login(userData, authToken)} 
        onSwitchToRegister={() => setAuthMode('register')}
      />
    ) : (
      <Register 
        onRegister={(userData, authToken) => login(userData, authToken)} 
        onSwitchToLogin={() => setAuthMode('login')}
      />
    );
  }

  return (
    <Layout user={user} onLogout={logout}>
      <Routes>
        <Route path="/" element={<Navigate to="/dashboard" replace />} />
        <Route path="/dashboard" element={<Dashboard token={token} userId={user.id} />} />
        <Route path="/concepts" element={<ConceptExplorer token={token} />} />
        <Route path="/code-editor" element={<CodeEditor token={token} />} />
        <Route path="/learning-path" element={<LearningPath token={token} userId={user.id} />} />
        <Route path="/tasks" element={<TaskManager token={token} userId={user.id} />} />
        <Route path="/mentor" element={<MentorChat token={token} userId={user.id} />} />
        <Route path="/snippets" element={<Snippets token={token} />} />
      </Routes>
    </Layout>
  );
}

function App() {
  return (
    <ErrorBoundary>
      <AuthProvider>
        <BrowserRouter>
          <AppContent />
        </BrowserRouter>
      </AuthProvider>
    </ErrorBoundary>
  );
}

export default App;
