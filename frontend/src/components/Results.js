import React from 'react';

const Results = ({ data }) => {
  const getDecisionClass = (decision) => {
    switch (decision.toLowerCase()) {
      case 'approve':
        return 'approve';
      case 'refer':
        return 'refer';
      case 'reject':
        return 'reject';
      case 'escalate':
        return 'refer';
      default:
        return 'refer';
    }
  };

  const getRiskClass = (riskBand) => {
    switch (riskBand?.toUpperCase()) {
      case 'VERY_LOW':
        return 'risk-very-low';
      case 'LOW':
        return 'risk-low';
      case 'MEDIUM':
        return 'risk-medium';
      case 'HIGH':
        return 'risk-high';
      case 'VERY_HIGH':
        return 'risk-very-high';
      default:
        return 'risk-medium';
    }
  };

  const getRiskPercentage = (pd) => {
    return (pd * 100).toFixed(2);
  };

  const getConfidencePercentage = (confidence) => {
    return (confidence * 100).toFixed(1);
  };

  const getDecisionMessage = (decision) => {
    switch (decision.toLowerCase()) {
      case 'approve':
        return 'Congratulations! Your application has been approved.';
      case 'refer':
        return 'Your application requires manual review for final decision.';
      case 'reject':
        return 'Unfortunately, we cannot approve your application at this time.';
      case 'escalate':
        return 'Your application has been escalated for senior review.';
      default:
        return 'Your application is being processed.';
    }
  };

  const getExposureLabel = (band) => {
    switch (band?.toUpperCase()) {
      case 'VERY_LOW':
        return 'Very Low Exposure';
      case 'LOW':
        return 'Low Exposure';
      case 'MEDIUM':
        return 'Medium Exposure';
      case 'HIGH':
        return 'High Exposure';
      case 'VERY_HIGH':
        return 'Very High Exposure';
      default:
        return band || 'Unknown';
    }
  };

  return (
    <div>
      {/* Decision Banner */}
      <div className={`decision-banner ${getDecisionClass(data.final_decision)}`}>
        <h1 className="decision-title">{data.final_decision}</h1>
        <p className="decision-message">{getDecisionMessage(data.final_decision)}</p>
      </div>

      {/* Metrics Grid */}
      <div className="metrics-grid">
        {/* Risk Score */}
        <div className="metric-card">
          <div className={`metric-value ${getRiskClass(data.risk_band)}`}>
            {getRiskPercentage(data.pd || 0)}%
          </div>
          <div className="metric-label">Risk Score</div>
          <div className="metric-description">
            {data.risk_band_explanation?.interpretation || 'Based on credit profile'}
          </div>
        </div>

        {/* Risk Band */}
        <div className="metric-card">
          <div className={`metric-value ${getRiskClass(data.risk_band)}`}>
            {data.risk_band?.replace('_', ' ') || 'N/A'}
          </div>
          <div className="metric-label">Risk Category</div>
          <div className="metric-description">
            {data.risk_band_explanation?.typical_outcome || 'Assessment based on profile'}
          </div>
        </div>

        {/* Confidence Score */}
        <div className="metric-card">
          <div className="metric-value">
            {getConfidencePercentage(data.confidence_score)}%
          </div>
          <div className="metric-label">Confidence</div>
          <div className="metric-description">
            {data.confidence_explanation?.interpretation || 'Model certainty level'}
          </div>
        </div>

        {/* Exposure Band */}
        <div className="metric-card">
          <div className="metric-value">
            {getExposureLabel(data.exposure_band)}
          </div>
          <div className="metric-label">Exposure Level</div>
          <div className="metric-description">
            {data.exposure_band_explanation?.interpretation || 'Financial exposure assessment'}
          </div>
        </div>
      </div>

      {/* Confidence Meter */}
      <div className="card">
        <h3 className="card-title">Assessment Confidence</h3>
        <div className="confidence-bar">
          <div
            className="confidence-fill"
            style={{ width: `${getConfidencePercentage(data.confidence_score)}%` }}
          ></div>
        </div>
        <div className="confidence-label">
          <span>{data.confidence_band?.replace('_', ' ') || 'N/A'}</span>
          <span>{getConfidencePercentage(data.confidence_score)}%</span>
        </div>
        <p className="confidence-description">
          {data.confidence_explanation?.recommended_action || 'Automated decision appropriate'}
        </p>
      </div>

      {/* Risk Band Details */}
      {data.risk_band_explanation && (
        <div className="card">
          <h3 className="card-title">Risk Analysis Details</h3>
          <div className="detail-grid">
            <div className="detail-item">
              <span className="detail-label">PD Range</span>
              <span className="detail-value">{data.risk_band_explanation.pd_range || 'N/A'}</span>
            </div>
            <div className="detail-item">
              <span className="detail-label">Typical Outcome</span>
              <span className="detail-value">{data.risk_band_explanation.typical_outcome || 'N/A'}</span>
            </div>
            <div className="detail-item">
              <span className="detail-label">Monitoring</span>
              <span className="detail-value">{data.risk_band_explanation.monitoring || 'N/A'}</span>
            </div>
          </div>
        </div>
      )}

      {/* Exposure Band Details */}
      {data.exposure_band_explanation && (
        <div className="card">
          <h3 className="card-title">Exposure Analysis</h3>
          <div className="detail-grid">
            <div className="detail-item">
              <span className="detail-label">Loan Amount Range</span>
              <span className="detail-value">{data.exposure_band_explanation.amount_range || 'N/A'}</span>
            </div>
            <div className="detail-item">
              <span className="detail-label">LTI Range</span>
              <span className="detail-value">{data.exposure_band_explanation.lti_range || 'N/A'}</span>
            </div>
            <div className="detail-item">
              <span className="detail-label">Loss Potential</span>
              <span className="detail-value">{data.exposure_band_explanation.loss_potential || 'N/A'}</span>
            </div>
          </div>
        </div>
      )}

      {/* Reason Codes */}
      {data.reason_codes && data.reason_codes.length > 0 && (
        <div className="card">
          <h3 className="card-title">Decision Factors</h3>
          <div className="reason-list">
            {data.reason_codes.map((code, index) => (
              <div key={index} className="reason-item">
                <span className="reason-text">{code.replace(/_/g, ' ')}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Policy Status */}
      {data.policy_passed !== undefined && (
        <div className="card">
          <h3 className="card-title">Policy Check</h3>
          <div className="policy-status">
            <div className={`policy-icon ${data.policy_passed ? 'success' : 'error'}`}>
              {data.policy_passed ? '✓' : '✗'}
            </div>
            <div className="policy-info">
              <div className="policy-title">
                {data.policy_passed ? 'All Policies Passed' : 'Policy Requirements Not Met'}
              </div>
              <div className="policy-desc">
                {data.policy_decision || 'Automated policy validation'}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Application Details */}
      <div className="card">
        <h3 className="card-title">Application Reference</h3>
        <div className="reference-info">
          <strong>Application ID:</strong> {data.application_id}
        </div>
        <div className="reference-info">
          <strong>Timestamp:</strong> {new Date(data.timestamp).toLocaleString()}
        </div>
      </div>
    </div>
  );
};

export default Results;
