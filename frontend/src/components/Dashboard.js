import React, { useState, useEffect, useCallback } from 'react';
import {
  PieChart, Pie, Cell, Tooltip, Legend, ResponsiveContainer,
  BarChart, Bar, XAxis, YAxis, CartesianGrid,
} from 'recharts';
import { getStatistics } from '../api';
import './Dashboard.css';

const FIT_COLORS   = ['#4caf50', '#ff9800', '#f44336'];
const TRACK_COLORS = ['#667eea', '#f093fb'];
const SCORE_COLORS = ['#4caf50', '#ff9800', '#f44336'];
const EXP_COLORS   = ['#2196f3', '#00bcd4', '#ffc107', '#ff5722'];

const toChartData = (obj) =>
  Object.entries(obj).map(([name, value]) => ({ name, value }));

function StatCard({ icon, label, value, variant }) {
  return (
    <div className={`stat-card ${variant}`}>
      <div className="stat-icon">{icon}</div>
      <div className="stat-content">
        <div className="stat-label">{label}</div>
        <div className="stat-value">{value}</div>
      </div>
    </div>
  );
}

function Dashboard({ onRefresh }) {
  const [statistics, setStatistics] = useState(null);
  const [loading, setLoading] = useState(true);

  const fetchStatistics = useCallback(async () => {
    try {
      setLoading(true);
      const data = await getStatistics();
      setStatistics(data);
    } catch (err) {
      console.error('Failed to fetch statistics:', err.message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchStatistics();
  }, [fetchStatistics, onRefresh]);

  if (loading) return <div className="dashboard-loading">Loading statistics...</div>;
  if (!statistics) return <div className="dashboard-error">No statistics available</div>;

  const {
    total_applied, total_ranked, total_filtered,
    fit_categories, track_distribution, score_ranges,
    experience_ranges, top_skills,
  } = statistics;

  const passRate = total_applied > 0
    ? ((total_ranked / total_applied) * 100).toFixed(1)
    : 0;

  return (
    <div className="dashboard">
      <div className="dashboard-header">
        <h2>📊 Recruitment Statistics</h2>
        <button onClick={fetchStatistics} className="refresh-btn" title="Refresh">🔄</button>
      </div>

      <div className="stats-cards">
        <StatCard icon="👥" label="Total Applied"      value={total_applied}  variant="primary" />
        <StatCard icon="✅" label="Ranked (PASS)"      value={total_ranked}   variant="success" />
        <StatCard icon="⚠️" label="Filtered Out (FAIL)" value={total_filtered} variant="warning" />
        <StatCard icon="📈" label="Pass Rate"          value={`${passRate}%`} variant="info"    />
      </div>

      <div className="charts-grid">
        {/* Fit Category */}
        <div className="chart-card">
          <h4>Fit Category Distribution</h4>
          <ResponsiveContainer width="100%" height={220}>
            <PieChart>
              <Pie data={toChartData(fit_categories)} dataKey="value" nameKey="name"
                cx="50%" cy="50%" outerRadius={75} label={({ name, percent }) =>
                  percent > 0 ? `${name} ${(percent * 100).toFixed(0)}%` : ''}>
                {toChartData(fit_categories).map((_, i) => (
                  <Cell key={i} fill={FIT_COLORS[i % FIT_COLORS.length]} />
                ))}
              </Pie>
              <Tooltip />
              <Legend />
            </PieChart>
          </ResponsiveContainer>
        </div>

        {/* Track Distribution */}
        <div className="chart-card">
          <h4>Track Distribution</h4>
          <ResponsiveContainer width="100%" height={220}>
            <PieChart>
              <Pie data={toChartData(track_distribution)} dataKey="value" nameKey="name"
                cx="50%" cy="50%" outerRadius={75} label={({ name, percent }) =>
                  percent > 0 ? `${(percent * 100).toFixed(0)}%` : ''}>
                {toChartData(track_distribution).map((_, i) => (
                  <Cell key={i} fill={TRACK_COLORS[i % TRACK_COLORS.length]} />
                ))}
              </Pie>
              <Tooltip />
              <Legend />
            </PieChart>
          </ResponsiveContainer>
        </div>

        {/* Score Ranges */}
        <div className="chart-card">
          <h4>Score Range Distribution</h4>
          <ResponsiveContainer width="100%" height={220}>
            <BarChart data={toChartData(score_ranges)} margin={{ top: 5, right: 10, left: -10, bottom: 5 }}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="name" tick={{ fontSize: 12 }} />
              <YAxis allowDecimals={false} tick={{ fontSize: 12 }} />
              <Tooltip />
              <Bar dataKey="value" name="Candidates" radius={[4, 4, 0, 0]}>
                {toChartData(score_ranges).map((_, i) => (
                  <Cell key={i} fill={SCORE_COLORS[i % SCORE_COLORS.length]} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* Experience Distribution */}
        <div className="chart-card">
          <h4>Experience Distribution (Years)</h4>
          <ResponsiveContainer width="100%" height={220}>
            <BarChart data={toChartData(experience_ranges)} margin={{ top: 5, right: 10, left: -10, bottom: 5 }}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="name" tick={{ fontSize: 12 }} />
              <YAxis allowDecimals={false} tick={{ fontSize: 12 }} />
              <Tooltip />
              <Bar dataKey="value" name="Candidates" radius={[4, 4, 0, 0]}>
                {toChartData(experience_ranges).map((_, i) => (
                  <Cell key={i} fill={EXP_COLORS[i % EXP_COLORS.length]} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {top_skills.length > 0 && (
        <div className="top-skills-section">
          <h3>🔥 Top Skills</h3>
          <div className="skills-chart">
            {top_skills.map((item, index) => {
              const maxCount = top_skills[0].count;
              return (
                <div key={item.skill} className="skill-bar-item">
                  <div className="skill-name">{item.skill}</div>
                  <div className="skill-bar-wrapper">
                    <div
                      className="skill-bar"
                      style={{
                        width: `${(item.count / maxCount) * 100}%`,
                        backgroundColor: `hsl(${220 + index * 30}, 70%, 50%)`,
                      }}
                    >
                      <span className="skill-count">{item.count}</span>
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
}

export default Dashboard;
