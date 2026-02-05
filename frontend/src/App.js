import React, { useState } from 'react';
import LoanForm from './components/LoanForm';
import Results from './components/Results';
import './index.css';

function App() {
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState(null);
  const [error, setError] = useState(null);

  const handleSubmit = async (formData) => {
    setLoading(true);
    setError(null);
    setResults(null);

    try {
      const response = await fetch('/process', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(formData),
      });

      if (!response.ok) {
        throw new Error('Failed to process application. Please try again.');
      }

      const data = await response.json();
      setResults(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleReset = () => {
    setResults(null);
    setError(null);
  };

  return (
    <div className="container">
      <header className="header">
        <h1 className="logo-text">LoanScore</h1>
        <p className="tagline">Get your instant credit assessment with AI-powered risk analysis</p>
      </header>

      {!results && !error && (
        <LoanForm onSubmit={handleSubmit} loading={loading} />
      )}

      {loading && (
        <div className="glass-card loading-container">
          <div className="spinner"></div>
          <p className="loading-text">
            Analyzing your application...
          </p>
        </div>
      )}

      {error && (
        <div className="error-container">
          <p className="error-message">{error}</p>
          <button className="submit-btn" onClick={handleReset}>
            Try Again
          </button>
        </div>
      )}

      {results && !error && (
        <div className="results-wrapper">
          <Results data={results} />
          <div className="submit-container">
            <button className="submit-btn" onClick={handleReset}>
              Start New Application
            </button>
          </div>
        </div>
      )}
    </div>
  );
}

export default App;
