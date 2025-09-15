export default function WorkflowSection({ onAnalysisComplete, onBack }) {
  return (
    <section className="workflow-section">
      <div className="workflow-header">
        <h2>Multi-Agent Analysis in Progress</h2>
        <button onClick={onBack} className="btn-secondary">
          <i className="fas fa-arrow-left"></i>
          Back
        </button>
      </div>
      
      <div className="agents-container">
        <div className="agent-card">
          <div className="agent-header">
            <div className="agent-icon parsing">
              <i className="fas fa-file-code"></i>
            </div>
            <div className="agent-info">
              <h3>CV Parsing & Normalization</h3>
              <p>Extracting and structuring CV data</p>
            </div>
          </div>
        </div>
      </div>
      
      <button 
        onClick={() => onAnalysisComplete({ test: 'data' })}
        className="btn-primary"
      >
        Simulate Complete
      </button>
    </section>
  )
}
