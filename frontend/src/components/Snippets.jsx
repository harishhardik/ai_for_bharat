import { useState, useEffect } from 'react';
import './Snippets.css';

function Snippets({ token }) {
  const [snippets, setSnippets] = useState([]);
  const [selectedSnippet, setSelectedSnippet] = useState(null);
  const [searchTerm, setSearchTerm] = useState('');
  const [languageFilter, setLanguageFilter] = useState('');
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    loadSnippets();
  }, []);

  const loadSnippets = async () => {
    setLoading(true);
    try {
      const params = new URLSearchParams();
      if (searchTerm) params.append('search', searchTerm);
      if (languageFilter) params.append('language', languageFilter);

      const response = await fetch(
        `http://localhost:5000/api/v1/code/snippets?${params}`,
        { headers: { 'Authorization': `Bearer ${token}` } }
      );

      const data = await response.json();
      if (response.ok) {
        setSnippets(data.data.snippets || []);
      }
    } catch (err) {
      console.error('Failed to load snippets:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async (snippetId) => {
    if (!confirm('Delete this snippet?')) return;

    try {
      await fetch(`http://localhost:5000/api/v1/code/snippets/${snippetId}`, {
        method: 'DELETE',
        headers: { 'Authorization': `Bearer ${token}` }
      });
      loadSnippets();
      setSelectedSnippet(null);
    } catch (err) {
      console.error('Failed to delete snippet:', err);
    }
  };

  return (
    <div className="snippets-page">
      <h2>Code Snippets</h2>

      <div className="snippets-filters">
        <input
          type="text"
          value={searchTerm}
          onChange={(e) => setSearchTerm(e.target.value)}
          placeholder="Search snippets..."
          className="search-input"
        />
        <select
          value={languageFilter}
          onChange={(e) => setLanguageFilter(e.target.value)}
          className="language-filter"
        >
          <option value="">All Languages</option>
          <option value="python">Python</option>
          <option value="javascript">JavaScript</option>
          <option value="java">Java</option>
          <option value="cpp">C++</option>
        </select>
        <button onClick={loadSnippets} className="btn-primary">
          Search
        </button>
      </div>

      <div className="snippets-container">
        <div className="snippets-list">
          {loading ? (
            <div className="loading">Loading...</div>
          ) : snippets.length === 0 ? (
            <div className="empty-state">No snippets found</div>
          ) : (
            snippets.map(snippet => (
              <div
                key={snippet.id}
                className={`snippet-card ${selectedSnippet?.id === snippet.id ? 'selected' : ''}`}
                onClick={() => setSelectedSnippet(snippet)}
              >
                <h4>{snippet.title}</h4>
                <div className="snippet-meta">
                  <span className="language-badge">{snippet.language}</span>
                  {snippet.tags && snippet.tags.map(tag => (
                    <span key={tag} className="tag-badge">{tag}</span>
                  ))}
                </div>
                <p className="snippet-date">
                  {new Date(snippet.created_at * 1000).toLocaleDateString()}
                </p>
              </div>
            ))
          )}
        </div>

        {selectedSnippet && (
          <div className="snippet-detail">
            <div className="detail-header">
              <h3>{selectedSnippet.title}</h3>
              <button
                onClick={() => handleDelete(selectedSnippet.id)}
                className="btn-delete"
              >
                Delete
              </button>
            </div>
            {selectedSnippet.description && (
              <p className="snippet-description">{selectedSnippet.description}</p>
            )}
            <pre className="code-display">
              <code>{selectedSnippet.code}</code>
            </pre>
            {selectedSnippet.notes && (
              <div className="snippet-notes">
                <h4>Notes:</h4>
                <p>{selectedSnippet.notes}</p>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}

export default Snippets;
