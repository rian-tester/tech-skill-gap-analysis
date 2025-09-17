'use client'

import { useState, useEffect } from 'react'

export default function WorkflowSection({ 
  onComplete, 
  onBack, 
  selectedFile, 
  targetRole 
}) {
  const [currentStep, setCurrentStep] = useState(0)
  const [progress, setProgress] = useState(0)
  const [agents, setAgents] = useState([
    {
      id: 1,
      name: "CV Parsing & Normalization",
      description: "Extracting and structuring CV data",
      icon: "fas fa-file-code",
      status: "waiting", // waiting, active, completed, error
      output: null,
      progress: 0
    },
    {
      id: 2,
      name: "Specialized Skill Analyst", 
      description: "Identifying explicit and implicit skills",
      icon: "fas fa-search",
      status: "waiting",
      output: null,
      progress: 0
    },
    {
      id: 3,
      name: "Market Intelligence",
      description: "Analyzing current market demands", 
      icon: "fas fa-chart-line",
      status: "waiting",
      output: null,
      progress: 0
    },
    {
      id: 4,
      name: "Recommendation & Report",
      description: "Generating comprehensive skill gap analysis",
      icon: "fas fa-file-alt", 
      status: "waiting",
      output: null,
      progress: 0
    }
  ])

  useEffect(() => {
    // Start the workflow when component mounts
    startWorkflow()
  }, [])

  const startWorkflow = async () => {
    console.log('🚀 Starting multi-agent workflow...', { file: selectedFile?.name, role: targetRole })
    
    // Simulate workflow progression
    for (let i = 0; i < agents.length; i++) {
      await processAgent(i)
    }
    
    // Complete workflow
    setTimeout(() => {
      console.log('✅ Workflow completed!')
      if (onComplete) {
        onComplete({
          cvAnalysis: mockCVAnalysis,
          gapAnalysis: mockGapAnalysis,
          marketIntelligence: mockMarketData,
          reportData: mockReport
        })
      }
    }, 1000)
  }

  const processAgent = (agentIndex) => {
    return new Promise((resolve) => {
      // Set agent to active
      setAgents(prev => prev.map((agent, idx) => 
        idx === agentIndex 
          ? { ...agent, status: 'active' }
          : agent
      ))

      // Update overall progress
      setCurrentStep(agentIndex + 1)
      setProgress(((agentIndex + 1) / agents.length) * 100)

      // Simulate processing time (2-4 seconds per agent)
      const processingTime = 2000 + Math.random() * 2000
      
      setTimeout(() => {
        // Set agent to completed with mock output
        setAgents(prev => prev.map((agent, idx) => 
          idx === agentIndex 
            ? { 
                ...agent, 
                status: 'completed',
                output: getMockOutput(agentIndex),
                progress: 100
              }
            : agent
        ))
        
        resolve()
      }, processingTime)
    })
  }

  const getMockOutput = (agentIndex) => {
    const outputs = [
      {
        type: "parsing",
        data: "✅ CV parsed successfully\n📄 42 sections identified\n🔧 Skills extracted: 18 technical, 12 soft"
      },
      {
        type: "analysis", 
        data: "🎯 Core skills identified\n💡 5 implicit skills detected\n📊 Confidence score: 87%"
      },
      {
        type: "market",
        data: "📈 Market demand: High\n💰 Avg salary: $120K-180K\n🔥 Top skills in demand: 8/18 match"
      },
      {
        type: "report",
        data: "📋 Gap analysis complete\n🎯 3 priority skill gaps identified\n🚀 Learning path generated"
      }
    ]
    return outputs[agentIndex]
  }

  const getStatusColor = (status) => {
    switch (status) {
      case 'waiting': return 'text-text-muted'
      case 'active': return 'text-warning animate-pulse'
      case 'completed': return 'text-success'
      case 'error': return 'text-error'
      default: return 'text-text-muted'
    }
  }

  const getAgentIconColor = (status) => {
    switch (status) {
      case 'waiting': return 'bg-bg-tertiary text-text-muted'
      case 'active': return 'bg-warning/20 text-warning'
      case 'completed': return 'bg-success/20 text-success'
      case 'error': return 'bg-error/20 text-error'
      default: return 'bg-bg-tertiary text-text-muted'
    }
  }

  return (
    <section className="flex-1 p-6">
      <div className="max-w-6xl mx-auto">
        {/* Workflow Header */}
        <div className="flex items-center justify-between mb-8">
          <div className="flex-1">
            <h2 className="text-3xl font-bold text-text-primary mb-4">
              Multi-Agent Analysis in Progress
            </h2>
            
            {/* Progress Bar */}
            <div className="bg-bg-tertiary rounded-full h-3 mb-2 overflow-hidden">
              <div 
                className="h-full bg-gradient-to-r from-primary to-secondary transition-all duration-500 ease-out"
                style={{ width: `${progress}%` }}
              ></div>
            </div>
            
            <div className="flex items-center justify-between text-sm">
              <span className="text-text-secondary">
                Step {currentStep} of {agents.length}
              </span>
              <span className="text-text-secondary">
                {Math.round(progress)}% Complete
              </span>
            </div>
          </div>
          
          {onBack && (
            <button 
              onClick={onBack}
              className="ml-6 bg-bg-tertiary hover:bg-bg-tertiary/80 text-text-primary font-medium py-2 px-4 rounded-lg transition-all duration-200 flex items-center space-x-2"
            >
              <i className="fas fa-arrow-left"></i>
              <span>Back</span>
            </button>
          )}
        </div>

        {/* Agents Grid */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
          {agents.map((agent, index) => (
            <div 
              key={agent.id}
              className={`bg-bg-secondary rounded-2xl p-6 border transition-all duration-300 ${
                agent.status === 'active' 
                  ? 'border-warning shadow-lg' 
                  : agent.status === 'completed'
                    ? 'border-success shadow-md'
                    : 'border-border'
              }`}
            >
              {/* Agent Header */}
              <div className="flex items-center justify-between mb-4">
                <div className="flex items-center space-x-4">
                  <div className={`w-12 h-12 rounded-xl flex items-center justify-center transition-all duration-300 ${getAgentIconColor(agent.status)}`}>
                    <i className={`${agent.icon} text-xl`}></i>
                  </div>
                  
                  <div>
                    <h3 className="text-lg font-semibold text-text-primary">
                      {agent.name}
                    </h3>
                    <p className="text-sm text-text-secondary">
                      {agent.description}
                    </p>
                  </div>
                </div>
                
                <div className={`w-3 h-3 rounded-full ${getStatusColor(agent.status)}`}>
                  <i className="fas fa-circle"></i>
                </div>
              </div>

              {/* Agent Output */}
              <div className="min-h-[100px] bg-bg-tertiary rounded-lg p-4">
                {agent.status === 'waiting' && (
                  <div className="flex items-center justify-center h-full text-text-muted">
                    <i className="fas fa-clock mr-2"></i>
                    Waiting...
                  </div>
                )}
                
                {agent.status === 'active' && (
                  <div className="flex items-center justify-center h-full">
                    <div className="flex space-x-1">
                      <div className="w-2 h-2 bg-warning rounded-full animate-bounce" style={{ animationDelay: '0ms' }}></div>
                      <div className="w-2 h-2 bg-warning rounded-full animate-bounce" style={{ animationDelay: '150ms' }}></div>
                      <div className="w-2 h-2 bg-warning rounded-full animate-bounce" style={{ animationDelay: '300ms' }}></div>
                    </div>
                  </div>
                )}
                
                {agent.status === 'completed' && agent.output && (
                  <div className="text-sm text-text-primary whitespace-pre-line">
                    {agent.output.data}
                  </div>
                )}
              </div>
            </div>
          ))}
        </div>

        {/* Workflow Visualization */}
        <div className="flex items-center justify-center space-x-4 bg-bg-secondary rounded-2xl p-6">
          {agents.map((agent, index) => (
            <div key={agent.id} className="flex items-center">
              <div className={`w-12 h-12 rounded-full flex items-center justify-center text-lg font-bold transition-all duration-300 ${
                agent.status === 'completed' 
                  ? 'bg-success text-white' 
                  : agent.status === 'active'
                    ? 'bg-warning text-white animate-pulse'
                    : 'bg-bg-tertiary text-text-muted'
              }`}>
                {agent.status === 'completed' ? (
                  <i className="fas fa-check"></i>
                ) : (
                  agent.id
                )}
              </div>
              
              {index < agents.length - 1 && (
                <div className={`w-8 h-1 mx-2 transition-all duration-300 ${
                  agent.status === 'completed' ? 'bg-success' : 'bg-bg-tertiary'
                }`}></div>
              )}
            </div>
          ))}
        </div>
      </div>
    </section>
  )
}

// Mock data for testing
const mockCVAnalysis = {
  skills: ['React', 'Node.js', 'Python', 'AI/ML'],
  experience: '5 years',
  education: 'Computer Science'
}

const mockGapAnalysis = {
  gaps: ['LangGraph', 'Vector Databases', 'Prompt Engineering'],
  matchScore: 0.75
}

const mockMarketData = {
  demand: 'High',
  salary: '$120K-180K',
  trends: ['AI Integration', 'Multi-Agent Systems']
}

const mockReport = {
  recommendations: ['Learn LangGraph', 'Practice Prompt Engineering'],
  timeline: '3-6 months'
}