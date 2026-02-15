import { useState, useEffect } from 'react';
import './Dashboard.css';

function Dashboard({ token, userId }) {
  const [progress, setProgress] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadProgress();
  }, [userId]);

  const loadProgress = async () => {
    try {
      const response = await fetch(`http://localhost:5000/api/v1/progress/${userId}`, {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      const data = await response.json();
      if (response.ok) {
        setProgress(data.data);
      }
    } catch (err) {
      console.error('Failed to load progress:', err);
    } finally {
      setLoading(false);
    }
  };

  if (loading) return <div className="loading">Loading...</div>;
  
  // Show sample data for new users
  if (!progress || !progress.concepts_mastered) {
    return (
      <div className="dashboard">
        <h2>Progress Dashboard</h2>
        <p className="welcome-message">Welcome! Start your learning journey by exploring the features below.</p>

        <div className="stats-grid">
          <div className="stat-card">
            <div className="stat-icon">📚</div>
            <div className="stat-content">
              <h3>0</h3>
              <p>Concepts Mastered</p>
            </div>
          </div>

          <div className="stat-card">
            <div className="stat-icon">⏱️</div>
            <div className="stat-content">
              <h3>0h</h3>
              <p>Time Spent Learning</p>
            </div>
          </div>

          <div className="stat-card">
            <div className="stat-icon">📈</div>
            <div className="stat-content">
              <h3>0%</h3>
              <p>Path Completion</p>
            </div>
          </div>

          <div className="stat-card">
            <div className="stat-icon">💻</div>
            <div className="stat-content">
              <h3>0</h3>
              <p>Code Snippets</p>
            </div>
          </div>
        </div>

        <div className="getting-started">
          <h3>Getting Started</h3>
          <div className="feature-cards">
            <div className="feature-card">
              <h4>🎓 Concept Explorer</h4>
              <p>Learn programming concepts with AI-powered explanations</p>
            </div>
            <div className="feature-card">
              <h4>💻 Code Editor</h4>
              <p>Analyze and debug your code with intelligent suggestions</p>
            </div>
            <div className="feature-card">
              <h4>🎯 Learning Path</h4>
              <p>Follow a personalized roadmap to achieve your goals</p>
            </div>
            <div className="feature-card">
              <h4>✓ Task Manager</h4>
              <p>Organize your learning objectives and track progress</p>
            </div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="dashboard">
      <h2>Progress Dashboard</h2>

      <div className="stats-grid">
        <div className="stat-card">
          <div className="stat-icon">📚</div>
          <div className="stat-content">
            <h3>{progress.concepts_mastered || 0}</h3>
            <p>Concepts Mastered</p>
          </div>
        </div>

        <div className="stat-card">
          <div className="stat-icon">⏱️</div>
          <div className="stat-content">
            <h3>{Math.round((progress.time_spent || 0) / 60)}h</h3>
            <p>Time Spent Learning</p>
          </div>
        </div>

        <div className="stat-card">
          <div className="stat-icon">📈</div>
          <div className="stat-content">
            <h3>{progress.completion_percentage || 0}%</h3>
            <p>Path Completion</p>
          </div>
        </div>

        <div className="stat-card">
          <div className="stat-icon">💻</div>
          <div className="stat-content">
            <h3>{progress.code_snippets_saved || 0}</h3>
            <p>Code Snippets</p>
          </div>
        </div>
      </div>

      {progress.skill_profiles && progress.skill_profiles.length > 0 && (
        <div className="skills-section">
          <h3>Skill Levels</h3>
          <div className="skills-list">
            {progress.skill_profiles.map((skill, index) => (
              <div key={index} className="skill-item">
                <div className="skill-header">
                  <span className="skill-name">{skill.technology}</span>
                  <span className="skill-level">{skill.skill_level}</span>
                </div>
                <div className="skill-bar">
                  <div 
                    className="skill-fill" 
                    style={{ width: `${skill.proficiency_score || 0}%` }}
                  />
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {progress.recent_activities && progress.recent_activities.length > 0 && (
        <div className="activities-section">
          <h3>Recent Activity</h3>
          <div className="activities-list">
            {progress.recent_activities.map((activity, index) => (
              <div key={index} className="activity-item">
                <div className="activity-icon">
                  {activity.activity_type === 'concept_learned' && '💡'}
                  {activity.activity_type === 'code_analyzed' && '💻'}
                  {activity.activity_type === 'task_completed' && '✓'}
                </div>
                <div className="activity-details">
                  <p className="activity-type">{activity.activity_type.replace('_', ' ')}</p>
                  {activity.concept && <p className="activity-concept">{activity.concept}</p>}
                  <p className="activity-time">{new Date(activity.timestamp * 1000).toLocaleDateString()}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

export default Dashboard;
