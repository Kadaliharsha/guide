/**
 * All API calls in one place.
 * Components import from here, never from client.js directly.
 */
import api from './client';

// ── Candidates ──────────────────────────────────────────────
export const getCandidates = () => api.get('/candidates');
export const getFilteredCandidates = () => api.get('/candidates/filtered-out');
export const getCandidate = (id) => api.get(`/candidates/${id}`);

// ── Resumes ──────────────────────────────────────────────────
export const processResumes = (folderPath = 'resumes', requirements = null) =>
  api.post('/process-resumes', { folder_path: folderPath, requirements });

// ── Statistics ───────────────────────────────────────────────
export const getStatistics = () => api.get('/statistics');

// ── Requirements ─────────────────────────────────────────────
export const getRequirements = () => api.get('/requirements');
export const updateRequirements = (requirements) => api.post('/requirements', requirements);

// ── Interviews ───────────────────────────────────────────────
export const createInterview = (candidateId, interviewerName = 'Interviewer') =>
  api.post('/interviews', { candidate_id: candidateId, interviewer_name: interviewerName });

export const getInterview = (sessionId) => api.get(`/interviews/${sessionId}`);

export const startInterview = (sessionId) =>
  api.post(`/interviews/${sessionId}/start`);

export const askQuestion = (sessionId, question) =>
  api.post(`/interviews/${sessionId}/ask`, null, { params: { question } });

export const submitAnswer = (sessionId, answerText, question) =>
  api.post(`/interviews/${sessionId}/answer`, { answer_text: answerText, question });

export const endInterview = (sessionId) =>
  api.post(`/interviews/${sessionId}/end`);

// ── Scheduling ───────────────────────────────────────────────
export const scheduleInterview = (payload) => api.post('/schedule', payload);
export const getScheduledInterviews = (candidateId = null) =>
  api.get('/schedule', candidateId ? { params: { candidate_id: candidateId } } : {});
export const cancelScheduledInterview = (scheduleId) =>
  api.post(`/schedule/${scheduleId}/cancel`);
