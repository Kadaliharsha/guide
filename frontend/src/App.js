import React, { useState, useEffect } from 'react';
import './App.css';
import CandidateTable from './components/CandidateTable';
import CandidateDetail from './components/CandidateDetail';
import JobRequirementsForm from './components/JobRequirementsForm';
import InterviewSession from './components/InterviewSession';
import ScheduleInterviewModal from './components/ScheduleInterviewModal';
import Dashboard from './components/Dashboard';

function App() {
  const [candidates, setCandidates] = useState([]);
  const [selectedCandidate, setSelectedCandidate] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [processing, setProcessing] = useState(false);
  const [showRequirementsForm, setShowRequirementsForm] = useState(false);
  const [interviewCandidate, setInterviewCandidate] = useState(null);
  const [scheduleCandidate, setScheduleCandidate] = useState(null);

  // Fetch candidates on component mount
  useEffect(() => {
    fetchCandidates();
  }, []);

  const [filteredCandidates, setFilteredCandidates] = useState([]);
  const [activeTab, setActiveTab] = useState('ranked'); // 'ranked' or 'filtered'
  const [disclaimer, setDisclaimer] = useState('');

  const fetchCandidates = async () => {
    try {
      setLoading(true);
      setError(null);
      const response = await fetch('http://localhost:8000/candidates');
      if (!response.ok) {
        throw new Error('Failed to fetch candidates');
      }
      const data = await response.json();
      setCandidates(data.candidates || data); // Handle both old and new format
      setDisclaimer(data.disclaimer || '');
      
      // Also fetch filtered out candidates
      const filteredResponse = await fetch('http://localhost:8000/candidates/filtered-out');
      if (filteredResponse.ok) {
        const filteredData = await filteredResponse.json();
        setFilteredCandidates(filteredData.candidates || []);
      }
    } catch (err) {
      setError(err.message);
      console.error('Error fetching candidates:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleProcessResumes = async () => {
    try {
      setProcessing(true);
      setError(null);
      const response = await fetch('http://localhost:8000/process-resumes', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          folder_path: 'resumes',
        }),
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Failed to process resumes');
      }

      const result = await response.json();
      alert(`Successfully processed ${result.candidates_processed} resumes!`);
      
      // Refresh candidates list
      await fetchCandidates();
    } catch (err) {
      setError(err.message);
      console.error('Error processing resumes:', err);
    } finally {
      setProcessing(false);
    }
  };

  const handleCandidateClick = async (candidateId) => {
    try {
      const response = await fetch(`http://localhost:8000/candidates/${candidateId}`);
      if (!response.ok) {
        throw new Error('Failed to fetch candidate details');
      }
      const data = await response.json();
      setSelectedCandidate(data);
    } catch (err) {
      setError(err.message);
      console.error('Error fetching candidate details:', err);
    }
  };

  const handleCloseDetail = () => {
    setSelectedCandidate(null);
  };

  return (
    <div className="App">
      <header className="App-header">
        <h1>Hire & Seek</h1>
        <p className="subtitle" style={{fontSize: '1.5rem'}}>Seek the "Best", Hire with "Confidence"</p>
      </header>

      <main className="App-main">
        <div className="controls">
          <button
            onClick={() => setShowRequirementsForm(true)}
            className="requirements-button"
          >
            ⚙️ Job Requirements
          </button>
          <button
            onClick={handleProcessResumes}
            disabled={processing}
            className="process-button"
          >
            {processing ? 'Processing...' : '📄 Process Resumes'}
          </button>
          <button
            onClick={fetchCandidates}
            disabled={loading}
            className="refresh-button"
          >
            {loading ? 'Loading...' : '🔄 Refresh'}
          </button>
        </div>

        {error && (
          <div className="error-message">
            <strong>Error:</strong> {error}
          </div>
        )}

        {/* Dashboard always visible on main page */}
        <Dashboard onRefresh={fetchCandidates} />

        {/* Candidate Table Section */}
        {disclaimer && (
          <div className="disclaimer-banner">
            {disclaimer}
          </div>
        )}

        {loading && candidates.length === 0 && filteredCandidates.length === 0 ? (
          <div className="loading">Loading candidates...</div>
        ) : candidates.length === 0 && filteredCandidates.length === 0 ? (
          <div className="empty-state">
            <p>No candidates found. Click "Process Resumes" to analyze resumes from the /resumes folder.</p>
          </div>
        ) : (
          <div className="candidates-container">
            <div className="tabs">
              <button
                className={`tab-button ${activeTab === 'ranked' ? 'active' : ''}`}
                onClick={() => setActiveTab('ranked')}
              >
                Ranked ({candidates.length})
              </button>
              <button
                className={`tab-button ${activeTab === 'filtered' ? 'active' : ''}`}
                onClick={() => setActiveTab('filtered')}
              >
                Filtered Out ({filteredCandidates.length})
              </button>
            </div>

            {activeTab === 'ranked' ? (
              <CandidateTable
                candidates={candidates}
                onCandidateClick={handleCandidateClick}
                onScheduleInterview={(candidateId, candidateName) => {
                  setScheduleCandidate({ id: candidateId, name: candidateName });
                }}
              />
            ) : (
              <CandidateTable
                candidates={filteredCandidates}
                onCandidateClick={handleCandidateClick}
                isFilteredOut={true}
              />
            )}
          </div>
        )}

        {selectedCandidate && (
          <CandidateDetail
            candidate={selectedCandidate}
            onClose={handleCloseDetail}
            onStartInterview={(candidateId, candidateName) => {
              setInterviewCandidate({ id: candidateId, name: candidateName });
              setSelectedCandidate(null); // Close detail view
            }}
            onScheduleInterview={(candidateId, candidateName) => {
              setScheduleCandidate({ id: candidateId, name: candidateName });
              setSelectedCandidate(null); // Close detail view
            }}
          />
        )}

        {interviewCandidate && (
          <InterviewSession
            candidateId={interviewCandidate.id}
            candidateName={interviewCandidate.name}
            onClose={() => setInterviewCandidate(null)}
          />
        )}

        {showRequirementsForm && (
          <JobRequirementsForm
            onRequirementsUpdate={(requirements) => {
              // Refresh candidates after requirements update
              fetchCandidates();
            }}
            onClose={() => setShowRequirementsForm(false)}
          />
        )}

        {scheduleCandidate && (
          <ScheduleInterviewModal
            candidateId={scheduleCandidate.id}
            candidateName={scheduleCandidate.name}
            onClose={() => setScheduleCandidate(null)}
            onSchedule={(scheduledInterview) => {
              console.log('Interview scheduled:', scheduledInterview);
              // Optionally refresh or show notification
            }}
          />
        )}
      </main>
    </div>
  );
}

export default App;

