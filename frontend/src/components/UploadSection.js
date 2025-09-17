'use client'

import { useState, useRef } from 'react'

export default function UploadSection({ 
  onStartAnalysis, 
  backendStatus, 
  selectedFile, 
  setSelectedFile,
  targetRole,
  setTargetRole,
  isLoading 
}) {
  const [dragActive, setDragActive] = useState(false)
  const fileInputRef = useRef(null)

  const handleDrag = (e) => {
    e.preventDefault()
    e.stopPropagation()
    if (e.type === "dragenter" || e.type === "dragover") {
      setDragActive(true)
    } else if (e.type === "dragleave") {
      setDragActive(false)
    }
  }

  const handleDrop = (e) => {
    e.preventDefault()
    e.stopPropagation()
    setDragActive(false)
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFile(e.dataTransfer.files[0])
    }
  }

  const handleChange = (e) => {
    e.preventDefault()
    if (e.target.files && e.target.files[0]) {
      handleFile(e.target.files[0])
    }
  }

  const handleFile = (file) => {
    const validTypes = ['text/plain', 'application/pdf', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document']
    const maxSize = 10 * 1024 * 1024 // 10MB
    
    if (!validTypes.includes(file.type) && !file.name.match(/\.(txt|pdf|docx)$/)) {
      alert('Please upload a .txt, .pdf, or .docx file')
      return
    }
    
    if (file.size > maxSize) {
      alert('File size must be less than 10MB')
      return
    }
    
    setSelectedFile(file)
  }

  const onButtonClick = () => {
    fileInputRef.current?.click()
  }

  const roleOptions = [
    {
      label: "AI / Machine Learning",
      options: [
        { value: "senior-ai-engineer", label: "Senior AI Engineer" },
        { value: "ml-engineer", label: "ML Engineer" },
        { value: "machine-learning-engineer", label: "Machine Learning Engineer" },
        { value: "data-scientist", label: "Data Scientist" },
        { value: "ai-researcher", label: "AI Researcher" },
        { value: "llm-engineer", label: "LLM Engineer" },
        { value: "computer-vision-engineer", label: "Computer Vision Engineer" },
        { value: "nlp-engineer", label: "NLP Engineer" },
        { value: "mlops-engineer", label: "MLOps Engineer" }
      ]
    },
    {
      label: "Game Development",
      options: [
        { value: "game-developer", label: "Game Developer" },
        { value: "gameplay-developer", label: "Gameplay Developer" },
        { value: "game-ai-engineer", label: "Game AI Engineer" },
        { value: "technical-artist", label: "Technical Artist" },
        { value: "3d-graphics-programmer", label: "3D Graphics Programmer" },
        { value: "unity-developer", label: "Unity Developer" },
        { value: "unreal-developer", label: "Unreal Engine Developer" },
        { value: "vr-developer", label: "VR Developer" },
        { value: "ar-developer", label: "AR Developer" }
      ]
    },
    {
      label: "Web Development",
      options: [
        { value: "senior-frontend-developer", label: "Senior Frontend Developer" },
        { value: "senior-backend-developer", label: "Senior Backend Developer" },
        { value: "full-stack-developer", label: "Full-Stack Developer" },
        { value: "react-developer", label: "React Developer" },
        { value: "node-js-developer", label: "Node.js Developer" },
        { value: "python-developer", label: "Python Developer" },
        { value: "web-developer", label: "Web Developer" },
        { value: "javascript-developer", label: "JavaScript Developer" }
      ]
    },
    {
      label: "Mobile Development",
      options: [
        { value: "mobile-developer", label: "Mobile Developer" },
        { value: "ios-developer", label: "iOS Developer" },
        { value: "android-developer", label: "Android Developer" },
        { value: "react-native-developer", label: "React Native Developer" },
        { value: "flutter-developer", label: "Flutter Developer" },
        { value: "mobile-game-developer", label: "Mobile Game Developer" }
      ]
    },
    {
      label: "DevOps & Cloud",
      options: [
        { value: "devops-engineer", label: "DevOps Engineer" },
        { value: "cloud-architect", label: "Cloud Architect" },
        { value: "site-reliability-engineer", label: "Site Reliability Engineer" },
        { value: "aws-engineer", label: "AWS Engineer" },
        { value: "azure-engineer", label: "Azure Engineer" },
        { value: "kubernetes-engineer", label: "Kubernetes Engineer" },
        { value: "system-administrator", label: "System Administrator" }
      ]
    },
    {
      label: "Data & Analytics",
      options: [
        { value: "data-engineer", label: "Data Engineer" },
        { value: "analytics-engineer", label: "Analytics Engineer" },
        { value: "business-intelligence-developer", label: "BI Developer" },
        { value: "big-data-architect", label: "Big Data Architect" },
        { value: "data-analyst", label: "Data Analyst" },
        { value: "business-analyst", label: "Business Analyst" }
      ]
    },
    {
      label: "Quality Assurance",
      options: [
        { value: "qa-engineer", label: "QA Engineer" },
        { value: "test-engineer", label: "Test Engineer" },
        { value: "qa-automation-engineer", label: "QA Automation Engineer" },
        { value: "security-engineer", label: "Security Engineer" }
      ]
    },
    {
      label: "Design & Creative",
      options: [
        { value: "ui-designer", label: "UI Designer" },
        { value: "ux-designer", label: "UX Designer" },
        { value: "product-designer", label: "Product Designer" },
        { value: "graphic-designer", label: "Graphic Designer" },
        { value: "3d-artist", label: "3D Artist" },
        { value: "animator", label: "Animator" },
        { value: "vfx-artist", label: "VFX Artist" }
      ]
    },
    {
      label: "Management & Leadership",
      options: [
        { value: "product-manager", label: "Product Manager" },
        { value: "project-manager", label: "Project Manager" },
        { value: "team-lead", label: "Team Lead" },
        { value: "engineering-manager", label: "Engineering Manager" },
        { value: "technical-lead", label: "Technical Lead" },
        { value: "scrum-master", label: "Scrum Master" }
      ]
    }
  ]

  return (
    <section className="flex-1 flex items-center justify-center p-6">
      <div className="w-full max-w-2xl mx-auto">
        <div className="bg-bg-secondary rounded-2xl p-8 shadow-2xl border border-border">
          <div className="text-center mb-6">
            <div className="text-6xl text-primary mb-4">
              <i className="fas fa-cloud-upload-alt"></i>
            </div>
            <h2 className="text-2xl font-bold text-text-primary mb-2">
              Analyze Candidate CV
            </h2>
            <p className="text-text-secondary">
              Upload a CV to identify skill gaps and upskilling opportunities
            </p>
          </div>

          {!backendStatus.connected && !backendStatus.loading && (
            <div className="mb-6 p-4 bg-error/10 border border-error/20 rounded-lg flex items-center space-x-3">
              <i className="fas fa-exclamation-triangle text-error"></i>
              <span className="text-error">Backend is not connected. Please check the connection.</span>
            </div>
          )}

          <div 
            className={`relative border-2 border-dashed rounded-xl p-8 text-center transition-all duration-200 cursor-pointer
              ${dragActive 
                ? 'border-primary bg-primary/5' 
                : selectedFile 
                  ? 'border-success bg-success/5' 
                  : 'border-border hover:border-primary/50 hover:bg-bg-tertiary/30'
              }`}
            onDragEnter={handleDrag}
            onDragLeave={handleDrag}
            onDragOver={handleDrag}
            onDrop={handleDrop}
            onClick={onButtonClick}
          >
            <input
              ref={fileInputRef}
              type="file"
              className="hidden"
              accept=".txt,.pdf,.docx"
              onChange={handleChange}
            />
            
            <div className="space-y-3">
              <div className={`text-4xl ${selectedFile ? 'text-success' : 'text-text-muted'}`}>
                <i className={selectedFile ? 'fas fa-check-circle' : 'fas fa-file-alt'}></i>
              </div>
              <div>
                {selectedFile ? (
                  <div>
                    <div className="text-success font-medium">{selectedFile.name}</div>
                    <div className="text-sm text-text-muted">
                      {(selectedFile.size / 1024 / 1024).toFixed(2)} MB
                    </div>
                  </div>
                ) : (
                  <span className="text-text-secondary">
                    Drag & drop CV here or click to browse
                  </span>
                )}
              </div>
            </div>
          </div>

          <div className="mt-6">
            <label className="block text-sm font-medium text-text-primary mb-2">
              Target Role:
            </label>
            <select 
              value={targetRole}
              onChange={(e) => setTargetRole(e.target.value)}
              className="w-full bg-bg-tertiary border border-border rounded-lg px-4 py-3 text-text-primary focus:outline-none focus:ring-2 focus:ring-primary focus:border-transparent"
            >
              {roleOptions.map((group) => (
                <optgroup key={group.label} label={group.label}>
                  {group.options.map((option) => (
                    <option key={option.value} value={option.value}>
                      {option.label}
                    </option>
                  ))}
                </optgroup>
              ))}
            </select>
          </div>

          <div className="mt-8">
            <button
              onClick={() => onStartAnalysis(selectedFile, targetRole)}
              disabled={!selectedFile || !backendStatus.connected || isLoading}
              className="w-full bg-gradient-to-r from-primary to-secondary text-white font-medium py-4 px-6 rounded-lg 
                       disabled:opacity-50 disabled:cursor-not-allowed 
                       hover:opacity-90 transition-all duration-200 
                       flex items-center justify-center space-x-2"
            >
              {isLoading ? (
                <>
                  <i className="fas fa-spinner animate-spin"></i>
                  <span>Starting Analysis...</span>
                </>
              ) : (
                <>
                  <i className="fas fa-brain"></i>
                  <span>Start AI Analysis</span>
                </>
              )}
            </button>
          </div>

          <div className="mt-4 text-center text-sm text-text-muted">
            Supported formats: PDF, DOCX, TXT (Max 10MB)
          </div>
        </div>
      </div>
    </section>
  )
}