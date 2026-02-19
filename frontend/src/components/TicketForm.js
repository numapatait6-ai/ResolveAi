import React, { useState } from 'react';
import axios from 'axios';
import './TicketForm.css';

/**
 * TicketForm component
 * Allows users to create new tickets with AI-powered suggestions
 */
function TicketForm({ onTicketCreated }) {
  // Form state
  const [formData, setFormData] = useState({
    title: '',
    description: '',
    category: 'general',  
    priority: 'medium',    
  });
  
  // UI state
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [isClassifying, setIsClassifying] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  
  // API base URL 
  const API_BASE_URL = 'http://localhost:8000/api';
  
  /**
   * Handle input changes for form fields
   */
  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
  };
  
   
  const handleDescriptionChange = async (e) => {
    const description = e.target.value;
    
    // Update form data with new description
    setFormData(prev => ({
      ...prev,
      description: description
    }));
    
    // Only call API if description is long enough (at least 10 chars)
    if (description.length >= 10) {
      // Show loading state
      setIsClassifying(true);
      
      try {
        // Call our backend classify endpoint
        const response = await axios.post(`${API_BASE_URL}/tickets/classify/`, {
          description: description
        });
        
        // Update form with AI suggestions
        setFormData(prev => ({
          ...prev,
          category: response.data.suggested_category,
          priority: response.data.suggested_priority
        }));
        
        console.log('AI suggested:', response.data); // For debugging
      } catch (err) {
        // If AI fails, just keep current values
        console.log('AI classification failed, using defaults', err);
      } finally {
        setIsClassifying(false);
      }
    }
  };
  
  /**
   * Handle form submission
   */
  const handleSubmit = async (e) => {
    e.preventDefault();
    
    // Basic validation
    if (!formData.title.trim()) {
      setError('Title is required');
      return;
    }
    
    if (!formData.description.trim()) {
      setError('Description is required');
      return;
    }
    
    // Show submitting state
    setIsSubmitting(true);
    setError('');
    
    try {
      // Send POST request to create ticket
      const response = await axios.post(`${API_BASE_URL}/tickets/`, formData);
      
      // Show success message
      setSuccess('Ticket created successfully!');
      
      // Reset form
      setFormData({
        title: '',
        description: '',
        category: 'general',
        priority: 'medium',
      });
      
      // Notify parent component
      if (onTicketCreated) {
        onTicketCreated();
      }
      
      // Clear success message after 3 seconds
      setTimeout(() => setSuccess(''), 3000);
      
    } catch (err) {
      // Handle error
      if (err.response && err.response.data) {
        // Show validation errors from backend
        const errors = err.response.data;
        const errorMessages = Object.values(errors).flat().join(', ');
        setError(errorMessages || 'Failed to create ticket');
      } else {
        setError('Network error - is the backend running?');
      }
    } finally {
      setIsSubmitting(false);
    }
  };
  
  return (
    <form className="ticket-form" onSubmit={handleSubmit}>
      {/* Title field */}
      <div className="form-group">
        <label htmlFor="title">
          Title <span className="required">*</span>
        </label>
        <input
          type="text"
          id="title"
          name="title"
          value={formData.title}
          onChange={handleInputChange}
          placeholder="Enter ticket title"
          maxLength="200"
          required
        />
        <small>{formData.title.length}/200 characters</small>
      </div>
      
      {/* Description field with AI classification indicator */}
      <div className="form-group">
        <label htmlFor="description">
          Description <span className="required">*</span>
        </label>
        <textarea
          id="description"
          name="description"
          value={formData.description}
          onChange={handleDescriptionChange}
          placeholder="Describe your issue in detail... (AI will suggest category & priority)"
          rows="5"
          required
        />
        {isClassifying && (
          <div className="classifying-indicator">
            🤖 AI is analyzing your description...
          </div>
        )}
      </div>
      
      {/* Category field - can be overridden by user */}
      <div className="form-group">
        <label htmlFor="category">Category</label>
        <select
          id="category"
          name="category"
          value={formData.category}
          onChange={handleInputChange}
        >
          <option value="billing">Billing</option>
          <option value="technical">Technical</option>
          <option value="account">Account</option>
          <option value="general">General</option>
        </select>
        {isClassifying && <small>✨ AI suggested this category</small>}
      </div>
      
      {/* Priority field - can be overridden by user */}
      <div className="form-group">
        <label htmlFor="priority">Priority</label>
        <select
          id="priority"
          name="priority"
          value={formData.priority}
          onChange={handleInputChange}
        >
          <option value="low">Low</option>
          <option value="medium">Medium</option>
          <option value="high">High</option>
          <option value="critical">Critical</option>
        </select>
        {isClassifying && <small>✨ AI suggested this priority</small>}
      </div>
      
      {/* Error and success messages */}
      {error && <div className="error-message">❌ {error}</div>}
      {success && <div className="success-message">✅ {success}</div>}
      
      {/* Submit button with loading state */}
      <button 
        type="submit" 
        disabled={isSubmitting}
        className="submit-button"
      >
        {isSubmitting ? 'Creating...' : 'Create Ticket'}
      </button>
    </form>
  );
}

export default TicketForm;