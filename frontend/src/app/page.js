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
  
  // Analysis caching state
  const [analysisCache, setAnalysisCache] = useState({
    file: null,
    role: null,
    fileName: null,
    fileSize: null,
    data: null,
    timestamp: null
  })
  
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

  // Check if analysis needs to be re-run
  const needsNewAnalysis = (file, role) => {
    if (!analysisCache.data) return true
    
    const fileChanged = !analysisCache.file || 
                       analysisCache.fileName !== file.name || 
                       analysisCache.fileSize !== file.size
    const roleChanged = analysisCache.role !== role
    
    console.log('🔍 Checking if new analysis needed:', {
      hasCache: !!analysisCache.data,
      fileChanged,
      roleChanged,
      cachedFile: analysisCache.fileName,
      currentFile: file.name,
      cachedRole: analysisCache.role,
      currentRole: role
    })
    
    return fileChanged || roleChanged
  }

  const handleStartAnalysis = async (file, role) => {
    if (!file || !backendStatus.connected) return
    
    // Check if we can use cached results
    if (!needsNewAnalysis(file, role)) {
      console.log('📋 Using cached analysis results - no API call needed')
      setAnalysisData(analysisCache.data)
      setCurrentSection(SECTIONS.RESULTS)
      return
    }
    
    console.log('🚀 Starting new multi-agent analysis workflow...', { 
      file: file.name, 
      role,
      size: file.size,
      reason: !analysisCache.data ? 'No cache' : 'Cache invalid - new file or role'
    })
    
    // Clear current analysis data for new analysis
    console.log('🧹 Clearing analysis data to force new workflow')
    setAnalysisData(null)
    setIsLoading(true)
    setCurrentSection(SECTIONS.WORKFLOW)
    
    // DEBUGGING - Log request details to track if different inputs are being sent
    console.log('🔍 DEBUGGING - Fresh analysis request:', {
      fileName: file.name,
      fileSize: file.size,
      targetRole: role,
      fileType: file.type,
      timestamp: new Date().toISOString()
    })
  }

  const handleWorkflowComplete = (data) => {
    console.log('✅ Workflow completed with data:', data)
    console.log('🔍 DEBUGGING - Analysis data received:', {
      analysisId: data?.analysis_id,
      overallMatchScore: data?.overall_match_score,
      strengthsCount: data?.strengths?.length,
      skillGapsCount: data?.skill_gaps?.length,
      recommendationsCount: data?.learning_recommendations?.length,
      role: data?.role,
      readinessTimeline: data?.readiness_timeline
    })
    
    // Cache the analysis results
    setAnalysisCache({
      file: selectedFile,
      role: targetRole,
      fileName: selectedFile?.name,
      fileSize: selectedFile?.size,
      data: data,
      timestamp: new Date().toISOString()
    })
    
    setAnalysisData(data)
    setIsLoading(false)
    setCurrentSection(SECTIONS.RESULTS)
    
    console.log('💾 Analysis results cached for future use')
  }

  const handleWorkflowBack = () => {
    console.log('🔙 Returning to upload section')
    setCurrentSection(SECTIONS.UPLOAD)
    setIsLoading(false)
  }

  const handleResultsBack = () => {
    setCurrentSection(SECTIONS.WORKFLOW)
  }

  const handleNewAnalysis = () => {
    console.log('🆕 Starting completely new analysis - clearing cache')
    setSelectedFile(null)
    setAnalysisData(null)
    setAnalysisCache({
      file: null,
      role: null,
      fileName: null,
      fileSize: null,
      data: null,
      timestamp: null
    })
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
            analysisData={analysisData}
          />
        )}
        
        {currentSection === SECTIONS.RESULTS && (
          <ResultsSection
            analysisData={analysisData}
            onNewAnalysis={handleNewAnalysis}
            onBack={handleResultsBack}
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