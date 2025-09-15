export default function SettingsModal({ onClose }) {
  return (
    <div className="modal">
      <div className="modal-content">
        <div className="modal-header">
          <h3>Analysis Settings</h3>
          <button className="modal-close" onClick={onClose}>
            <i className="fas fa-times"></i>
          </button>
        </div>
        <div className="modal-body">
          <div className="setting-item" style={{ marginBottom: '1.5rem' }}>
            <label htmlFor="confidenceThreshold" style={{ 
              display: 'block', 
              marginBottom: '0.5rem',
              fontWeight: '500'
            }}>
              Confidence Threshold
            </label>
            <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
              <input 
                type="range" 
                id="confidenceThreshold" 
                min="0" 
                max="100" 
                defaultValue="75"
                style={{ flex: 1 }}
              />
              <span style={{ 
                minWidth: '40px',
                color: 'var(--text-secondary)',
                fontSize: '0.875rem'
              }}>
                75%
              </span>
            </div>
          </div>

          <div className="setting-item" style={{ marginBottom: '1.5rem' }}>
            <label htmlFor="marketDepth" style={{ 
              display: 'block', 
              marginBottom: '0.5rem',
              fontWeight: '500'
            }}>
              Market Research Depth
            </label>
            <select 
              id="marketDepth"
              style={{
                width: '100%',
                padding: '0.75rem',
                background: 'var(--bg-primary)',
                border: '1px solid var(--border-color)',
                borderRadius: 'var(--radius)',
                color: 'var(--text-primary)',
                fontSize: '0.875rem'
              }}
            >
              <option value="shallow">Shallow (Fast)</option>
              <option value="medium" selected>Medium (Balanced)</option>
              <option value="deep">Deep (Comprehensive)</option>
            </select>
          </div>

          <div className="setting-item">
            <label htmlFor="reportFormat" style={{ 
              display: 'block', 
              marginBottom: '0.5rem',
              fontWeight: '500'
            }}>
              Report Format
            </label>
            <select 
              id="reportFormat"
              style={{
                width: '100%',
                padding: '0.75rem',
                background: 'var(--bg-primary)',
                border: '1px solid var(--border-color)',
                borderRadius: 'var(--radius)',
                color: 'var(--text-primary)',
                fontSize: '0.875rem'
              }}
            >
              <option value="markdown" selected>Markdown</option>
              <option value="pdf">PDF</option>
              <option value="html">HTML</option>
            </select>
          </div>
        </div>
        <div className="modal-footer">
          <button className="btn-secondary" onClick={onClose}>
            Cancel
          </button>
          <button className="btn-primary" onClick={onClose}>
            Save Settings
          </button>
        </div>
      </div>
    </div>
  )
}
