import React from 'react';
import './CandidateTable.css';

function CandidateTable({ candidates, onCandidateClick, onScheduleInterview, isFilteredOut = false }) {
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

  const getScoreColor = (score) => {
    if (score >= 70) return '#4caf50';
    if (score >= 50) return '#ff9800';
    return '#f44336';
  };

  return (
    <div className="candidate-table-container">
      <div className={`table-header ${isFilteredOut ? 'filtered-header' : ''}`}>
        <h2>{isFilteredOut ? 'Filtered Out Candidates' : 'Ranked Candidates'} ({candidates.length})</h2>
        <p className="table-subtitle">
          {isFilteredOut 
            ? 'Candidates that failed hard filters. Click to view details.'
            : 'Click on a candidate to view detailed information'}
        </p>
        {!isFilteredOut && candidates.length > 0 && candidates[0].recommended_track && (
          <div className="track-badges">
            {candidates.filter(c => c.recommended_track === 'Guidewire BA').length > 0 && (
              <span className="track-badge guidewire">Guidewire BA: {candidates.filter(c => c.recommended_track === 'Guidewire BA').length}</span>
            )}
            {candidates.filter(c => c.recommended_track === 'Non-Guidewire BA').length > 0 && (
              <span className="track-badge non-guidewire">Non-Guidewire BA: {candidates.filter(c => c.recommended_track === 'Non-Guidewire BA').length}</span>
            )}
          </div>
        )}
      </div>
      
      <div className="table-wrapper">
        <table className="candidate-table">
          <thead>
            <tr>
              {!isFilteredOut && <th>Rank</th>}
              <th>Name</th>
              {!isFilteredOut && <th>Score</th>}
              {!isFilteredOut && <th>Fit Category</th>}
              <th>Experience</th>
              <th>Top Skills</th>
              {isFilteredOut ? <th>Filter Reasons</th> : <th>Reason</th>}
              {!isFilteredOut && <th>Action</th>}
            </tr>
          </thead>
          <tbody>
            {candidates.map((candidate) => (
              <tr
                key={candidate.id}
                onClick={() => onCandidateClick(candidate.id)}
                className="candidate-row"
              >
                {!isFilteredOut && (
                  <td className="rank-cell">
                    <span className="rank-badge">#{candidate.rank}</span>
                  </td>
                )}
                <td className="name-cell">{candidate.name}</td>
                {!isFilteredOut && (
                  <>
                    <td className="score-cell">
                      <span
                        className="score-badge"
                        style={{ backgroundColor: getScoreColor(candidate.final_score) }}
                      >
                        {candidate.final_score.toFixed(1)}
                      </span>
                    </td>
                    <td>
                      <span className={`fit-badge ${getFitCategoryClass(candidate.fit_category)}`}>
                        {candidate.fit_category}
                      </span>
                    </td>
                  </>
                )}
                <td>{candidate.years_of_experience.toFixed(1)} yrs</td>
                <td className="skills-cell">
                  <div className="skills-list">
                    {candidate.primary_skills.slice(0, 3).map((skill, idx) => (
                      <span key={idx} className="skill-tag">
                        {skill}
                      </span>
                    ))}
                    {candidate.primary_skills.length > 3 && (
                      <span className="skill-more">+{candidate.primary_skills.length - 3}</span>
                    )}
                  </div>
                </td>
                <td className="reason-cell">
                  {isFilteredOut ? (
                    <div className="filter-reasons">
                      {candidate.filter_reasons && candidate.filter_reasons.map((reason, idx) => (
                        <span key={idx} className="filter-reason-badge">❌ {reason}</span>
                      ))}
                    </div>
                  ) : (
                    candidate.reason
                  )}
                </td>
                {!isFilteredOut && (
                  <td className="action-cell" onClick={(e) => e.stopPropagation()}>
                    <div className="action-buttons">
                      {candidate.recommended_track && (
                        <span className={`track-indicator ${candidate.recommended_track === 'Non-Guidewire BA' ? 'non-guidewire' : 'guidewire'}`}>
                          {candidate.recommended_track === 'Non-Guidewire BA' ? 'Non-GW' : 'GW'}
                        </span>
                      )}
                      {candidate.rank <= 10 && candidate.final_score >= 70 && (
                        <button
                          className="schedule-button-small"
                          onClick={() => onScheduleInterview && onScheduleInterview(candidate.id, candidate.name)}
                          title="Schedule Interview"
                        >
                          📅 Schedule
                        </button>
                      )}
                    </div>
                  </td>
                )}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

export default CandidateTable;

