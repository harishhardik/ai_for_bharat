import { useState } from 'react';
import './ConceptExplorer.css';

function ConceptExplorer({ token }) {
  const [concept, setConcept] = useState('');
  const [technology, setTechnology] = useState('');
  const [explanation, setExplanation] = useState(null);
  const [prerequisites, setPrerequisites] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const popularConcepts = [
    { name: 'Recursion', tech: 'Python' },
    { name: 'Promises', tech: 'JavaScript' },
    { name: 'Inheritance', tech: 'Java' },
    { name: 'Pointers', tech: 'C++' },
    { name: 'Closures', tech: 'JavaScript' },
    { name: 'Decorators', tech: 'Python' },
  ];

  const handleQuickSelect = (conceptName, tech) => {
    setConcept(conceptName);
    setTechnology(tech);
  };

  const handleExplain = async () => {
    if (!concept.trim()) {
      setError('Please enter a concept');
      return;
    }

    setLoading(true);
    setError('');
    try {
      const response = await fetch('http://localhost:5000/api/v1/concepts/explain', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify({ concept, technology })
      });

      const data = await response.json();
      if (response.ok) {
        setExplanation(data.data);
        loadPrerequisites(data.data.concept_id);
      } else {
        setError(data.error?.message || 'Failed to get explanation');
      }
    } catch (err) {
      setError('Network error. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const loadPrerequisites = async (conceptId) => {
    try {
      const response = await fetch(
        `http://localhost:5000/api/v1/concepts/prerequisites/${conceptId}`,
        {
          headers: { 'Authorization': `Bearer ${token}` }
        }
      );

      const data = await response.json();
      if (response.ok) {
        setPrerequisites(data.data.prerequisites || []);
      }
    } catch (err) {
      console.error('Failed to load prerequisites:', err);
    }
  };

  const handleAlternativeExplanation = async () => {
    if (!explanation) return;

    setLoading(true);
    setError('');
    try {
      const response = await fetch(
        'http://localhost:5000/api/v1/concepts/alternative-explanation',
        {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${token}`
          },
          body: JSON.stringify({ concept_id: explanation.concept_id })
        }
      );

      const data = await response.json();
      if (response.ok) {
        setExplanation(data.data);
      } else {
        setError(data.error?.message || 'Failed to get alternative explanation');
      }
    } catch (err) {
      setError('Network error. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="concept-explorer">
      <h2>Concept Explorer</h2>
      
      <div className="popular-concepts">
        <p>Popular concepts:</p>
        <div className="concept-chips">
          {popularConcepts.map((item, index) => (
            <button
              key={index}
              onClick={() => handleQuickSelect(item.name, item.tech)}
              className="concept-chip"
            >
              {item.name} ({item.tech})
            </button>
          ))}
        </div>
      </div>

      <div className="search-section">
        <div className="input-group">
          <input
            type="text"
            value={concept}
            onChange={(e) => setConcept(e.target.value)}
            placeholder="Enter a concept (e.g., recursion, promises, inheritance)"
            className="concept-input"
            disabled={loading}
          />
          <input
            type="text"
            value={technology}
            onChange={(e) => setTechnology(e.target.value)}
            placeholder="Technology (optional, e.g., Python, JavaScript)"
            className="technology-input"
            disabled={loading}
          />
        </div>
        <button 
          onClick={handleExplain} 
          disabled={loading}
          className="btn-primary"
        >
          {loading ? 'Loading...' : 'Explain'}
        </button>
      </div>

      {error && <div className="error-message">{error}</div>}

      {explanation && (
        <div className="explanation-section">
          <div className="explanation-header">
            <h3>{explanation.concept}</h3>
            <button 
              onClick={handleAlternativeExplanation}
              disabled={loading}
              className="btn-secondary"
            >
              Try Alternative Explanation
            </button>
          </div>

          <div className="explanation-content">
            <p>{explanation.explanation}</p>
          </div>

          {explanation.examples && explanation.examples.length > 0 && (
            <div className="examples-section">
              <h4>Examples:</h4>
              {explanation.examples.map((example, index) => (
                <pre key={index} className="code-example">
                  <code>{example}</code>
                </pre>
              ))}
            </div>
          )}

          {prerequisites.length > 0 && (
            <div className="prerequisites-section">
              <h4>Prerequisites:</h4>
              <ul className="prerequisites-list">
                {prerequisites.map((prereq, index) => (
                  <li key={index}>
                    <strong>{prereq.name}</strong>
                    {prereq.description && <p>{prereq.description}</p>}
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}
    </div>
  );
}

export default ConceptExplorer;
