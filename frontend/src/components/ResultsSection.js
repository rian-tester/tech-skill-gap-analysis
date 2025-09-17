'use client'

import { useState, useEffect } from 'react'
import { api } from '../library/api'

export default function ResultsSection({ analysisData, onNewAnalysis, onBack }) {
  const [activeTab, setActiveTab] = useState('overview')
  const [reportGenerating, setReportGenerating] = useState(false)
  const [reportUrl, setReportUrl] = useState(null)

  // Parse analysis data with fallbacks
  const parseAnalysisData = () => {
    if (!analysisData) return null

    return {
      overview: {
        matchScore: analysisData.overall_match_score || 0.75,
        strengths: analysisData.strengths?.length || 8,
        gaps: analysisData.skill_gaps?.length || 3,
        timeline: analysisData.readiness_timeline || '6-12 months'
      },
      skillGaps: analysisData.skill_gaps || [],
      strengths: analysisData.strengths || [],
      recommendations: analysisData.learning_recommendations || [],
      marketInsights: analysisData.market_insights || [],
      prioritySkills: analysisData.priority_skills || []
    }
  }

  const data = parseAnalysisData()

  const formatMatchScore = (score) => {
    return Math.round((score || 0) * 100)
  }

  const getScoreColor = (score) => {
    const percentage = score * 100
    if (percentage >= 80) return 'text-green-500'
    if (percentage >= 60) return 'text-yellow-500'
    return 'text-orange-500'
  }

  const handleGenerateReport = async () => {
    if (!analysisData?.analysis_id) return

    setReportGenerating(true)
    try {
      const reportData = await api.generateReport({
        analysis_id: analysisData.analysis_id,
        report_format: 'pdf',
        include_charts: true,
        include_recommendations: true
      })
      setReportUrl(reportData.download_url)
    } catch (error) {
      console.error('Report generation failed:', error)
      alert('Failed to generate report. Please try again.')
    } finally {
      setReportGenerating(false)
    }
  }

  const renderOverviewTab = () => (
    <div className="space-y-6">
      {/* Executive Summary */}
      <div className="bg-gradient-to-r from-slate-800 to-slate-700 rounded-xl p-6 border border-slate-600">
        <div className="flex items-center mb-4">
          <i className="fas fa-chart-pie text-primary text-xl mr-3"></i>
          <h3 className="text-xl font-semibold text-white">Executive Summary</h3>
        </div>
        
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div className="text-center">
            <div className={`text-3xl font-bold ${getScoreColor(data.overview.matchScore)}`}>
              {formatMatchScore(data.overview.matchScore)}%
            </div>
            <div className="text-slate-400 text-sm mt-1">Skill Match</div>
          </div>
          <div className="text-center">
            <div className="text-3xl font-bold text-primary">
              {data.overview.strengths}
            </div>
            <div className="text-slate-400 text-sm mt-1">Key Strengths</div>
          </div>
          <div className="text-center">
            <div className="text-3xl font-bold text-warning">
              {data.overview.gaps}
            </div>
            <div className="text-slate-400 text-sm mt-1">Skill Gaps</div>
          </div>
          <div className="text-center">
            <div className="text-3xl font-bold text-secondary">
              {data.overview.timeline}
            </div>
            <div className="text-slate-400 text-sm mt-1">Timeline</div>
          </div>
        </div>
      </div>

      {/* Priority Skills */}
      {data.prioritySkills.length > 0 && (
        <div className="bg-slate-800 rounded-xl p-6 border border-slate-600">
          <div className="flex items-center mb-4">
            <i className="fas fa-star text-yellow-500 text-xl mr-3"></i>
            <h3 className="text-xl font-semibold text-white">Priority Skills to Develop</h3>
          </div>
          <div className="flex flex-wrap gap-2">
            {data.prioritySkills.map((skill, index) => (
              <span
                key={index}
                className="bg-gradient-to-r from-primary to-secondary text-white px-3 py-1 rounded-full text-sm font-medium"
              >
                {skill}
              </span>
            ))}
          </div>
        </div>
      )}
    </div>
  )

  const renderSkillGapsTab = () => (
    <div className="space-y-4">
      <div className="flex items-center mb-6">
        <i className="fas fa-exclamation-triangle text-warning text-xl mr-3"></i>
        <h3 className="text-xl font-semibold text-white">Skill Gap Analysis</h3>
      </div>

      {data.skillGaps.length > 0 ? (
        data.skillGaps.map((gap, index) => (
          <div key={index} className="bg-slate-800 rounded-xl p-6 border border-slate-600">
            <div className="flex justify-between items-start mb-3">
              <h4 className="text-lg font-semibold text-white">{gap.skill_name || gap.name}</h4>
              <span className={`px-3 py-1 rounded-full text-sm font-medium ${
                gap.importance === 'high' ? 'bg-red-500/20 text-red-400' :
                gap.importance === 'medium' ? 'bg-yellow-500/20 text-yellow-400' :
                'bg-blue-500/20 text-blue-400'
              }`}>
                {gap.importance || 'Medium'} Priority
              </span>
            </div>
            <p className="text-slate-400 mb-4">{gap.description || 'No description available'}</p>
            
            {gap.current_level && gap.required_level && (
              <div className="flex items-center space-x-4">
                <div className="flex-1">
                  <div className="flex justify-between text-sm mb-2">
                    <span className="text-slate-400">Current: {gap.current_level}</span>
                    <span className="text-slate-400">Required: {gap.required_level}</span>
                  </div>
                  <div className="w-full bg-slate-700 rounded-full h-2">
                    <div 
                      className="bg-gradient-to-r from-primary to-secondary h-2 rounded-full"
                      style={{ width: `${(gap.proficiency_gap || 0.3) * 100}%` }}
                    ></div>
                  </div>
                </div>
              </div>
            )}
          </div>
        ))
      ) : (
        <div className="text-center py-8">
          <i className="fas fa-check-circle text-green-500 text-4xl mb-4"></i>
          <p className="text-slate-400">No significant skill gaps identified!</p>
        </div>
      )}
    </div>
  )

  const renderRecommendationsTab = () => (
    <div className="space-y-4">
      <div className="flex items-center mb-6">
        <i className="fas fa-graduation-cap text-primary text-xl mr-3"></i>
        <h3 className="text-xl font-semibold text-white">Learning Recommendations</h3>
      </div>

      {data.recommendations.length > 0 ? (
        data.recommendations.map((rec, index) => (
          <div key={index} className="bg-slate-800 rounded-xl p-6 border border-slate-600">
            <div className="flex justify-between items-start mb-3">
              <h4 className="text-lg font-semibold text-white">{rec.skill_name || rec.title}</h4>
              <div className="flex items-center space-x-2">
                <span className="text-sm text-slate-400">{rec.estimated_duration || '4-6 weeks'}</span>
                <span className={`px-2 py-1 rounded text-xs font-medium ${
                  rec.priority === 'high' ? 'bg-red-500/20 text-red-400' :
                  rec.priority === 'medium' ? 'bg-yellow-500/20 text-yellow-400' :
                  'bg-green-500/20 text-green-400'
                }`}>
                  {rec.priority || 'Medium'}
                </span>
              </div>
            </div>
            
            <p className="text-slate-400 mb-4">{rec.description || rec.learning_path}</p>
            
            {rec.resources && rec.resources.length > 0 && (
              <div className="space-y-2">
                <h5 className="font-medium text-white text-sm">Recommended Resources:</h5>
                <div className="flex flex-wrap gap-2">
                  {rec.resources.map((resource, ridx) => (
                    <a
                      key={ridx}
                      href={resource.url || '#'}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="bg-primary/20 text-primary px-3 py-1 rounded-full text-sm hover:bg-primary/30 transition-colors"
                    >
                      {resource.title || resource.name || resource}
                    </a>
                  ))}
                </div>
              </div>
            )}
          </div>
        ))
      ) : (
        <div className="text-center py-8">
          <i className="fas fa-lightbulb text-yellow-500 text-4xl mb-4"></i>
          <p className="text-slate-400">No specific recommendations available</p>
        </div>
      )}
    </div>
  )

  const renderMarketInsightsTab = () => (
    <div className="space-y-6">
      <div className="flex items-center mb-6">
        <i className="fas fa-trending-up text-secondary text-xl mr-3"></i>
        <h3 className="text-xl font-semibold text-white">Market Intelligence</h3>
      </div>

      {data.marketInsights.length > 0 ? (
        data.marketInsights.map((insight, index) => (
          <div key={index} className="bg-slate-800 rounded-xl p-6 border border-slate-600">
            <h4 className="text-lg font-semibold text-white mb-3">{insight.title || 'Market Insight'}</h4>
            <p className="text-slate-400 mb-4">{insight.description || insight.content}</p>
            
            {insight.salary_range && (
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mt-4">
                <div className="text-center">
                  <div className="text-xl font-bold text-green-500">
                    ${insight.salary_range.min?.toLocaleString() || '0'}
                  </div>
                  <div className="text-slate-400 text-sm">Minimum</div>
                </div>
                <div className="text-center">
                  <div className="text-xl font-bold text-primary">
                    ${insight.salary_range.median?.toLocaleString() || '0'}
                  </div>
                  <div className="text-slate-400 text-sm">Median</div>
                </div>
                <div className="text-center">
                  <div className="text-xl font-bold text-secondary">
                    ${insight.salary_range.max?.toLocaleString() || '0'}
                  </div>
                  <div className="text-slate-400 text-sm">Maximum</div>
                </div>
              </div>
            )}
          </div>
        ))
      ) : (
        <div className="bg-slate-800 rounded-xl p-6 border border-slate-600">
          <div className="text-center py-8">
            <i className="fas fa-chart-line text-secondary text-4xl mb-4"></i>
            <p className="text-slate-400 mb-4">Market insights are being processed</p>
            <p className="text-slate-500 text-sm">Check back in a few minutes for updated market data</p>
          </div>
        </div>
      )}
    </div>
  )

  if (!data) {
    return (
      <div className="flex-1 flex items-center justify-center">
        <div className="text-center">
          <i className="fas fa-exclamation-triangle text-warning text-4xl mb-4"></i>
          <h2 className="text-2xl font-bold text-white mb-2">No Analysis Data</h2>
          <p className="text-slate-400 mb-6">Please complete an analysis first</p>
          <button
            onClick={onNewAnalysis}
            className="bg-gradient-to-r from-primary to-secondary text-white font-medium py-3 px-6 rounded-lg hover:opacity-90 transition-opacity"
          >
            Start New Analysis
          </button>
        </div>
      </div>
    )
  }

  return (
    <div className="flex-1 p-6 max-w-7xl mx-auto">
      {/* Header */}
      <div className="flex flex-col md:flex-row justify-between items-start md:items-center mb-8">
        <div className="flex items-center mb-4 md:mb-0">
          <button
            onClick={onBack}
            className="mr-4 p-2 text-slate-400 hover:text-white transition-colors"
          >
            <i className="fas fa-arrow-left text-xl"></i>
          </button>
          <div>
            <h1 className="text-3xl font-bold text-white">Analysis Results</h1>
            <p className="text-slate-400 mt-1">
              Comprehensive skill gap analysis completed
            </p>
          </div>
        </div>
        
        <div className="flex space-x-3">
          <button
            onClick={handleGenerateReport}
            disabled={reportGenerating}
            className="bg-gradient-to-r from-primary to-secondary text-white font-medium py-3 px-6 rounded-lg hover:opacity-90 transition-opacity disabled:opacity-50 flex items-center space-x-2"
          >
            <i className={`fas ${reportGenerating ? 'fa-spinner fa-spin' : 'fa-download'}`}></i>
            <span>{reportGenerating ? 'Generating...' : 'Download Report'}</span>
          </button>
          
          <button
            onClick={onNewAnalysis}
            className="bg-slate-700 text-white font-medium py-3 px-6 rounded-lg hover:bg-slate-600 transition-colors flex items-center space-x-2"
          >
            <i className="fas fa-plus"></i>
            <span>New Analysis</span>
          </button>
        </div>
      </div>

      {/* Tab Navigation */}
      <div className="border-b border-slate-600 mb-6">
        <nav className="flex space-x-8">
          {[
            { id: 'overview', label: 'Overview', icon: 'fa-chart-pie' },
            { id: 'gaps', label: 'Skill Gaps', icon: 'fa-exclamation-triangle' },
            { id: 'recommendations', label: 'Recommendations', icon: 'fa-graduation-cap' },
            { id: 'market', label: 'Market Insights', icon: 'fa-trending-up' }
          ].map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`flex items-center space-x-2 py-4 px-2 border-b-2 font-medium text-sm transition-colors ${
                activeTab === tab.id
                  ? 'border-primary text-primary'
                  : 'border-transparent text-slate-400 hover:text-white hover:border-slate-400'
              }`}
            >
              <i className={`fas ${tab.icon}`}></i>
              <span>{tab.label}</span>
            </button>
          ))}
        </nav>
      </div>

      {/* Tab Content */}
      <div className="min-h-96">
        {activeTab === 'overview' && renderOverviewTab()}
        {activeTab === 'gaps' && renderSkillGapsTab()}
        {activeTab === 'recommendations' && renderRecommendationsTab()}
        {activeTab === 'market' && renderMarketInsightsTab()}
      </div>

      {/* Report Download Link */}
      {reportUrl && (
        <div className="mt-6 p-4 bg-green-500/20 border border-green-500/30 rounded-lg">
          <div className="flex items-center space-x-3">
            <i className="fas fa-check-circle text-green-500"></i>
            <span className="text-green-400">Report generated successfully!</span>
            <a
              href={reportUrl}
              download
              className="text-green-400 hover:text-green-300 underline"
            >
              Download Now
            </a>
          </div>
        </div>
      )}
    </div>
  )
}