import React, { useState, useEffect } from 'react';
import './JobRequirementsForm.css';

function JobRequirementsForm({ onRequirementsUpdate, onClose }) {
  const [requirements, setRequirements] = useState({
    required_skills: [],
    preferred_skills: [],
    domain_requirements: [],
    min_experience: 0,
    hard_filters: {
      guidewire_required: true,
      min_experience: null,
      max_experience: null,
      location_required: null,
      max_notice_period_days: null
    }
  });
  const [newRequiredSkill, setNewRequiredSkill] = useState('');
  const [newPreferredSkill, setNewPreferredSkill] = useState('');
  const [newDomainReq, setNewDomainReq] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  // Fetch current requirements on mount
  useEffect(() => {
    fetchRequirements();
  }, []);

  const fetchRequirements = async () => {
    try {
      const response = await fetch('http://localhost:8000/requirements');
      if (response.ok) {
        const data = await response.json();
        setRequirements({
          required_skills: data.required_skills || [],
          preferred_skills: data.preferred_skills || [],
          domain_requirements: data.domain_requirements || [],
          min_experience: data.min_experience || 0,
          hard_filters: data.hard_filters || {
            guidewire_required: true,
            min_experience: null,
            max_experience: null,
            location_required: null,
            max_notice_period_days: null
          }
        });
      }
    } catch (err) {
      console.error('Error fetching requirements:', err);
    }
  };

  const handleAddRequiredSkill = () => {
    if (newRequiredSkill.trim() && !requirements.required_skills.includes(newRequiredSkill.trim())) {
      setRequirements({
        ...requirements,
        required_skills: [...requirements.required_skills, newRequiredSkill.trim()]
      });
      setNewRequiredSkill('');
    }
  };

  const handleAddPreferredSkill = () => {
    if (newPreferredSkill.trim() && !requirements.preferred_skills.includes(newPreferredSkill.trim())) {
      setRequirements({
        ...requirements,
        preferred_skills: [...requirements.preferred_skills, newPreferredSkill.trim()]
      });
      setNewPreferredSkill('');
    }
  };

  const handleAddDomainReq = () => {
    if (newDomainReq.trim() && !requirements.domain_requirements.includes(newDomainReq.trim())) {
      setRequirements({
        ...requirements,
        domain_requirements: [...requirements.domain_requirements, newDomainReq.trim()]
      });
      setNewDomainReq('');
    }
  };

  const handleRemoveSkill = (type, index) => {
    const newList = [...requirements[type]];
    newList.splice(index, 1);
    setRequirements({
      ...requirements,
      [type]: newList
    });
  };

  const handleSave = async () => {
    try {
      setLoading(true);
      setError(null);
      
      const response = await fetch('http://localhost:8000/requirements', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(requirements),
      });

      if (!response.ok) {
        throw new Error('Failed to update requirements');
      }

      const result = await response.json();
      alert('Job requirements updated successfully! Candidates will be re-ranked.');
      
      if (onRequirementsUpdate) {
        onRequirementsUpdate(requirements);
      }
      
      if (onClose) {
        onClose();
      }
    } catch (err) {
      setError(err.message);
      console.error('Error updating requirements:', err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="requirements-form-overlay" onClick={onClose}>
      <div className="requirements-form-modal" onClick={(e) => e.stopPropagation()}>
        <div className="requirements-form-header">
          <h2>Job Requirements / Job Description</h2>
          <button className="close-button" onClick={onClose}>×</button>
        </div>

        <div className="requirements-form-content">
          {error && (
            <div className="error-message">
              <strong>Error:</strong> {error}
            </div>
          )}

          <div className="form-section">
            <label>
              <strong>Required Skills (Must-Have)</strong>
              <div className="skill-input-group">
                <input
                  type="text"
                  value={newRequiredSkill}
                  onChange={(e) => setNewRequiredSkill(e.target.value)}
                  onKeyPress={(e) => e.key === 'Enter' && handleAddRequiredSkill()}
                  placeholder="Enter required skill (e.g., Java, Python)"
                  className="skill-input"
                />
                <button onClick={handleAddRequiredSkill} className="add-button">Add</button>
              </div>
            </label>
            <div className="skills-list">
              {requirements.required_skills.map((skill, idx) => (
                <span key={idx} className="skill-tag required">
                  {skill}
                  <button onClick={() => handleRemoveSkill('required_skills', idx)} className="remove-skill">×</button>
                </span>
              ))}
              {requirements.required_skills.length === 0 && (
                <span className="empty-hint">No required skills added</span>
              )}
            </div>
          </div>

          <div className="form-section">
            <label>
              <strong>Preferred Skills (Nice-to-Have)</strong>
              <div className="skill-input-group">
                <input
                  type="text"
                  value={newPreferredSkill}
                  onChange={(e) => setNewPreferredSkill(e.target.value)}
                  onKeyPress={(e) => e.key === 'Enter' && handleAddPreferredSkill()}
                  placeholder="Enter preferred skill (e.g., Docker, AWS)"
                  className="skill-input"
                />
                <button onClick={handleAddPreferredSkill} className="add-button">Add</button>
              </div>
            </label>
            <div className="skills-list">
              {requirements.preferred_skills.map((skill, idx) => (
                <span key={idx} className="skill-tag preferred">
                  {skill}
                  <button onClick={() => handleRemoveSkill('preferred_skills', idx)} className="remove-skill">×</button>
                </span>
              ))}
              {requirements.preferred_skills.length === 0 && (
                <span className="empty-hint">No preferred skills added</span>
              )}
            </div>
          </div>

          <div className="form-section">
            <label>
              <strong>Domain Requirements</strong>
              <div className="skill-input-group">
                <input
                  type="text"
                  value={newDomainReq}
                  onChange={(e) => setNewDomainReq(e.target.value)}
                  onKeyPress={(e) => e.key === 'Enter' && handleAddDomainReq()}
                  placeholder="Enter domain requirement (e.g., Guidewire PolicyCenter)"
                  className="skill-input"
                />
                <button onClick={handleAddDomainReq} className="add-button">Add</button>
              </div>
            </label>
            <div className="skills-list">
              {requirements.domain_requirements.map((req, idx) => (
                <span key={idx} className="skill-tag domain">
                  {req}
                  <button onClick={() => handleRemoveSkill('domain_requirements', idx)} className="remove-skill">×</button>
                </span>
              ))}
              {requirements.domain_requirements.length === 0 && (
                <span className="empty-hint">No domain requirements added</span>
              )}
            </div>
          </div>

          <div className="form-section">
            <label>
              <strong>Minimum Years of Experience</strong>
              <input
                type="number"
                min="0"
                step="0.5"
                value={requirements.min_experience}
                onChange={(e) => setRequirements({ ...requirements, min_experience: parseFloat(e.target.value) || 0 })}
                className="experience-input"
              />
            </label>
          </div>

          <div className="form-section">
            <h3>Hard Filters (ATS-Style)</h3>
            <p className="section-note">Candidates must pass these filters before ranking. FAIL candidates go to "Filtered Out" tab.</p>
            
            <div className="form-group">
              <label>
                <input
                  type="checkbox"
                  checked={requirements.hard_filters?.guidewire_required || false}
                  onChange={(e) => setRequirements({
                    ...requirements,
                    hard_filters: {
                      ...requirements.hard_filters,
                      guidewire_required: e.target.checked
                    }
                  })}
                />
                <strong>Guidewire Experience Required</strong>
              </label>
            </div>

            <div className="form-row">
              <div className="form-group">
                <label>
                  <strong>Min Experience (years)</strong>
                  <input
                    type="number"
                    min="0"
                    step="0.5"
                    value={requirements.hard_filters?.min_experience || ''}
                    onChange={(e) => setRequirements({
                      ...requirements,
                      hard_filters: {
                        ...requirements.hard_filters,
                        min_experience: e.target.value ? parseFloat(e.target.value) : null
                      }
                    })}
                    className="experience-input"
                    placeholder="e.g., 3"
                  />
                </label>
              </div>

              <div className="form-group">
                <label>
                  <strong>Max Experience (years)</strong>
                  <input
                    type="number"
                    min="0"
                    step="0.5"
                    value={requirements.hard_filters?.max_experience || ''}
                    onChange={(e) => setRequirements({
                      ...requirements,
                      hard_filters: {
                        ...requirements.hard_filters,
                        max_experience: e.target.value ? parseFloat(e.target.value) : null
                      }
                    })}
                    className="experience-input"
                    placeholder="e.g., 10"
                  />
                </label>
              </div>
            </div>

            <div className="form-group">
              <label>
                <strong>Location Required (optional)</strong>
                <input
                  type="text"
                  value={requirements.hard_filters?.location_required || ''}
                  onChange={(e) => setRequirements({
                    ...requirements,
                    hard_filters: {
                      ...requirements.hard_filters,
                      location_required: e.target.value || null
                    }
                  })}
                  className="skill-input"
                  placeholder="e.g., Remote, Bangalore"
                />
              </label>
            </div>

            <div className="form-group">
              <label>
                <strong>Max Notice Period (days)</strong>
                <input
                  type="number"
                  min="0"
                  value={requirements.hard_filters?.max_notice_period_days || ''}
                  onChange={(e) => setRequirements({
                    ...requirements,
                    hard_filters: {
                      ...requirements.hard_filters,
                      max_notice_period_days: e.target.value ? parseInt(e.target.value) : null
                    }
                  })}
                  className="experience-input"
                  placeholder="e.g., 30"
                />
              </label>
            </div>
          </div>

          <div className="form-actions">
            <button onClick={handleSave} disabled={loading} className="save-button">
              {loading ? 'Saving...' : 'Save Requirements & Re-rank'}
            </button>
            <button onClick={onClose} className="cancel-button">Cancel</button>
          </div>
        </div>
      </div>
    </div>
  );
}

export default JobRequirementsForm;

