import React, { useState, useEffect } from 'react';
import './InterviewSession.css';

function InterviewSession({ candidateId, candidateName, onClose }) {
  const [sessionId, setSessionId] = useState(null);
  const [session, setSession] = useState(null);
  const [status, setStatus] = useState('scheduled'); // scheduled, in_progress, completed
  const [currentQuestion, setCurrentQuestion] = useState('');
  const [currentAnswer, setCurrentAnswer] = useState('');
  const [evaluation, setEvaluation] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [insights, setInsights] = useState([]);
  const [competencyScores, setCompetencyScores] = useState([]);

  useEffect(() => {
    // Create interview session on mount
    createSession();
  }, []);

  const createSession = async () => {
    try {
      setLoading(true);
      const response = await fetch('http://localhost:8000/interviews', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          candidate_id: candidateId,
          interviewer_name: 'Interviewer'
        })
      });
      const data = await response.json();
      setSessionId(data.id);
      setSession(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const startInterview = async () => {
    try {
      setLoading(true);
      const response = await fetch(`http://localhost:8000/interviews/${sessionId}/start`, {
        method: 'POST'
      });
      const data = await response.json();
      setSession(data);
      setStatus('in_progress');
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const askQuestion = async () => {
    if (!currentQuestion.trim()) return;
    
    try {
      setLoading(true);
      const response = await fetch(`http://localhost:8000/interviews/${sessionId}/ask?question=${encodeURIComponent(currentQuestion)}`, {
        method: 'POST'
      });
      const data = await response.json();
      setSession(data);
      setCurrentQuestion('');
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const submitAnswer = async () => {
    if (!currentAnswer.trim() || !session?.current_question) return;
    
    try {
      setLoading(true);
      setError(null);
      const response = await fetch(`http://localhost:8000/interviews/${sessionId}/answer`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          answer_text: currentAnswer,
          question: session.current_question
        })
      });
      
      if (!response.ok) {
        throw new Error('Failed to evaluate answer');
      }
      
      const data = await response.json();
      setEvaluation(data);
      
      // Update insights and competency scores
      setInsights(prev => [...prev, ...(data.insights || [])]);
      setCompetencyScores(prev => {
        const updated = [...prev];
        data.competency_scores?.forEach(newScore => {
          const existing = updated.findIndex(s => s.competency === newScore.competency);
          if (existing >= 0) {
            updated[existing] = newScore;
          } else {
            updated.push(newScore);
          }
        });
        return updated;
      });
      
      // Refresh session
      const sessionResponse = await fetch(`http://localhost:8000/interviews/${sessionId}`);
      const sessionData = await sessionResponse.json();
      setSession(sessionData);
      
      setCurrentAnswer('');
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const endInterview = async () => {
    try {
      setLoading(true);
      const response = await fetch(`http://localhost:8000/interviews/${sessionId}/end`, {
        method: 'POST'
      });
      const data = await response.json();
      setSession(data);
      setStatus('completed');
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const getInsightIcon = (type) => {
    switch (type) {
      case 'red_flag': return '🚩';
      case 'insight': return '💡';
      case 'context': return '📋';
      case 'suggestion': return '💬';
      default: return 'ℹ️';
    }
  };

  const getScoreColor = (score) => {
    if (score >= 80) return '#4caf50';
    if (score >= 60) return '#ff9800';
    return '#f44336';
  };

  if (!sessionId) {
    return (
      <div className="interview-overlay">
        <div className="interview-modal">
          <div className="loading">Creating interview session...</div>
        </div>
      </div>
    );
  }

  return (
    <div className="interview-overlay" onClick={onClose}>
      <div className="interview-modal" onClick={(e) => e.stopPropagation()}>
        <div className="interview-header">
          <div>
            <h2>Interview: {candidateName}</h2>
            <span className={`status-badge status-${status}`}>{status.replace('_', ' ')}</span>
          </div>
          <button className="close-button" onClick={onClose}>×</button>
        </div>

        <div className="interview-content">
          {error && (
            <div className="error-message">
              <strong>Error:</strong> {error}
            </div>
          )}

          {status === 'scheduled' && (
            <div className="interview-start">
              <p>Ready to start the interview?</p>
              <button onClick={startInterview} className="start-button" disabled={loading}>
                {loading ? 'Starting...' : 'Start Interview'}
              </button>
            </div>
          )}

          {status === 'in_progress' && (
            <div className="interview-main">
              <div className="interview-left">
                <div className="question-section">
                  <h3>Ask Question</h3>
                  <textarea
                    value={currentQuestion}
                    onChange={(e) => setCurrentQuestion(e.target.value)}
                    placeholder="Type your question here..."
                    className="question-input"
                    rows="3"
                  />
                  <button onClick={askQuestion} className="ask-button" disabled={loading || !currentQuestion.trim()}>
                    Ask Question
                  </button>
                </div>

                {session?.current_question && (
                  <div className="current-question-display">
                    <strong>Current Question:</strong>
                    <p>{session.current_question}</p>
                  </div>
                )}

                <div className="answer-section">
                  <h3>Candidate Answer</h3>
                  <textarea
                    value={currentAnswer}
                    onChange={(e) => setCurrentAnswer(e.target.value)}
                    placeholder="Enter candidate's answer here..."
                    className="answer-input"
                    rows="5"
                  />
                  <button 
                    onClick={submitAnswer} 
                    className="submit-button"
                    disabled={loading || !currentAnswer.trim() || !session?.current_question}
                  >
                    {loading ? 'Evaluating...' : 'Submit & Evaluate'}
                  </button>
                </div>

                {evaluation && (
                  <div className="evaluation-result">
                    <h3>Evaluation Result</h3>
                    <div className="overall-assessment">
                      <strong>Assessment:</strong> {evaluation.overall_assessment}
                    </div>
                    
                    {evaluation.follow_up_questions && evaluation.follow_up_questions.length > 0 && (
                      <div className="follow-up-questions">
                        <strong>Suggested Follow-up Questions:</strong>
                        <ul>
                          {evaluation.follow_up_questions.map((q, idx) => (
                            <li key={idx} onClick={() => setCurrentQuestion(q)} className="follow-up-item">
                              {q}
                            </li>
                          ))}
                        </ul>
                      </div>
                    )}
                  </div>
                )}

                <button onClick={endInterview} className="end-button" disabled={loading}>
                  End Interview
                </button>
              </div>

              <div className="interview-right">
                <div className="insights-panel">
                  <h3>Real-time Insights</h3>
                  <div className="insights-list">
                    {insights.length === 0 ? (
                      <p className="empty-insights">No insights yet. Submit an answer to see insights.</p>
                    ) : (
                      insights.map((insight, idx) => (
                        <div key={idx} className={`insight-item insight-${insight.priority}`}>
                          <span className="insight-icon">{getInsightIcon(insight.type)}</span>
                          <div className="insight-content">
                            <div className="insight-message">{insight.message}</div>
                            {insight.related_competency && (
                              <div className="insight-competency">{insight.related_competency}</div>
                            )}
                          </div>
                        </div>
                      ))
                    )}
                  </div>
                </div>

                <div className="competency-panel">
                  <h3>Competency Scores</h3>
                  <div className="competency-scores">
                    {competencyScores.length === 0 ? (
                      <p className="empty-competencies">No scores yet. Submit answers to see competency scores.</p>
                    ) : (
                      competencyScores.map((score, idx) => (
                        <div key={idx} className="competency-item">
                          <div className="competency-name">{score.competency}</div>
                          <div className="score-bar-container">
                            <div
                              className="score-bar"
                              style={{
                                width: `${score.score}%`,
                                backgroundColor: getScoreColor(score.score)
                              }}
                            />
                            <span className="score-value">{score.score.toFixed(0)}</span>
                          </div>
                          {score.evidence && (
                            <div className="score-evidence">{score.evidence}</div>
                          )}
                        </div>
                      ))
                    )}
                  </div>
                </div>
              </div>
            </div>
          )}

          {status === 'completed' && (
            <div className="interview-completed">
              <h3>Interview Completed</h3>
              <p>Final competency scores and insights are available.</p>
              <button onClick={onClose} className="close-session-button">Close</button>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export default InterviewSession;

