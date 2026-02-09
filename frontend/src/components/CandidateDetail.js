import React from 'react';
import './CandidateDetail.css';

function CandidateDetail({ candidate, onClose, onStartInterview, onScheduleInterview }) {
  const {
    profile,
    score_breakdown,
    rank,
    fit_category,
    reason,
    adaptability_reason,
    suggested_questions,
    resume_summary
  } = candidate;

  const getFitCategoryClass = (category) => {
    switch (category.toLowerCase()) {
      case 'strong':
        return 'fit-strong';
      case 'probable':
        return 'fit-probable';
      case 'weak':
        return 'fit-weak';
      default:
        return '';
    }
  };

  return (
    <div className="detail-overlay" onClick={onClose}>
      <div className="detail-modal" onClick={(e) => e.stopPropagation()}>
        <button className="close-button" onClick={onClose}>
          ×
        </button>

        <div className="detail-header">
          <div className="detail-title-section">
            <h2>{profile.name}</h2>
            <div className="detail-badges">
              {candidate.recommended_track && (
                <span className={`track-badge-detail ${candidate.recommended_track === 'Non-Guidewire BA' ? 'non-guidewire' : 'guidewire'}`}>
                  {candidate.recommended_track}
                </span>
              )}
              {rank > 0 && (
                <>
                  <span className={`fit-badge ${getFitCategoryClass(fit_category)}`}>
                    {fit_category} Fit
                  </span>
                  <span className="rank-badge">Rank #{rank}</span>
                  {score_breakdown && (
                    <span className="score-badge" style={{
                      backgroundColor: score_breakdown.final_score >= 70 ? '#4caf50' :
                                       score_breakdown.final_score >= 50 ? '#ff9800' : '#f44336'
                    }}>
                      Score: {score_breakdown.final_score.toFixed(1)}
                    </span>
                  )}
                </>
              )}
            </div>
          </div>
        </div>

        <div className="detail-content">
          {candidate.disclaimer && (
            <div className="disclaimer-box">
              <strong>⚠️ Disclaimer:</strong> {candidate.disclaimer}
            </div>
          )}

          {candidate.filter_result && (
            <div className={`filter-result-box ${candidate.filter_result.status === 'FAIL' ? 'filter-fail' : candidate.filter_result.status === 'UNKNOWN' ? 'filter-unknown' : 'filter-pass'}`}>
              <strong>Filter Status: {candidate.filter_result.status}</strong>
              <ul>
                {candidate.filter_result.filter_reasons.map((reason, idx) => (
                  <li key={idx}>{reason}</li>
                ))}
              </ul>
            </div>
          )}

          <div className="detail-section">
            <h3>Overall Assessment</h3>
            <p className="reason-text">{reason}</p>
          </div>

          {score_breakdown ? (
            <div className="detail-section">
              <h3>Score Breakdown</h3>
              <div className="score-breakdown">
                <div className="score-item">
                  <div className="score-label">Direct Match (40% weight)</div>
                  <div className="score-bar-container">
                    <div
                      className="score-bar"
                      style={{
                        width: `${score_breakdown.direct_match_score}%`,
                        backgroundColor: '#667eea'
                      }}
                    />
                    <span className="score-value">{score_breakdown.direct_match_score.toFixed(1)}</span>
                  </div>
                  <p className="score-explanation">{score_breakdown.direct_match_explanation}</p>
                </div>

                <div className="score-item">
                  <div className="score-label">Adjacent Match (35% weight) - Toyota Analogy</div>
                  <div className="score-bar-container">
                    <div
                      className="score-bar"
                      style={{
                        width: `${score_breakdown.adjacent_match_score}%`,
                        backgroundColor: '#764ba2'
                      }}
                    />
                    <span className="score-value">{score_breakdown.adjacent_match_score.toFixed(1)}</span>
                  </div>
                  <p className="score-explanation">{score_breakdown.adjacent_match_explanation}</p>
                </div>

                <div className="score-item">
                  <div className="score-label">Adaptability (25% weight)</div>
                  <div className="score-bar-container">
                    <div
                      className="score-bar"
                      style={{
                        width: `${score_breakdown.adaptability_score}%`,
                        backgroundColor: '#f093fb'
                      }}
                    />
                    <span className="score-value">{score_breakdown.adaptability_score.toFixed(1)}</span>
                  </div>
                  <p className="score-explanation">{score_breakdown.adaptability_explanation}</p>
                  
                  {score_breakdown.adaptability_breakdown && (
                    <div className="adaptability-rubric">
                      <h4>Adaptability Rubric Breakdown:</h4>
                      <div className="rubric-items">
                        <div className="rubric-item">
                          <strong>Breadth of Skills:</strong> {score_breakdown.adaptability_breakdown.breadth_of_skills?.score || 0}/{score_breakdown.adaptability_breakdown.breadth_of_skills?.max || 25}
                          <span className="rubric-reason">{score_breakdown.adaptability_breakdown.breadth_of_skills?.reason}</span>
                        </div>
                        <div className="rubric-item">
                          <strong>Cross-Module Experience:</strong> {score_breakdown.adaptability_breakdown.cross_module_experience?.score || 0}/{score_breakdown.adaptability_breakdown.cross_module_experience?.max || 30}
                          <span className="rubric-reason">{score_breakdown.adaptability_breakdown.cross_module_experience?.reason}</span>
                        </div>
                        <div className="rubric-item">
                          <strong>Delivery Experience:</strong> {score_breakdown.adaptability_breakdown.delivery_experience?.score || 0}/{score_breakdown.adaptability_breakdown.delivery_experience?.max || 25}
                          <span className="rubric-reason">{score_breakdown.adaptability_breakdown.delivery_experience?.reason}</span>
                        </div>
                        <div className="rubric-item">
                          <strong>Integration Experience:</strong> {score_breakdown.adaptability_breakdown.integration_experience?.score || 0}/{score_breakdown.adaptability_breakdown.integration_experience?.max || 20}
                          <span className="rubric-reason">{score_breakdown.adaptability_breakdown.integration_experience?.reason}</span>
                        </div>
                      </div>
                    </div>
                  )}
                </div>
              </div>
            </div>
          ) : (
            <div className="detail-section">
              <h3>Score Breakdown</h3>
              <p className="reason-text">Candidate was filtered out before ranking. No score available.</p>
            </div>
          )}

          <div className="detail-section">
            <h3>Adaptability Analysis</h3>
            <div className="adaptability-box">
              <p className="adaptability-text">{adaptability_reason}</p>
              <p className="analogy-note">
                <strong>Analogy:</strong> Just like a driver who can drive a Toyota Innova can adapt to a Toyota Fortuner, 
                candidates with similar ecosystem experience can adapt to related technologies.
              </p>
            </div>
          </div>

          <div className="detail-section">
            <h3>Candidate Profile</h3>
            <div className="profile-grid">
              <div className="profile-item">
                <strong>Experience:</strong> {profile.years_of_experience.toFixed(1)} years
              </div>
              <div className="profile-item">
                <strong>Primary Skills:</strong>
                <div className="skills-list">
                  {profile.primary_skills.map((skill, idx) => (
                    <span key={idx} className="skill-tag">{skill}</span>
                  ))}
                </div>
              </div>
              {profile.adjacent_skills.length > 0 && (
                <div className="profile-item">
                  <strong>Adjacent Skills:</strong>
                  <div className="skills-list">
                    {profile.adjacent_skills.map((skill, idx) => (
                      <span key={idx} className="skill-tag adjacent">{skill}</span>
                    ))}
                  </div>
                </div>
              )}
              {profile.domain_experience.length > 0 && (
                <div className="profile-item">
                  <strong>Domain Experience:</strong>
                  <div className="skills-list">
                    {profile.domain_experience.map((exp, idx) => (
                      <span key={idx} className="skill-tag domain">{exp}</span>
                    ))}
                  </div>
                </div>
              )}
            </div>
          </div>

          <div className="detail-section">
            <h3>Resume Summary</h3>
            <div className="resume-summary">
              <p>{resume_summary}</p>
            </div>
          </div>

          <div className="detail-section">
            <h3>Suggested Interview Questions</h3>
            <ul className="questions-list">
              {suggested_questions.map((question, idx) => (
                <li key={idx}>{question}</li>
              ))}
            </ul>
          </div>

          <div className="detail-section">
            <h3>Interview Actions</h3>
            <div className="interview-actions">
              <button 
                onClick={() => {
                  if (onStartInterview) {
                    onStartInterview(profile.id, profile.name);
                  }
                }}
                className="start-interview-button"
              >
                🎤 Start Interview Session
              </button>
              <button 
                onClick={() => {
                  if (onScheduleInterview) {
                    onScheduleInterview(profile.id, profile.name);
                  }
                }}
                className="schedule-interview-button"
              >
                📅 Schedule Interview
              </button>
            </div>
            <p className="interview-note">
              Start a real-time interview session or schedule an interview with email invite.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}

export default CandidateDetail;

