export default function ResultsSection({ analysisData, onNewAnalysis }) {
  return (
    <section className="results-section">
      <div className="results-header">
        <h2>Analysis Complete</h2>
        <button className="btn-secondary" onClick={onNewAnalysis}>
          <i className="fas fa-plus"></i>
          New Analysis
        </button>
      </div>
      
      <div className="results-container">
        {/* Executive Summary */}
        <div className="result-card summary-card">
          <div className="card-header">
            <h3><i className="fas fa-chart-pie"></i> Executive Summary</h3>
          </div>
          <div className="summary-content">
            <div className="summary-stats" style={{
              display: 'grid',
              gridTemplateColumns: 'repeat(auto-fit, minmax(150px, 1fr))',
              gap: '1rem',
              marginTop: '1rem'
            }}>
              <div className="stat-item" style={{ textAlign: 'center' }}>
                <span className="stat-label" style={{ 
                  display: 'block', 
                  fontSize: '0.875rem', 
                  color: 'var(--text-secondary)',
                  marginBottom: '0.5rem'
                }}>Skill Match</span>
                <span className="stat-value" style={{ 
                  display: 'block', 
                  fontSize: '1.5rem', 
                  fontWeight: 'bold', 
                  color: 'var(--success-color)'
                }}>75%</span>
              </div>
              <div className="stat-item" style={{ textAlign: 'center' }}>
                <span className="stat-label" style={{ 
                  display: 'block', 
                  fontSize: '0.875rem', 
                  color: 'var(--text-secondary)',
                  marginBottom: '0.5rem'
                }}>Key Strengths</span>
                <span className="stat-value" style={{ 
                  display: 'block', 
                  fontSize: '1.5rem', 
                  fontWeight: 'bold', 
                  color: 'var(--primary-color)'
                }}>8</span>
              </div>
              <div className="stat-item" style={{ textAlign: 'center' }}>
                <span className="stat-label" style={{ 
                  display: 'block', 
                  fontSize: '0.875rem', 
                  color: 'var(--text-secondary)',
                  marginBottom: '0.5rem'
                }}>Skill Gaps</span>
                <span className="stat-value" style={{ 
                  display: 'block', 
                  fontSize: '1.5rem', 
                  fontWeight: 'bold', 
                  color: 'var(--warning-color)'
                }}>3</span>
              </div>
            </div>
          </div>
        </div>

        {/* Skill Gap Analysis */}
        <div className="result-card">
          <h3><i className="fas fa-exclamation-triangle"></i> Skill Gap Analysis</h3>
          <p style={{ color: 'var(--text-secondary)', marginTop: '0.5rem' }}>
            Analysis shows strong foundation with room for improvement in key areas.
          </p>
        </div>

        {/* Upskilling Recommendations */}
        <div className="result-card">
          <h3><i className="fas fa-graduation-cap"></i> Personalized Upskilling Plan</h3>
          <p style={{ color: 'var(--text-secondary)', marginTop: '0.5rem' }}>
            Recommended learning path and resources for skill development.
          </p>
        </div>

        {/* Market Insights */}
        <div className="result-card">
          <h3><i className="fas fa-trending-up"></i> Market Insights</h3>
          <p style={{ color: 'var(--text-secondary)', marginTop: '0.5rem' }}>
            Current market demand and salary trends for target role.
          </p>
        </div>

        {/* Debug Data */}
        <div className="result-card">
          <h3>Debug Data</h3>
          <pre style={{ 
            fontSize: '0.75rem', 
            color: 'var(--text-muted)', 
            overflow: 'auto',
            maxHeight: '200px',
            background: 'var(--bg-primary)',
            padding: '1rem',
            borderRadius: '0.5rem',
            marginTop: '0.5rem'
          }}>
            {JSON.stringify(analysisData, null, 2)}
          </pre>
        </div>
      </div>

      {/* Action Buttons */}
      <div className="results-actions" style={{
        display: 'flex',
        gap: '1rem',
        justifyContent: 'center',
        marginTop: '2rem'
      }}>
        <button className="btn-primary">
          <i className="fas fa-download"></i>
          Download Full Report
        </button>
        <button className="btn-secondary">
          <i className="fas fa-share-alt"></i>
          Share Results
        </button>
      </div>
    </section>
  )
}
