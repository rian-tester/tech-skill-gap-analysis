'use client'

export default function Header({ onSettingsClick, backendStatus }) {
  return (
    <header className="sticky top-0 z-50 bg-bg-secondary/80 backdrop-blur-lg border-b border-border">
      <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          {/* Logo */}
          <div className="flex items-center space-x-3">
            <div className="text-3xl">
              <i className="fas fa-brain bg-gradient-to-r from-primary to-secondary bg-clip-text text-transparent"></i>
            </div>
            <h1 className="text-xl font-bold bg-gradient-to-r from-text-primary to-text-secondary bg-clip-text text-transparent">
              Skill Gap Analyst
            </h1>
          </div>

          {/* Header Actions */}
          <div className="flex items-center space-x-4">
            {/* Backend Status */}
            <div className="flex items-center space-x-2">
              <div className={`w-2 h-2 rounded-full ${
                backendStatus.loading 
                  ? 'bg-warning animate-pulse' 
                  : backendStatus.connected 
                    ? 'bg-success' 
                    : 'bg-error'
              }`}></div>
              <span className="text-sm text-text-muted">
                {backendStatus.loading 
                  ? 'Connecting...' 
                  : backendStatus.connected 
                    ? 'Connected' 
                    : 'Offline'
                }
              </span>
            </div>

            {/* Settings Button */}
            <button
              onClick={onSettingsClick}
              className="p-2 rounded-lg bg-bg-tertiary hover:bg-bg-tertiary/80 text-text-secondary hover:text-text-primary transition-all duration-200"
            >
              <i className="fas fa-cog text-lg"></i>
            </button>
          </div>
        </div>
      </div>
    </header>
  )
}
