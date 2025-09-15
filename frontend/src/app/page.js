'use client'

import { useState, useEffect } from 'react'
import { api } from '../library/api'

// Import components (we'll create these next)
import Header from '../components/Header'
import UploadSection from '../components/UploadSection'
import WorkflowSection from '../components/WorkflowSection'
import ResultsSection from '../components/ResultsSection'
import SettingsModal from '../components/SettingsModal'

// App sections enum
const SECTIONS = {
  UPLOAD: 'upload',
  WORKFLOW: 'workflow', 
  RESULTS: 'results'
}

export default function Home() {
  // Main app state
  const [currentSection, setCurrentSection] = useState(SECTIONS.UPLOAD)
  const [isLoading, setIsLoading] = useState(false)
  const [showSettings, setShowSettings] = useState(false)
  
  // Backend connection state
  const [backendStatus, setBackendStatus] = useState({
    connected: false,
    loading: true,
    error: null,
    data: null
  })

  // Analysis state (will be passed to components)
  const [analysisData, setAnalysisData] = useState({
    cvAnalysis: null,
    gapAnalysis: null,
    marketIntelligence: null,
    reportData: null
  })

  // Test backend connection on mount
  useEffect(() => {
    testBackendConnection()
  }, [])

  const testBackendConnection = async () => {
    setBackendStatus(prev => ({ ...prev, loading: true, error: null }))
    
    try {
      console.log('🔍 Testing backend connection...')
      
      // Test both root endpoint and health check
      const [rootResponse, healthResponse] = await Promise.all([
        api.getRoot(),
        api.getHealth()
      ])
      
      setBackendStatus({
        connected: true,
        loading: false,
        error: null,
        data: { root: rootResponse, health: healthResponse }
      })
      
      console.log('✅ Backend connection successful!', { rootResponse, healthResponse })
      
    } catch (error) {
      console.error('❌ Backend connection failed:', error)
      
      setBackendStatus({
        connected: false,
        loading: false,
        error: error.message,
        data: null
      })
    }
  }

  // Navigation handlers
  const handleStartAnalysis = () => {
    setCurrentSection(SECTIONS.WORKFLOW)
  }

  const handleAnalysisComplete = (data) => {
    setAnalysisData(data)
    setCurrentSection(SECTIONS.RESULTS)
  }

  const handleNewAnalysis = () => {
    setAnalysisData({
      cvAnalysis: null,
      gapAnalysis: null,
      marketIntelligence: null,
      reportData: null
    })
    setCurrentSection(SECTIONS.UPLOAD)
  }

  const handleShowSettings = () => {
    setShowSettings(true)
  }

  const handleCloseSettings = () => {
    setShowSettings(false)
  }

  // Render connection status
  const renderConnectionStatus = () => {
    if (backendStatus.loading) {
      return (
        <div className="fixed top-4 right-4 bg-blue-500 text-white px-4 py-2 rounded-lg shadow-lg z-50">
          <i className="fas fa-spinner fa-spin mr-2"></i>
          Connecting to backend...
        </div>
      )
    }

    if (!backendStatus.connected) {
      return (
        <div className="fixed top-4 right-4 bg-red-500 text-white px-4 py-2 rounded-lg shadow-lg z-50">
          <i className="fas fa-exclamation-triangle mr-2"></i>
          Backend disconnected
          <button 
            onClick={testBackendConnection}
            className="ml-2 underline hover:no-underline"
          >
            Retry
          </button>
        </div>
      )
    }

    return (
      <div className="fixed top-4 right-4 bg-green-500 text-white px-4 py-2 rounded-lg shadow-lg z-50">
        <i className="fas fa-check-circle mr-2"></i>
        Backend connected
      </div>
    )
  }

  return (
    <div className="app-container">
      {/* Connection Status */}
      {renderConnectionStatus()}
      
      {/* Header */}
      <Header onShowSettings={handleShowSettings} />

      {/* Main Content */}
      <main className="main-content">
        {/* Upload Section */}
        {currentSection === SECTIONS.UPLOAD && (
          <UploadSection 
            onStartAnalysis={handleStartAnalysis}
            backendConnected={backendStatus.connected}
          />
        )}

        {/* Workflow Section */}
        {currentSection === SECTIONS.WORKFLOW && (
          <WorkflowSection 
            onAnalysisComplete={handleAnalysisComplete}
            onBack={() => setCurrentSection(SECTIONS.UPLOAD)}
          />
        )}

        {/* Results Section */}
        {currentSection === SECTIONS.RESULTS && (
          <ResultsSection 
            analysisData={analysisData}
            onNewAnalysis={handleNewAnalysis}
          />
        )}
      </main>

      {/* Footer */}
      <footer className="footer">
        <div className="footer-content">
          <p>Powered by Multi-Agent AI System • LangGraph Orchestration</p>
          {backendStatus.connected && backendStatus.data?.health && (
            <p className="text-sm text-gray-400">
              API Version: {backendStatus.data.health.version} • 
              Status: {backendStatus.data.health.status}
            </p>
          )}
        </div>
      </footer>

      {/* Settings Modal */}
      {showSettings && (
        <SettingsModal onClose={handleCloseSettings} />
      )}

      {/* Debug Info (only in development) */}
      {process.env.NODE_ENV === 'development' && (
        <div className="fixed bottom-4 left-4 bg-gray-800 text-white p-2 rounded text-xs max-w-sm">
          <strong>Debug Info:</strong>
          <div>Section: {currentSection}</div>
          <div>Backend: {backendStatus.connected ? '✅' : '❌'}</div>
          <div>Loading: {isLoading ? 'Yes' : 'No'}</div>
        </div>
      )}
    </div>
  )
}
