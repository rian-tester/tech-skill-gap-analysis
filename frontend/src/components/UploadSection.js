export default function UploadSection({ onStartAnalysis, backendConnected }) {
  return (
    <section className="upload-section">
      <div className="upload-card">
        <div className="upload-icon">
          <i className="fas fa-cloud-upload-alt"></i>
        </div>
        <h2>Analyze Candidate CV</h2>
        <p>Upload a CV to identify skill gaps and upskilling opportunities</p>
        
        {!backendConnected && (
          <div className="alert alert-warning">
            <i className="fas fa-exclamation-triangle"></i>
            Backend is not connected. Please check the connection.
          </div>
        )}
        
        <div className="upload-area">
          <div className="upload-placeholder">
            <i className="fas fa-file-alt"></i>
            <span>Drag & drop CV here or click to browse</span>
          </div>
        </div>
        
        <div className="role-selector">
          <label htmlFor="roleSelect">Target Role:</label>
          <select id="roleSelect" className="role-select">
            <option value="senior-frontend-developer">Senior Frontend Developer</option>
            <option value="senior-backend-developer">Senior Backend Developer</option>
            <option value="full-stack-developer">Full-Stack Developer</option>
          </select>
        </div>
        
        <button 
          className="btn-primary" 
          onClick={onStartAnalysis}
          disabled={!backendConnected}
        >
          <i className="fas fa-rocket"></i>
          Start Analysis
        </button>
      </div>
    </section>
  )
}
