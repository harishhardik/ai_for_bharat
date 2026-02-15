import { useState } from 'react';
import './MentorChat.css';

function MentorChat({ token, userId }) {
  const [sessionId, setSessionId] = useState(null);
  const [problem, setProblem] = useState('');
  const [messages, setMessages] = useState([]);
  const [userInput, setUserInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [completed, setCompleted] = useState(false);

  const exampleProblems = [
    "How do I implement a binary search algorithm?",
    "Explain how to reverse a linked list",
    "Help me understand recursion with examples",
    "How do I sort an array efficiently?",
  ];

  const handleExampleClick = (example) => {
    setProblem(example);
  };

  const handleStartSession = async () => {
    if (!problem.trim()) return;

    setLoading(true);
    try {
      const response = await fetch('http://localhost:5000/api/v1/mentor/start-session', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify({ user_id: userId, problem })
      });

      const data = await response.json();
      if (response.ok) {
        setSessionId(data.session_id);
        setMessages([
          { type: 'system', text: `Let's work through: ${problem}` },
          { type: 'mentor', text: data.first_step.instruction }
        ]);
        setProblem('');
      }
    } catch (err) {
      console.error('Failed to start session:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleSubmitAnswer = async () => {
    if (!userInput.trim() || !sessionId) return;

    const userMessage = userInput;
    setMessages(prev => [...prev, { type: 'user', text: userMessage }]);
    setUserInput('');
    setLoading(true);

    try {
      const response = await fetch('http://localhost:5000/api/v1/mentor/next-step', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify({ session_id: sessionId, user_response: userMessage })
      });

      const data = await response.json();
      if (response.ok) {
        if (data.completed) {
          setCompleted(true);
          setMessages(prev => [...prev, { 
            type: 'system', 
            text: data.summary || 'Great job! You completed the session.' 
          }]);
        } else if (data.step) {
          setMessages(prev => [...prev, { type: 'mentor', text: data.step.instruction }]);
        }
      }
    } catch (err) {
      console.error('Failed to submit answer:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleReset = () => {
    setSessionId(null);
    setMessages([]);
    setCompleted(false);
    setProblem('');
    setUserInput('');
  };

  return (
    <div className="mentor-chat">
      <h2>Mentor Mode</h2>

      {!sessionId ? (
        <div className="start-session">
          <p>Describe a problem you want to solve, and I'll guide you through it step by step.</p>
          
          <div className="example-problems">
            <p><strong>Try these examples:</strong></p>
            {exampleProblems.map((example, index) => (
              <button
                key={index}
                onClick={() => handleExampleClick(example)}
                className="example-btn"
              >
                {example}
              </button>
            ))}
          </div>

          <textarea
            value={problem}
            onChange={(e) => setProblem(e.target.value)}
            placeholder="Describe your problem or what you want to learn..."
            className="problem-input"
            disabled={loading}
          />
          <button 
            onClick={handleStartSession} 
            disabled={loading || !problem.trim()}
            className="btn-primary"
          >
            {loading ? 'Starting...' : 'Start Session'}
          </button>
        </div>
      ) : (
        <div className="chat-container">
          <div className="messages">
            {messages.map((msg, index) => (
              <div key={index} className={`message ${msg.type}`}>
                <div className="message-content">
                  {msg.text}
                </div>
              </div>
            ))}
            {loading && (
              <div className="message mentor">
                <div className="message-content typing">
                  Thinking...
                </div>
              </div>
            )}
          </div>

          {!completed && (
            <div className="input-area">
              <input
                type="text"
                value={userInput}
                onChange={(e) => setUserInput(e.target.value)}
                onKeyPress={(e) => e.key === 'Enter' && handleSubmitAnswer()}
                placeholder="Type your answer..."
                className="chat-input"
                disabled={loading}
              />
              <button 
                onClick={handleSubmitAnswer}
                disabled={loading || !userInput.trim()}
                className="btn-send"
              >
                Send
              </button>
            </div>
          )}

          {completed && (
            <button onClick={handleReset} className="btn-primary">
              Start New Session
            </button>
          )}
        </div>
      )}
    </div>
  );
}

export default MentorChat;
