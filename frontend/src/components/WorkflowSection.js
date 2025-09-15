export default function WorkflowSection({ onAnalysisComplete, onBack }) {
  return (
    <section className="workflow-section">
      <div className="workflow-header">
        <div>
          <h2>Multi-Agent Analysis in Progress</h2>
          <div className="progress-indicator">
            <div className="progress-bar">
              <div className="progress-fill" style={{ width: '25%' }}></div>
            </div>
            <span className="progress-text">Initializing...</span>
          </div>
        </div>
        <button onClick={onBack} className="btn-secondary">
          <i className="fas fa-arrow-left"></i>
          Back
        </button>
      </div>
      
      <div className="agents-container">
        {/* CV Parsing Agent */}
        <div className="agent-card">
          <div className="agent-header">
            <div className="agent-icon parsing">
              <i className="fas fa-file-code"></i>
            </div>
            <div className="agent-info">
              <h3>CV Parsing & Normalization</h3>
              <p>Extracting and structuring CV data</p>
            </div>
            <div className="agent-status">
              <i className="fas fa-circle text-yellow-400"></i>
            </div>
          </div>
          <div className="agent-output">
            <div className="loading-dots">
              <span></span>
              <span></span>
              <span></span>
            </div>
          </div>
        </div>

        {/* Skill Analyst Agent */}
        <div className="agent-card">
          <div className="agent-header">
            <div className="agent-icon analysis">
              <i className="fas fa-search"></i>
            </div>
            <div className="agent-info">
              <h3>Specialized Skill Analyst</h3>
              <p>Identifying explicit and implicit skills</p>
            </div>
            <div className="agent-status">
              <i className="fas fa-circle text-gray-400"></i>
            </div>
          </div>
          <div className="agent-output">
            <div className="loading-dots">
              <span></span>
              <span></span>
              <span></span>
            </div>
          </div>
        </div>

        {/* Market Intelligence Agent */}
        <div className="agent-card">
          <div className="agent-header">
            <div className="agent-icon market">
              <i className="fas fa-chart-line"></i>
            </div>
            <div className="agent-info">
              <h3>Market Intelligence</h3>
              <p>Analyzing current market demands</p>
            </div>
            <div className="agent-status">
              <i className="fas fa-circle text-gray-400"></i>
            </div>
          </div>
          <div className="agent-output">
            <div className="loading-dots">
              <span></span>
              <span></span>
              <span></span>
            </div>
          </div>
        </div>

        {/* Report Generator Agent */}
        <div className="agent-card">
          <div className="agent-header">
            <div className="agent-icon report">
              <i className="fas fa-file-alt"></i>
            </div>
            <div className="agent-info">
              <h3>Recommendation & Report</h3>
              <p>Generating comprehensive skill gap analysis</p>
            </div>
            <div className="agent-status">
              <i className="fas fa-circle text-gray-400"></i>
            </div>
          </div>
          <div className="agent-output">
            <div className="loading-dots">
              <span></span>
              <span></span>
              <span></span>
            </div>
          </div>
        </div>
      </div>
      
      {/* Workflow Visualization */}
      <div className="workflow-graph" style={{ 
        display: 'flex', 
        justifyContent: 'center', 
        alignItems: 'center', 
        gap: '1rem', 
        marginBottom: '2rem' 
      }}>
        <div className="workflow-node active" style={{
          width: '40px',
          height: '40px',
          borderRadius: '50%',
          background: 'linear-gradient(135deg, var(--primary-color), var(--secondary-color))',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          color: 'white',
          fontWeight: 'bold'
        }}>1</div>
        <div className="workflow-connector" style={{
          width: '40px',
          height: '2px',
          background: 'var(--border-color)'
        }}></div>
        <div className="workflow-node" style={{
          width: '40px',
          height: '40px',
          borderRadius: '50%',
          background: 'var(--bg-tertiary)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          color: 'var(--text-secondary)',
          fontWeight: 'bold'
        }}>2</div>
        <div className="workflow-connector" style={{
          width: '40px',
          height: '2px',
          background: 'var(--border-color)'
        }}></div>
        <div className="workflow-node" style={{
          width: '40px',
          height: '40px',
          borderRadius: '50%',
          background: 'var(--bg-tertiary)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          color: 'var(--text-secondary)',
          fontWeight: 'bold'
        }}>3</div>
        <div className="workflow-connector" style={{
          width: '40px',
          height: '2px',
          background: 'var(--border-color)'
        }}></div>
        <div className="workflow-node" style={{
          width: '40px',
          height: '40px',
          borderRadius: '50%',
          background: 'var(--bg-tertiary)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          color: 'var(--text-secondary)',
          fontWeight: 'bold'
        }}>4</div>
      </div>
      
      <div style={{ textAlign: 'center' }}>
        <button 
          onClick={() => onAnalysisComplete({ test: 'data' })}
          className="btn-primary"
        >
          <i className="fas fa-forward"></i>
          Simulate Complete
        </button>
      </div>
    </section>
  )
}
