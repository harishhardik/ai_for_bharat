import { useState } from 'react';
import './CodeEditor.css';

function CodeEditor({ token }) {
  const [code, setCode] = useState('');
  const [language, setLanguage] = useState('python');
  const [mode, setMode] = useState('analyze');
  const [errorMessage, setErrorMessage] = useState('');
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const languages = ['python', 'javascript', 'java', 'cpp'];

  const sampleCode = {
    python: `def factorial(n):
    if n <= 1:
        return 1
    return n * factorial(n - 1)

print(factorial(5))`,
    javascript: `function fibonacci(n) {
  if (n <= 1) return n;
  return fibonacci(n - 1) + fibonacci(n - 2);
}

console.log(fibonacci(10));`,
    java: `public class HelloWorld {
    public static void main(String[] args) {
        System.out.println("Hello, World!");
    }
}`,
    cpp: `#include <iostream>
using namespace std;

int main() {
    cout << "Hello, World!" << endl;
    return 0;
}`
  };

  const loadSample = () => {
    setCode(sampleCode[language]);
  };

  const handleAnalyze = async () => {
    if (!code.trim()) {
      setError('Please enter some code');
      return;
    }

    setLoading(true);
    setError('');
    setResult(null);

    try {
      const endpoint = mode === 'analyze' ? '/analyze' : '/debug';
      const body = mode === 'analyze' 
        ? { code, language }
        : { code, language, error_message: errorMessage };

      const response = await fetch(`http://localhost:5000/api/v1/code${endpoint}`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify(body)
      });

      const data = await response.json();
      if (response.ok) {
        setResult(data.data);
      } else {
        setError(data.error?.message || 'Analysis failed');
      }
    } catch (err) {
      setError('Network error. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleSaveSnippet = async () => {
    if (!code.trim()) {
      setError('Please enter some code');
      return;
    }

    const title = prompt('Enter a title for this snippet:');
    if (!title) return;

    const tags = prompt('Enter tags (comma-separated):');
    const tagArray = tags ? tags.split(',').map(t => t.trim()) : [];

    setLoading(true);
    try {
      const response = await fetch('http://localhost:5000/api/v1/code/save-snippet', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify({
          code,
          language,
          title,
          tags: tagArray
        })
      });

      const data = await response.json();
      if (response.ok) {
        alert('Snippet saved successfully!');
      } else {
        setError(data.error?.message || 'Failed to save snippet');
      }
    } catch (err) {
      setError('Network error. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="code-editor">
      <h2>Code Editor</h2>

      <div className="editor-container">
        <div className="editor-header">
          <div className="mode-selector">
            <button
              className={`mode-btn ${mode === 'analyze' ? 'active' : ''}`}
              onClick={() => setMode('analyze')}
            >
              Analyze
            </button>
            <button
              className={`mode-btn ${mode === 'debug' ? 'active' : ''}`}
              onClick={() => setMode('debug')}
            >
              Debug
            </button>
          </div>

          <div className="header-controls">
            <select
              value={language}
              onChange={(e) => setLanguage(e.target.value)}
              className="language-selector"
            >
              {languages.map(lang => (
                <option key={lang} value={lang}>
                  {lang.charAt(0).toUpperCase() + lang.slice(1)}
                </option>
              ))}
            </select>
            <button onClick={loadSample} className="btn-sample">
              Load Sample
            </button>
          </div>
        </div>

        <textarea
          value={code}
          onChange={(e) => setCode(e.target.value)}
          placeholder="Enter your code here..."
          className="code-textarea"
          disabled={loading}
        />

        {mode === 'debug' && (
          <input
            type="text"
            value={errorMessage}
            onChange={(e) => setErrorMessage(e.target.value)}
            placeholder="Enter the error message you're seeing..."
            className="error-input"
            disabled={loading}
          />
        )}

        <div className="editor-actions">
          <button
            onClick={handleAnalyze}
            disabled={loading}
            className="btn-primary"
          >
            {loading ? 'Processing...' : mode === 'analyze' ? 'Analyze Code' : 'Debug Code'}
          </button>
          <button
            onClick={handleSaveSnippet}
            disabled={loading}
            className="btn-secondary"
          >
            Save Snippet
          </button>
        </div>
      </div>

      {error && <div className="error-message">{error}</div>}

      {result && (
        <div className="results-container">
          <h3>Analysis Results</h3>

          {result.errors && result.errors.length > 0 && (
            <div className="result-section errors">
              <h4>Errors:</h4>
              <ul>
                {result.errors.map((err, index) => (
                  <li key={index}>{err}</li>
                ))}
              </ul>
            </div>
          )}

          {result.issues && result.issues.length > 0 && (
            <div className="result-section issues">
              <h4>Issues:</h4>
              <ul>
                {result.issues.map((issue, index) => (
                  <li key={index}>{issue}</li>
                ))}
              </ul>
            </div>
          )}

          {result.improvements && result.improvements.length > 0 && (
            <div className="result-section improvements">
              <h4>Suggested Improvements:</h4>
              <ul>
                {result.improvements.map((improvement, index) => (
                  <li key={index}>{improvement}</li>
                ))}
              </ul>
            </div>
          )}

          {result.explanation && (
            <div className="result-section explanation">
              <h4>Explanation:</h4>
              <p>{result.explanation}</p>
            </div>
          )}

          {result.fix_steps && result.fix_steps.length > 0 && (
            <div className="result-section fix-steps">
              <h4>How to Fix:</h4>
              <ol>
                {result.fix_steps.map((step, index) => (
                  <li key={index}>{step}</li>
                ))}
              </ol>
            </div>
          )}

          {result.quality_score !== undefined && (
            <div className="quality-score">
              <span>Quality Score: </span>
              <strong>{result.quality_score}/100</strong>
            </div>
          )}
        </div>
      )}
    </div>
  );
}

export default CodeEditor;
