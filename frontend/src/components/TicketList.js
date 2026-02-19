import React, { useState, useEffect } from 'react';
import axios from 'axios';
import './TicketList.css';

/**
 * TicketList component
 * Displays all tickets with filtering and search capabilities
 */
function TicketList({ refreshTrigger }) {
  // State for tickets data
  const [tickets, setTickets] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  
  // State for filters
  const [filters, setFilters] = useState({
    category: '',
    priority: '',
    status: '',
    search: ''
  });
  
  // State for expanded ticket details
  const [expandedTicket, setExpandedTicket] = useState(null);
  const [updatingTicket, setUpdatingTicket] = useState(null);
  
  const API_BASE_URL = 'http://localhost:8000/api';
  
  /**
   * Fetch tickets whenever filters or refreshTrigger changes
   */
  useEffect(() => {
    fetchTickets();
  }, [filters, refreshTrigger]);
  
  /**
   * Fetch tickets from API with current filters
   */
  const fetchTickets = async () => {
    setLoading(true);
    setError('');
    
    try {
      // Build query string from filters
      const params = new URLSearchParams();
      if (filters.category) params.append('category', filters.category);
      if (filters.priority) params.append('priority', filters.priority);
      if (filters.status) params.append('status', filters.status);
      if (filters.search) params.append('search', filters.search);
      
      const url = `${API_BASE_URL}/tickets/?${params.toString()}`;
      const response = await axios.get(url);
      
      setTickets(response.data);
    } catch (err) {
      setError('Failed to load tickets. Make sure the backend is running.');
      console.error('Error fetching tickets:', err);
    } finally {
      setLoading(false);
    }
  };
  
  /**
   * Handle filter changes
   */
  const handleFilterChange = (e) => {
    const { name, value } = e.target;
    setFilters(prev => ({
      ...prev,
      [name]: value
    }));
  };
  
  /**
   * Clear all filters
   */
  const clearFilters = () => {
    setFilters({
      category: '',
      priority: '',
      status: '',
      search: ''
    });
  };
  
  /**
   * Update ticket status
   */
  const updateTicketStatus = async (ticketId, newStatus) => {
    setUpdatingTicket(ticketId);
    
    try {
      await axios.patch(`${API_BASE_URL}/tickets/${ticketId}/`, {
        status: newStatus
      });
      
      // Refresh the list to show updated status
      fetchTickets();
    } catch (err) {
      console.error('Error updating ticket:', err);
      alert('Failed to update ticket status');
    } finally {
      setUpdatingTicket(null);
    }
  };
  
  /**
   * Toggle expanded view for a ticket
   */
  const toggleExpand = (ticketId) => {
    if (expandedTicket === ticketId) {
      setExpandedTicket(null);
    } else {
      setExpandedTicket(ticketId);
    }
  };
  
  /**
   * Format date to readable string
   */
  const formatDate = (dateString) => {
    const date = new Date(dateString);
    return date.toLocaleString();
  };
  
  return (
    <div className="ticket-list">
      {/* Filter section */}
      <div className="filters">
        <div className="filter-group">
          <label htmlFor="search">Search:</label>
          <input
            type="text"
            id="search"
            name="search"
            value={filters.search}
            onChange={handleFilterChange}
            placeholder="Search title or description..."
          />
        </div>
        
        <div className="filter-group">
          <label htmlFor="category">Category:</label>
          <select
            id="category"
            name="category"
            value={filters.category}
            onChange={handleFilterChange}
          >
            <option value="">All</option>
            <option value="billing">Billing</option>
            <option value="technical">Technical</option>
            <option value="account">Account</option>
            <option value="general">General</option>
          </select>
        </div>
        
        <div className="filter-group">
          <label htmlFor="priority">Priority:</label>
          <select
            id="priority"
            name="priority"
            value={filters.priority}
            onChange={handleFilterChange}
          >
            <option value="">All</option>
            <option value="low">Low</option>
            <option value="medium">Medium</option>
            <option value="high">High</option>
            <option value="critical">Critical</option>
          </select>
        </div>
        
        <div className="filter-group">
          <label htmlFor="status">Status:</label>
          <select
            id="status"
            name="status"
            value={filters.status}
            onChange={handleFilterChange}
          >
            <option value="">All</option>
            <option value="open">Open</option>
            <option value="in_progress">In Progress</option>
            <option value="resolved">Resolved</option>
            <option value="closed">Closed</option>
          </select>
        </div>
        
        <button onClick={clearFilters} className="clear-filters">
          Clear Filters
        </button>
      </div>
      
      {/* Loading state */}
      {loading && (
        <div className="loading">
          <div className="spinner"></div>
          <p>Loading tickets...</p>
        </div>
      )}
      
      {/* Error state */}
      {error && (
        <div className="error">
          <p>❌ {error}</p>
          <button onClick={fetchTickets}>Try Again</button>
        </div>
      )}
      
      {/* Ticket list */}
      {!loading && !error && (
        <>
          {tickets.length === 0 ? (
            <div className="no-tickets">
              <p>No tickets found matching your criteria.</p>
            </div>
          ) : (
            <div className="tickets">
              {tickets.map(ticket => (
                <div key={ticket.id} className={`ticket-card priority-${ticket.priority}`}>
                  {/* Ticket header - always visible */}
                  <div className="ticket-header" onClick={() => toggleExpand(ticket.id)}>
                    <h3 className="ticket-title">{ticket.title}</h3>
                    <div className="ticket-badges">
                      <span className={`badge category-${ticket.category}`}>
                        {ticket.category}
                      </span>
                      <span className={`badge priority-${ticket.priority}`}>
                        {ticket.priority}
                      </span>
                      <span className={`badge status-${ticket.status}`}>
                        {ticket.status.replace('_', ' ')}
                      </span>
                    </div>
                  </div>
                  
                  {/* Expanded details */}
                  {expandedTicket === ticket.id && (
                    <div className="ticket-details">
                      <p className="description">
                        <strong>Description:</strong><br />
                        {ticket.description}
                      </p>
                      <p className="date">
                        <strong>Created:</strong> {formatDate(ticket.created_at)}
                      </p>
                      
                      {/* Status update section */}
                      <div className="status-update">
                        <label htmlFor={`status-${ticket.id}`}>Update Status:</label>
                        <select
                          id={`status-${ticket.id}`}
                          value={ticket.status}
                          onChange={(e) => updateTicketStatus(ticket.id, e.target.value)}
                          disabled={updatingTicket === ticket.id}
                        >
                          <option value="open">Open</option>
                          <option value="in_progress">In Progress</option>
                          <option value="resolved">Resolved</option>
                          <option value="closed">Closed</option>
                        </select>
                        {updatingTicket === ticket.id && <span> Updating...</span>}
                      </div>
                    </div>
                  )}
                </div>
              ))}
            </div>
          )}
        </>
      )}
    </div>
  );
}

export default TicketList;