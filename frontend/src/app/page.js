'use client'

import { useState, useEffect } from 'react'
import { api } from '../library/api'
import Header from '../components/Header'
import UploadSection from '../components/UploadSection'
import WorkflowSection from '../components/WorkflowSection'
import ResultsSection from '../components/ResultsSection'
import SettingsModal from '../components/SettingsModal'

const SECTIONS = {
  UPLOAD: 'upload',
  WORKFLOW: 'workflow', 
  RESULTS: 'results'
}

export default function Home() {
  const [currentSection, setCurrentSection] = useState(SECTIONS.UPLOAD)
  const [showSettings, setShowSettings] = useState(false)
  const [selectedFile, setSelectedFile] = useState(null)
  const [targetRole, setTargetRole] = useState('senior-ai-engineer')
  const [isLoading, setIsLoading] = useState(false)
  const [analysisData, setAnalysisData] = useState(null)
  
  const [backendStatus, setBackendStatus] = useState({
    connected: false,
    loading: true,
    error: null
  })

  useEffect(() => {
    testBackendConnection()
  }, [])

  const testBackendConnection = async () => {
    setBackendStatus(prev => ({ ...prev, loading: true, error: null }))
    
    try {
      console.log('🔍 Testing backend connection...')
      const healthResponse = await api.getHealth()
      
      setBackendStatus({
        connected: true,
        loading: false,
        error: null
      })
      
      console.log('✅ Backend connection successful!', healthResponse)
      
    } catch (error) {
      console.error('❌ Backend connection failed:', error)
      
      setBackendStatus({
        connected: false,
        loading: false,
        error: error.message
      })
    }
  }

  const handleStartAnalysis = async (file, role) => {
    if (!file || !backendStatus.connected) return
    
    setIsLoading(true)
    setCurrentSection(SECTIONS.WORKFLOW)
    
    console.log('🚀 Starting multi-agent analysis workflow...', { 
      file: file.name, 
      role,
      size: file.size 
    })
  }

  const handleWorkflowComplete = (data) => {
    console.log('✅ Workflow completed with data:', data)
    setAnalysisData(data)
    setIsLoading(false)
    setCurrentSection(SECTIONS.RESULTS)
  }

  const handleWorkflowBack = () => {
    console.log('🔙 Returning to upload section')
    setCurrentSection(SECTIONS.UPLOAD)
    setIsLoading(false)
  }

  const handleNewAnalysis = () => {
    setSelectedFile(null)
    setAnalysisData(null)
    setCurrentSection(SECTIONS.UPLOAD)
    setIsLoading(false)
  }

  return (
    <div className="min-h-screen bg-bg-primary flex flex-col">
      <Header 
        onSettingsClick={() => setShowSettings(true)}
        backendStatus={backendStatus}
      />
      
      <main className="flex-1 flex flex-col">
        {currentSection === SECTIONS.UPLOAD && (
          <UploadSection
            onStartAnalysis={handleStartAnalysis}
            backendStatus={backendStatus}
            selectedFile={selectedFile}
            setSelectedFile={setSelectedFile}
            targetRole={targetRole}
            setTargetRole={setTargetRole}
            isLoading={isLoading}
          />
        )}
        
        {currentSection === SECTIONS.WORKFLOW && (
          <WorkflowSection
            onComplete={handleWorkflowComplete}
            onBack={handleWorkflowBack}
            selectedFile={selectedFile}
            targetRole={targetRole}
          />
        )}
        
        {currentSection === SECTIONS.RESULTS && (
          <ResultsSection
            analysisData={analysisData}
            onNewAnalysis={handleNewAnalysis}
            onBack={() => setCurrentSection(SECTIONS.WORKFLOW)}
          />
        )}
      </main>

      <SettingsModal
        showSettings={showSettings}
        onClose={() => setShowSettings(false)}
      />
    </div>
  )
}