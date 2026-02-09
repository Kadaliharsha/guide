import React, { useState } from 'react';
import './ScheduleInterviewModal.css';

function ScheduleInterviewModal({ candidateId, candidateName, onClose, onSchedule }) {
  const [formData, setFormData] = useState({
    interviewer_name: '',
    interview_date: '',
    interview_time: '',
    interview_type: 'Technical',
    notes: '',
    candidate_email: '',  // Optional - will try to get from profile if not provided
    cc_emails: ''  // Optional - comma-separated CC emails
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState(false);
  const [emailPreview, setEmailPreview] = useState('');
  const [emailSent, setEmailSent] = useState(false);

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError(null);

    try {
      const response = await fetch('http://localhost:8000/schedule', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          candidate_id: candidateId,
          interviewer_name: formData.interviewer_name,
          interview_date: formData.interview_date,
          interview_time: formData.interview_time,
          interview_type: formData.interview_type,
          notes: formData.notes,
          candidate_email: formData.candidate_email || null,
          cc_emails: formData.cc_emails ? formData.cc_emails.split(',').map(e => e.trim()).filter(e => e) : null
        }),
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Failed to schedule interview');
      }

      const result = await response.json();
      setEmailPreview(result.email_preview);
      setEmailSent(result.email_sent);
      setSuccess(true);

      if (onSchedule) {
        onSchedule(result.scheduled_interview);
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const getMinDate = () => {
    const today = new Date();
    return today.toISOString().split('T')[0];
  };

  if (success) {
    return (
      <div className="schedule-modal-overlay" onClick={onClose}>
        <div className="schedule-modal" onClick={(e) => e.stopPropagation()}>
          <div className="schedule-modal-header">
            <h2>✅ Interview Scheduled!</h2>
            <button className="close-button" onClick={onClose}>×</button>
          </div>
          <div className="schedule-modal-content">
            <div className="success-message">
              <p><strong>Interview successfully scheduled for {candidateName}!</strong></p>
              <p>
                {emailSent 
                  ? "✅ Email invite has been sent successfully!" 
                  : "⚠️ Interview scheduled, but email was not sent. Check email configuration or provide candidate email."}
              </p>
            </div>
            <div className="email-preview">
              <h3>Email Preview:</h3>
              <pre>{emailPreview}</pre>
            </div>
            <button onClick={onClose} className="close-modal-button">Close</button>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="schedule-modal-overlay" onClick={onClose}>
      <div className="schedule-modal" onClick={(e) => e.stopPropagation()}>
        <div className="schedule-modal-header">
          <h2>Schedule Interview</h2>
          <button className="close-button" onClick={onClose}>×</button>
        </div>
        <div className="schedule-modal-content">
          <div className="candidate-info">
            <strong>Candidate:</strong> {candidateName}
          </div>

          {error && (
            <div className="error-message">
              <strong>Error:</strong> {error}
            </div>
          )}

          <form onSubmit={handleSubmit} className="schedule-form">
            <div className="form-group">
              <label>
                Interviewer Name <span className="required">*</span>
              </label>
              <input
                type="text"
                name="interviewer_name"
                value={formData.interviewer_name}
                onChange={handleChange}
                required
                placeholder="Enter interviewer name"
              />
            </div>

            <div className="form-row">
              <div className="form-group">
                <label>
                  Interview Date <span className="required">*</span>
                </label>
                <input
                  type="date"
                  name="interview_date"
                  value={formData.interview_date}
                  onChange={handleChange}
                  required
                  min={getMinDate()}
                />
              </div>

              <div className="form-group">
                <label>
                  Interview Time <span className="required">*</span>
                </label>
                <input
                  type="time"
                  name="interview_time"
                  value={formData.interview_time}
                  onChange={handleChange}
                  required
                />
              </div>
            </div>

            <div className="form-group">
              <label>
                Interview Type <span className="required">*</span>
              </label>
              <select
                name="interview_type"
                value={formData.interview_type}
                onChange={handleChange}
                required
              >
                <option value="Technical">Technical Interview</option>
                <option value="HR">HR Interview</option>
                <option value="Managerial">Managerial Interview</option>
                <option value="Final">Final Round</option>
              </select>
            </div>

            <div className="form-group">
              <label>Candidate Email (Optional)</label>
              <input
                type="email"
                name="candidate_email"
                value={formData.candidate_email}
                onChange={handleChange}
                placeholder="candidate@example.com (auto-filled if in resume)"
              />
              <small className="form-hint">Email will be extracted from resume if available. You can override it here.</small>
            </div>

            <div className="form-group">
              <label>CC Emails (Optional)</label>
              <input
                type="text"
                name="cc_emails"
                value={formData.cc_emails}
                onChange={handleChange}
                placeholder="recruiter@company.com, manager@company.com"
              />
              <small className="form-hint">Comma-separated list of email addresses to CC</small>
            </div>

            <div className="form-group">
              <label>Notes (Optional)</label>
              <textarea
                name="notes"
                value={formData.notes}
                onChange={handleChange}
                rows="3"
                placeholder="Additional notes about the interview..."
              />
            </div>

            <div className="form-actions">
              <button type="submit" disabled={loading} className="submit-button">
                {loading ? 'Scheduling...' : '📅 Schedule & Send Invite'}
              </button>
              <button type="button" onClick={onClose} className="cancel-button">
                Cancel
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  );
}

export default ScheduleInterviewModal;

