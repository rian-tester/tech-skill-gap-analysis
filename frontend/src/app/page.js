'use client'

import { useState, useEffect } from 'react'
import { api } from '../library/api'
import Header from '../components/Header'
import UploadSection from '../components/UploadSection'
import SettingsModal from '../components/SettingsModal'

export default function Home() {
  const [showSettings, setShowSettings] = useState(false)
  const [selectedFile, setSelectedFile] = useState(null)
  const [targetRole, setTargetRole] = useState('senior-ai-engineer')
  const [isLoading, setIsLoading] = useState(false)
  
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
    
    try {
      console.log('🚀 Starting analysis...', { file: file.name, role })
      
      setTimeout(() => {
        setIsLoading(false)
        console.log('✅ Analysis would complete here')
        alert('Analysis completed! (This is a placeholder - workflow view coming next)')
      }, 2000)
      
    } catch (error) {
      console.error('❌ Analysis failed:', error)
      setIsLoading(false)
      alert('Analysis failed: ' + error.message)
    }
  }

  return (
    <div className="min-h-screen bg-bg-primary flex flex-col">
      <Header 
        onSettingsClick={() => setShowSettings(true)}
        backendStatus={backendStatus}
      />
      
      <main className="flex-1 flex flex-col">
        <UploadSection
          onStartAnalysis={handleStartAnalysis}
          backendStatus={backendStatus}
          selectedFile={selectedFile}
          setSelectedFile={setSelectedFile}
          targetRole={targetRole}
          setTargetRole={setTargetRole}
          isLoading={isLoading}
        />
      </main>

      <SettingsModal
        showSettings={showSettings}
        onClose={() => setShowSettings(false)}
      />
    </div>
  )
}