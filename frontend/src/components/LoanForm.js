import React, { useState } from 'react';

const LoanForm = ({ onSubmit, loading }) => {
  const [formData, setFormData] = useState({
    application_id: `APP_${Date.now()}`,
    credit_score: 700,
    annual_income: 75000,
    loan_amount: 25000,
    debt_to_income_ratio: 0.25,
    delinquencies_2y: 0,
    delinquencies_5y: 0,
    public_records: 0,
    credit_history_length: 10,
    employment_years: 5,
  });

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: name.includes('income') || name.includes('amount') || name.includes('ratio') || name.includes('length') || name.includes('years') || name.includes('score')
        ? parseFloat(value) || 0
        : parseInt(value) || 0,
    }));
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    onSubmit(formData);
  };

  return (
    <form onSubmit={handleSubmit} className="glass-card form-container">
      {/* Credit Information Section */}
      <div className="form-section">
        <h3 className="section-title">Credit Information</h3>
        <div className="form-grid">
          <div className="input-group">
            <label htmlFor="credit_score">Credit Score</label>
            <input
              type="number"
              id="credit_score"
              name="credit_score"
              value={formData.credit_score}
              onChange={handleChange}
              min="300"
              max="850"
              required
            />
          </div>

          <div className="input-group">
            <label htmlFor="credit_history_length">Credit History Length (years)</label>
            <input
              type="number"
              id="credit_history_length"
              name="credit_history_length"
              value={formData.credit_history_length}
              onChange={handleChange}
              min="0"
              step="0.1"
              required
            />
          </div>

          <div className="input-group">
            <label htmlFor="delinquencies_2y">Delinquencies (Last 2 Years)</label>
            <input
              type="number"
              id="delinquencies_2y"
              name="delinquencies_2y"
              value={formData.delinquencies_2y}
              onChange={handleChange}
              min="0"
              required
            />
          </div>

          <div className="input-group">
            <label htmlFor="delinquencies_5y">Delinquencies (Last 5 Years)</label>
            <input
              type="number"
              id="delinquencies_5y"
              name="delinquencies_5y"
              value={formData.delinquencies_5y}
              onChange={handleChange}
              min="0"
              required
            />
          </div>

          <div className="input-group">
            <label htmlFor="public_records">Public Records</label>
            <input
              type="number"
              id="public_records"
              name="public_records"
              value={formData.public_records}
              onChange={handleChange}
              min="0"
              required
            />
          </div>
        </div>
      </div>

      {/* Financial Information Section */}
      <div className="form-section">
        <h3 className="section-title">Financial Information</h3>
        <div className="form-grid">
          <div className="input-group">
            <label htmlFor="annual_income">Annual Income ($)</label>
            <input
              type="number"
              id="annual_income"
              name="annual_income"
              value={formData.annual_income}
              onChange={handleChange}
              min="15000"
              step="1000"
              required
            />
          </div>

          <div className="input-group">
            <label htmlFor="debt_to_income_ratio">Debt-to-Income Ratio</label>
            <input
              type="number"
              id="debt_to_income_ratio"
              name="debt_to_income_ratio"
              value={formData.debt_to_income_ratio}
              onChange={handleChange}
              min="0"
              max="1"
              step="0.01"
              required
            />
            <span className="input-hint">Example: 0.30 for 30%</span>
          </div>

          <div className="input-group">
            <label htmlFor="employment_years">Years at Current Employment</label>
            <input
              type="number"
              id="employment_years"
              name="employment_years"
              value={formData.employment_years}
              onChange={handleChange}
              min="0"
              step="0.1"
              required
            />
          </div>
        </div>
      </div>

      {/* Loan Request Section */}
      <div className="form-section">
        <h3 className="section-title">Loan Details</h3>
        <div className="form-grid">
          <div className="input-group">
            <label htmlFor="loan_amount">Requested Loan Amount ($)</label>
            <input
              type="number"
              id="loan_amount"
              name="loan_amount"
              value={formData.loan_amount}
              onChange={handleChange}
              min="1000"
              max="100000"
              step="1000"
              required
            />
          </div>
        </div>
      </div>

      {/* Submit Button */}
      <div className="submit-container">
        <button
          type="submit"
          className="submit-btn"
          disabled={loading}
        >
          {loading ? 'Processing...' : 'Get Your Free Assessment'}
        </button>
      </div>
    </form>
  );
};

export default LoanForm;
