import React, { useState, useEffect } from 'react';
import './Dashboard.css';

function Dashboard({ onRefresh }) {
  const [statistics, setStatistics] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchStatistics();
  }, [onRefresh]);

  const fetchStatistics = async () => {
    try {
      setLoading(true);
      const response = await fetch('http://localhost:8000/statistics');
      if (response.ok) {
        const data = await response.json();
        console.log('Statistics data:', data);
        setStatistics(data);
      } else {
        console.error('Failed to fetch statistics:', response.status);
      }
    } catch (err) {
      console.error('Error fetching statistics:', err);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return <div className="dashboard-loading">Loading statistics...</div>;
  }

  if (!statistics) {
    return <div className="dashboard-error">No statistics available</div>;
  }

  const { total_applied, total_ranked, total_filtered, fit_categories, track_distribution, score_ranges, experience_ranges, top_skills } = statistics;

  // Calculate percentages for pie charts
  const fitTotal = Object.values(fit_categories).reduce((a, b) => a + b, 0);
  const trackTotal = Object.values(track_distribution).reduce((a, b) => a + b, 0);
  const scoreTotal = Object.values(score_ranges).reduce((a, b) => a + b, 0);
  const expTotal = Object.values(experience_ranges).reduce((a, b) => a + b, 0);

  // Pie chart helper
  const PieChart = ({ data, colors, title }) => {
    if (!data || typeof data !== 'object') {
      return <div className="chart-empty">Invalid data</div>;
    }
    
    const total = Object.values(data).reduce((a, b) => a + b, 0);
    if (total === 0) {
      return (
        <div className="pie-chart-container">
          <h4>{title}</h4>
          <div className="chart-empty">No data available</div>
        </div>
      );
    }

    let currentAngle = -90; // Start from top
    const segments = Object.entries(data)
      .filter(([label, value]) => value > 0) // Only include non-zero values
      .map(([label, value], index) => {
        const percentage = (value / total) * 100;
        const angle = (value / total) * 360;
        const startAngle = currentAngle;
        const endAngle = currentAngle + angle;
        currentAngle = endAngle;

        // Convert angles to radians
        const startRad = (startAngle * Math.PI) / 180;
        const endRad = (endAngle * Math.PI) / 180;

        // Calculate coordinates
        const x1 = 50 + 50 * Math.cos(startRad);
        const y1 = 50 + 50 * Math.sin(startRad);
        const x2 = 50 + 50 * Math.cos(endRad);
        const y2 = 50 + 50 * Math.sin(endRad);

        const largeArc = angle > 180 ? 1 : 0;

        // For full circle (360 degrees), use a special path
        let pathData;
        if (Math.abs(angle - 360) < 0.01) {
          // Full circle
          pathData = `M 50,50 L 50,0 A 50,50 0 1,1 50,100 A 50,50 0 1,1 50,0 Z`;
        } else {
          pathData = `M 50,50 L ${x1.toFixed(2)},${y1.toFixed(2)} A 50,50 0 ${largeArc},1 ${x2.toFixed(2)},${y2.toFixed(2)} Z`;
        }

        return (
          <g key={label}>
            <path
              d={pathData}
              fill={colors[index % colors.length]}
              stroke="#fff"
              strokeWidth="2"
              style={{ cursor: 'pointer' }}
            />
          </g>
        );
      });

    return (
      <div className="pie-chart-container">
        <h4>{title}</h4>
        <div className="pie-chart-wrapper">
          <div className="pie-chart-svg-container">
            <svg 
              viewBox="0 0 100 100" 
              className="pie-chart-svg"
              preserveAspectRatio="xMidYMid meet"
            >
              {/* Background circle for visibility */}
              <circle cx="50" cy="50" r="50" fill="#f5f5f5" />
              {segments}
            </svg>
          </div>
          <div className="pie-legend">
            {Object.entries(data)
              .filter(([label, value]) => value > 0)
              .map(([label, value], index) => (
                <div key={label} className="legend-item">
                  <span 
                    className="legend-color" 
                    style={{ backgroundColor: colors[index % colors.length] }}
                  ></span>
                  <span className="legend-label">{label}</span>
                  <span className="legend-value">{value} ({(value / total * 100).toFixed(1)}%)</span>
                </div>
              ))}
          </div>
        </div>
      </div>
    );
  };

  // Bar chart helper
  const BarChart = ({ data, colors, title, xLabel, yLabel }) => {
    const maxValue = Math.max(...Object.values(data), 1);
    const entries = Object.entries(data);

    return (
      <div className="bar-chart-container">
        <h4>{title}</h4>
        <div className="bar-chart-wrapper">
          <div className="bar-chart">
            {entries.map(([label, value], index) => (
              <div key={label} className="bar-item">
                <div className="bar-label">{label}</div>
                <div className="bar-wrapper">
                  <div
                    className="bar"
                    style={{
                      width: `${(value / maxValue) * 100}%`,
                      backgroundColor: colors[index % colors.length]
                    }}
                  >
                    <span className="bar-value">{value}</span>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    );
  };

  return (
    <div className="dashboard">
      <div className="dashboard-header">
        <h2>📊 Recruitment Statistics</h2>
        <button onClick={fetchStatistics} className="refresh-btn" title="Refresh Statistics">🔄</button>
      </div>

      <div className="stats-cards">
        <div className="stat-card primary">
          <div className="stat-icon">👥</div>
          <div className="stat-content">
            <div className="stat-label">Total Applied</div>
            <div className="stat-value">{total_applied}</div>
          </div>
        </div>

        <div className="stat-card success">
          <div className="stat-icon">✅</div>
          <div className="stat-content">
            <div className="stat-label">Ranked (PASS)</div>
            <div className="stat-value">{total_ranked}</div>
          </div>
        </div>

        <div className="stat-card warning">
          <div className="stat-icon">⚠️</div>
          <div className="stat-content">
            <div className="stat-label">Filtered Out (FAIL)</div>
            <div className="stat-value">{total_filtered}</div>
          </div>
        </div>

        <div className="stat-card info">
          <div className="stat-icon">📈</div>
          <div className="stat-content">
            <div className="stat-label">Pass Rate</div>
            <div className="stat-value">
              {total_applied > 0 ? ((total_ranked / total_applied) * 100).toFixed(1) : 0}%
            </div>
          </div>
        </div>
      </div>

      <div className="charts-grid">
        <PieChart
          data={fit_categories}
          colors={['#4caf50', '#ff9800', '#f44336']}
          title="Fit Category Distribution"
        />

        <PieChart
          data={track_distribution}
          colors={['#667eea', '#f093fb']}
          title="Track Distribution"
        />

        <BarChart
          data={score_ranges}
          colors={['#4caf50', '#ff9800', '#f44336']}
          title="Score Range Distribution"
          xLabel="Score Range"
          yLabel="Count"
        />

        <BarChart
          data={experience_ranges}
          colors={['#2196f3', '#00bcd4', '#ffc107', '#ff5722']}
          title="Experience Distribution (Years)"
          xLabel="Experience Range"
          yLabel="Count"
        />
      </div>

      <div className="top-skills-section">
        <h3>🔥 Top Skills</h3>
        <div className="skills-chart">
          {top_skills.length > 0 ? (
            top_skills.map((item, index) => {
              const maxCount = top_skills[0].count;
              return (
                <div key={item.skill} className="skill-bar-item">
                  <div className="skill-name">{item.skill}</div>
                  <div className="skill-bar-wrapper">
                    <div
                      className="skill-bar"
                      style={{
                        width: `${(item.count / maxCount) * 100}%`,
                        backgroundColor: `hsl(${220 + index * 30}, 70%, 50%)`
                      }}
                    >
                      <span className="skill-count">{item.count}</span>
                    </div>
                  </div>
                </div>
              );
            })
          ) : (
            <div className="no-skills">No skills data available</div>
          )}
        </div>
      </div>
    </div>
  );
}

export default Dashboard;

