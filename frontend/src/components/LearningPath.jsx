import { useState, useEffect } from 'react';
import './LearningPath.css';

function LearningPath({ token, userId }) {
  const [path, setPath] = useState(null);
  const [loading, setLoading] = useState(false);
  const [showWizard, setShowWizard] = useState(false);
  const [goal, setGoal] = useState('');
  const [technology, setTechnology] = useState('');

  const pathTemplates = [
    { goal: 'Learn Web Development', tech: 'JavaScript' },
    { goal: 'Master Python Programming', tech: 'Python' },
    { goal: 'Become a Java Developer', tech: 'Java' },
    { goal: 'Learn Data Structures', tech: 'Python' },
  ];

  const handleTemplateSelect = (template) => {
    setGoal(template.goal);
    setTechnology(template.tech);
    setShowWizard(true);
  };

  useEffect(() => {
    loadPath();
  }, [userId]);

  const loadPath = async () => {
    setLoading(true);
    try {
      const response = await fetch(`http://localhost:5000/api/v1/learning-paths/${userId}`, {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      const data = await response.json();
      if (response.ok && data.data.path) {
        setPath(data.data.path);
      }
    } catch (err) {
      console.error('Failed to load path:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleGeneratePath = async () => {
    if (!goal.trim()) return;

    setLoading(true);
    try {
      const response = await fetch('http://localhost:5000/api/v1/learning-paths/generate', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify({ user_id: userId, goal, technology })
      });

      const data = await response.json();
      if (response.ok) {
        setPath(data.data.path);
        setShowWizard(false);
      }
    } catch (err) {
      console.error('Failed to generate path:', err);
    } finally {
      setLoading(false);
    }
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case 'completed': return '✓';
      case 'in_progress': return '⟳';
      default: return '○';
    }
  };

  const getStatusClass = (status) => {
    switch (status) {
      case 'completed': return 'completed';
      case 'in_progress': return 'in-progress';
      default: return 'not-started';
    }
  };

  return (
    <div className="learning-path">
      <div className="path-header">
        <h2>Learning Path</h2>
        <button onClick={() => setShowWizard(true)} className="btn-primary">
          Generate New Path
        </button>
      </div>

      {!path && !loading && (
        <div className="path-templates">
          <h3>Quick Start Templates</h3>
          <div className="template-grid">
            {pathTemplates.map((template, index) => (
              <div
                key={index}
                className="template-card"
                onClick={() => handleTemplateSelect(template)}
              >
                <h4>{template.goal}</h4>
                <p>Technology: {template.tech}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      {showWizard && (
        <div className="wizard-modal">
          <div className="wizard-content">
            <h3>Create Learning Path</h3>
            <input
              type="text"
              value={goal}
              onChange={(e) => setGoal(e.target.value)}
              placeholder="What do you want to learn?"
              className="wizard-input"
            />
            <input
              type="text"
              value={technology}
              onChange={(e) => setTechnology(e.target.value)}
              placeholder="Technology (optional)"
              className="wizard-input"
            />
            <div className="wizard-actions">
              <button onClick={handleGeneratePath} disabled={loading} className="btn-primary">
                Generate
              </button>
              <button onClick={() => setShowWizard(false)} className="btn-secondary">
                Cancel
              </button>
            </div>
          </div>
        </div>
      )}

      {loading && <div className="loading">Loading...</div>}

      {path && (
        <div className="path-container">
          <div className="path-info">
            <h3>{path.goal}</h3>
            <div className="progress-bar">
              <div 
                className="progress-fill" 
                style={{ width: `${path.completion_percentage || 0}%` }}
              />
            </div>
            <p>{Math.round(path.completion_percentage || 0)}% Complete</p>
          </div>

          <div className="concepts-timeline">
            {path.concepts && path.concepts.map((concept, index) => (
              <div key={index} className={`concept-item ${getStatusClass(concept.status)}`}>
                <div className="concept-icon">{getStatusIcon(concept.status)}</div>
                <div className="concept-details">
                  <h4>{concept.name}</h4>
                  {concept.description && <p>{concept.description}</p>}
                  {concept.status === 'in_progress' && (
                    <span className="current-badge">Current</span>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

export default LearningPath;
