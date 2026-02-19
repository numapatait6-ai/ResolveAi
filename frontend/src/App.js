import React, { useState, useEffect } from 'react';
import TicketForm from './components/TicketForm';
import TicketList from './components/TicketList';
import StatsDashboard from './components/StatsDashboard';
import './App.css';

/**
 * Main App component
 * This is the parent component that holds all the other components
 */
function App() {
  // State to track when tickets are updated
 
  const [refreshTrigger, setRefreshTrigger] = useState(0);
  
 
  const handleTicketCreated = () => {
    // Increment refreshTrigger to cause child components to reload data
    setRefreshTrigger(prev => prev + 1);
  };

  return (
    <div className="App">
      <header className="app-header">
        <h1>🎫 Support Ticket System</h1>
        <p>Create tickets and let AI help categorize them!</p>
      </header>
      
      <main className="app-main">
        {/* Stats Dashboard - will refresh when new ticket is created */}
        <StatsDashboard refreshTrigger={refreshTrigger} />
        
        {/* Ticket Creation Form */}
        <section className="form-section">
          <h2>Create New Ticket</h2>
          <TicketForm onTicketCreated={handleTicketCreated} />
        </section>
        
        {/* Ticket List with filters */}
        <section className="list-section">
          <h2>All Tickets</h2>
          <TicketList refreshTrigger={refreshTrigger} />
        </section>
      </main>
      
      <footer className="app-footer">
        <p>Built for Tech Intern Assessment - LLM-powered Support Ticket System</p>
      </footer>
    </div>
  );
}

export default App;