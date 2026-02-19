import React, { useState, useEffect } from 'react';
import axios from 'axios';
import './StatsDashboard.css';

/**
 * StatsDashboard component
 * Displays aggregated ticket statistics
 */
function StatsDashboard({ refreshTrigger }) {
  // State for stats data
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  
  const API_BASE_URL = 'http://localhost:8000/api';
  
  /**
   * Fetch stats whenever refreshTrigger changes
   */
  useEffect(() => {
    fetchStats();
  }, [refreshTrigger]);
  
  /**
   * Fetch statistics from API
   */
  const fetchStats = async () => {
    setLoading(true);
    setError('');
    
    try {
      const response = await axios.get(`${API_BASE_URL}/tickets/stats/`);
      setStats(response.data);
    } catch (err) {
      setError('Failed to load statistics');
      console.error('Error fetching stats:', err);
    } finally {
      setLoading(false);
    }
  };
  
  // Show loading state
  if (loading) {
    return (
      <div className="stats-dashboard loading">
        <div className="spinner"></div>
        <p>Loading statistics...</p>
      </div>
    );
  }
  
  // Show error state
  if (error || !stats) {
    return (
      <div className="stats-dashboard error">
        <p>❌ {error || 'No statistics available'}</p>
        <button onClick={fetchStats}>Retry</button>
      </div>
    );
  }
  
  return (
    <div className="stats-dashboard">
      <h2>📊 Ticket Statistics</h2>
      
      <div className="stats-grid">
        {/* Summary cards */}
        <div className="stat-card">
          <div className="stat-value">{stats.total_tickets}</div>
          <div className="stat-label">Total Tickets</div>
        </div>
        
        <div className="stat-card">
          <div className="stat-value">{stats.open_tickets}</div>
          <div className="stat-label">Open Tickets</div>
        </div>
        
        <div className="stat-card">
          <div className="stat-value">{stats.avg_tickets_per_day}</div>
          <div className="stat-label">Avg Per Day (30 days)</div>
        </div>
      </div>
      
      <div className="breakdowns">
        {/* Priority breakdown */}
        <div className="breakdown">
          <h3>Priority Breakdown</h3>
          <div className="breakdown-bars">
            {Object.entries(stats.priority_breakdown).map(([priority, count]) => (
              <div key={priority} className="breakdown-item">
                <div className="breakdown-label">
                  <span className={`color-dot priority-${priority}`}></span>
                  <span className="capitalize">{priority}</span>
                </div>
                <div className="breakdown-bar-container">
                  <div 
                    className={`breakdown-bar priority-${priority}`}
                    style={{ 
                      width: `${(count / stats.total_tickets * 100) || 0}%` 
                    }}
                  ></div>
                </div>
                <div className="breakdown-count">{count}</div>
              </div>
            ))}
          </div>
        </div>
        
        {/* Category breakdown */}
        <div className="breakdown">
          <h3>Category Breakdown</h3>
          <div className="breakdown-bars">
            {Object.entries(stats.category_breakdown).map(([category, count]) => (
              <div key={category} className="breakdown-item">
                <div className="breakdown-label">
                  <span className={`color-dot category-${category}`}></span>
                  <span className="capitalize">{category}</span>
                </div>
                <div className="breakdown-bar-container">
                  <div 
                    className={`breakdown-bar category-${category}`}
                    style={{ 
                      width: `${(count / stats.total_tickets * 100) || 0}%` 
                    }}
                  ></div>
                </div>
                <div className="breakdown-count">{count}</div>
              </div>
            ))}
          </div>
        </div>
      </div>
      
      {/* Last updated timestamp */}
      <div className="last-updated">
        <small>Last updated: {new Date().toLocaleTimeString()}</small>
      </div>
    </div>
  );
}

export default StatsDashboard;