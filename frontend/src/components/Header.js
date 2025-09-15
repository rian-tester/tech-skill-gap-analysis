export default function Header({ onShowSettings }) {
  return (
    <header className="header">
      <div className="header-content">
        <div className="logo">
          <i className="fas fa-brain"></i>
          <h1>Skill Gap Analyst</h1>
        </div>
        <div className="header-actions">
          <button 
            className="btn-secondary" 
            onClick={onShowSettings}
            title="Settings"
          >
            <i className="fas fa-cog"></i>
          </button>
        </div>
      </div>
    </header>
  )
}
