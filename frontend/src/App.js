import React, { useState, useEffect, useCallback } from 'react';
import { Toaster, toast } from 'react-hot-toast';
import './App.css';
import CandidateTable from './components/CandidateTable';
import CandidateDetail from './components/CandidateDetail';
import JobRequirementsForm from './components/JobRequirementsForm';
import InterviewSession from './components/InterviewSession';
import ScheduleInterviewModal from './components/ScheduleInterviewModal';
import Dashboard from './components/Dashboard';
import ErrorBoundary from './components/ErrorBoundary';
import {
  getCandidates,
  getFilteredCandidates,
  getCandidate,
  processResumes,
} from './api';

function App() {
  const [candidates, setCandidates] = useState([]);
  const [filteredCandidates, setFilteredCandidates] = useState([]);
  const [selectedCandidate, setSelectedCandidate] = useState(null);
  const [loading, setLoading] = useState(false);
  const [processing, setProcessing] = useState(false);
  const [showRequirementsForm, setShowRequirementsForm] = useState(false);
  const [interviewCandidate, setInterviewCandidate] = useState(null);
  const [scheduleCandidate, setScheduleCandidate] = useState(null);
  const [activeTab, setActiveTab] = useState('ranked');
  const [disclaimer, setDisclaimer] = useState('');

  const fetchCandidates = useCallback(async () => {
    try {
      setLoading(true);
      const [ranked, filtered] = await Promise.all([
        getCandidates(),
        getFilteredCandidates(),
      ]);
      setCandidates(ranked.candidates || []);
      setDisclaimer(ranked.disclaimer || '');
      setFilteredCandidates(filtered.candidates || []);
    } catch (err) {
      toast.error(err.message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchCandidates();
  }, [fetchCandidates]);

  const handleProcessResumes = async () => {
    const toastId = toast.loading('Processing resumes...');
    try {
      setProcessing(true);
      const result = await processResumes();
      toast.success(`Processed ${result.candidates_processed} resumes — ${result.total_candidates} ranked`, { id: toastId });
      await fetchCandidates();
    } catch (err) {
      toast.error(err.message, { id: toastId });
    } finally {
      setProcessing(false);
    }
  };

  const handleCandidateClick = async (candidateId) => {
    try {
      const data = await getCandidate(candidateId);
      setSelectedCandidate(data);
    } catch (err) {
      toast.error(err.message);
    }
  };

  return (
    <div className="App">
      <Toaster position="top-right" toastOptions={{ duration: 4000 }} />

      <header className="App-header">
        <h1>Hire &amp; Seek</h1>
        <p className="subtitle">Seek the "Best", Hire with "Confidence"</p>
      </header>

      <main className="App-main">
        <div className="controls">
          <button onClick={() => setShowRequirementsForm(true)} className="requirements-button">
            ⚙️ Job Requirements
          </button>
          <button onClick={handleProcessResumes} disabled={processing} className="process-button">
            {processing ? 'Processing...' : '📄 Process Resumes'}
          </button>
          <button onClick={fetchCandidates} disabled={loading} className="refresh-button">
            {loading ? 'Loading...' : '🔄 Refresh'}
          </button>
        </div>

        <ErrorBoundary>
          <Dashboard onRefresh={fetchCandidates} />
        </ErrorBoundary>

        {disclaimer && <div className="disclaimer-banner">{disclaimer}</div>}

        {loading && candidates.length === 0 && filteredCandidates.length === 0 ? (
          <div className="loading">Loading candidates...</div>
        ) : candidates.length === 0 && filteredCandidates.length === 0 ? (
          <div className="empty-state">
            <p>No candidates found. Click "Process Resumes" to analyse resumes from the /resumes folder.</p>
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
                onScheduleInterview={(id, name) => setScheduleCandidate({ id, name })}
              />
            ) : (
              <CandidateTable
                candidates={filteredCandidates}
                onCandidateClick={handleCandidateClick}
                isFilteredOut
              />
            )}
          </div>
        )}

        {selectedCandidate && (
          <ErrorBoundary>
            <CandidateDetail
              candidate={selectedCandidate}
              onClose={() => setSelectedCandidate(null)}
              onStartInterview={(id, name) => {
                setInterviewCandidate({ id, name });
                setSelectedCandidate(null);
              }}
              onScheduleInterview={(id, name) => {
                setScheduleCandidate({ id, name });
                setSelectedCandidate(null);
              }}
            />
          </ErrorBoundary>
        )}

        {interviewCandidate && (
          <ErrorBoundary>
            <InterviewSession
              candidateId={interviewCandidate.id}
              candidateName={interviewCandidate.name}
              onClose={() => setInterviewCandidate(null)}
            />
          </ErrorBoundary>
        )}

        {showRequirementsForm && (
          <ErrorBoundary>
            <JobRequirementsForm
              onRequirementsUpdate={() => fetchCandidates()}
              onClose={() => setShowRequirementsForm(false)}
            />
          </ErrorBoundary>
        )}

        {scheduleCandidate && (
          <ErrorBoundary>
            <ScheduleInterviewModal
              candidateId={scheduleCandidate.id}
              candidateName={scheduleCandidate.name}
              onClose={() => setScheduleCandidate(null)}
              onSchedule={() => toast.success('Interview scheduled successfully')}
            />
          </ErrorBoundary>
        )}
      </main>
    </div>
  );
}

export default App;
