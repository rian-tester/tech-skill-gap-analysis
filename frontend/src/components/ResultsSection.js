'use client'

import { useState, useEffect } from 'react'
import { api } from '../library/api'
import { generateAnalysisReport, generateQuickSummary } from '../library/pdfGenerator'

export default function ResultsSection({ analysisData, onNewAnalysis, onBack }) {
  const [activeTab, setActiveTab] = useState('overview')
  const [isGeneratingPdf, setIsGeneratingPdf] = useState(false)
  const [pdfStatus, setPdfStatus] = useState('')

  // Parse analysis data with comprehensive real data
  const parseAnalysisData = () => {
    if (!analysisData) return null

    return {
      overview: {
        matchScore: analysisData.overall_match_score || 0.75,
        strengths: analysisData.summary?.strengths_count || analysisData.strengths?.length || 0,
        gaps: analysisData.summary?.skill_gaps_count || analysisData.skill_gaps?.length || 0,
        timeline: analysisData.readiness_timeline || analysisData.summary?.estimated_timeline || '6-8 months',
        highPriorityGaps: analysisData.summary?.high_priority_gaps || 0,
        learningResources: analysisData.summary?.learning_resources_found || 0,
        marketInsights: analysisData.summary?.market_insights_count || 0
      },
      skillGaps: analysisData.skill_gaps?.map(gap => ({
        skill_name: gap.skill_name,
        current_level: gap.current_level,
        required_level: gap.required_level,
        gap_severity: gap.gap_severity,
        priority: gap.priority,
        estimated_learning_time: gap.estimated_learning_time,
        description: gap.description || `Skill gap in ${gap.skill_name}: needs improvement from ${gap.current_level || 'current level'} to ${gap.required_level || 'required level'}`,
        importance: gap.gap_severity // Map severity to importance for UI
      })) || [],
      strengths: analysisData.strengths?.map(strength => ({
        name: strength.name,
        level: strength.level,
        years_experience: strength.years_experience,
        category: strength.category,
        description: `${strength.name} - ${strength.level} level with ${strength.years_experience || 0} years experience`
      })) || [],
      recommendations: analysisData.learning_recommendations?.map(rec => ({
        skill_name: rec.skill_name,
        title: rec.title,
        provider: rec.provider,
        duration: rec.duration,
        difficulty: rec.difficulty,
        cost: rec.cost,
        rating: rec.rating,
        url: rec.url,
        type: rec.recommendation_type
      })) || [],
      marketInsights: analysisData.market_insights?.map(insight => ({
        skill_name: insight.skill_name,
        demand_level: insight.demand_level,
        average_salary: insight.average_salary,
        growth_trend: insight.growth_trend,
        job_postings_count: insight.job_postings_count,
        geographic_demand: insight.geographic_demand
      })) || [],
      prioritySkills: analysisData.priority_skills || [],
      cvAnalysis: analysisData.cv_analysis || {},
      targetRole: analysisData.target_role || {},
      marketIntelligence: analysisData.market_intelligence || {},
      executionSummary: analysisData.execution_summary || {}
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

  // Frontend PDF generation - no backend required
  const handleGenerateFullReport = async () => {
    setIsGeneratingPdf(true)
    setPdfStatus('Generating full analysis report...')
    
    try {
      // Extract candidate name from CV analysis or use default
      const candidateName = analysisData.cv_analysis?.personal_info?.name || 
                           analysisData.cv_analysis?.personal_info?.full_name ||
                           'Candidate'
      
      // Extract target role or use default  
      const targetRole = analysisData.target_role?.title || 
                        analysisData.job_description?.title ||
                        'Target Position'
      
      const filename = await generateAnalysisReport(analysisData, candidateName, targetRole)
      setPdfStatus(`✅ Report downloaded: ${filename}`)
      
      // Clear status after 3 seconds
      setTimeout(() => setPdfStatus(''), 3000)
    } catch (error) {
      console.error('PDF generation failed:', error)
      setPdfStatus('❌ Failed to generate PDF. Please try again.')
      setTimeout(() => setPdfStatus(''), 3000)
    } finally {
      setIsGeneratingPdf(false)
    }
  }

  const handleGenerateQuickSummary = async () => {
    setIsGeneratingPdf(true)
    setPdfStatus('Generating quick summary...')
    
    try {
      const candidateName = analysisData.cv_analysis?.personal_info?.name || 
                           analysisData.cv_analysis?.personal_info?.full_name ||
                           'Candidate'
      
      const filename = await generateQuickSummary(analysisData, candidateName)
      setPdfStatus(`✅ Summary downloaded: ${filename}`)
      
      setTimeout(() => setPdfStatus(''), 3000)
    } catch (error) {
      console.error('PDF generation failed:', error)
      setPdfStatus('❌ Failed to generate summary. Please try again.')
      setTimeout(() => setPdfStatus(''), 3000)
    } finally {
      setIsGeneratingPdf(false)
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

      {/* Enhanced Analysis Insights */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {/* CV Analysis Summary */}
        <div className="bg-slate-800 rounded-xl p-4 border border-slate-600">
          <div className="flex items-center mb-3">
            <i className="fas fa-file-alt text-blue-500 text-lg mr-2"></i>
            <h4 className="text-lg font-semibold text-white">CV Analysis</h4>
          </div>
          <div className="space-y-2 text-sm">
            <div className="flex justify-between">
              <span className="text-slate-400">Skills Extracted:</span>
              <span className="text-white font-medium">{data.cvAnalysis.skills_extracted || 0}</span>
            </div>
            <div className="text-slate-400">
              {data.cvAnalysis.experience_summary ? 
                data.cvAnalysis.experience_summary.substring(0, 60) + '...' : 
                'Experience summary available'
              }
            </div>
          </div>
        </div>

        {/* Gap Analysis Summary */}
        <div className="bg-slate-800 rounded-xl p-4 border border-slate-600">
          <div className="flex items-center mb-3">
            <i className="fas fa-search text-orange-500 text-lg mr-2"></i>
            <h4 className="text-lg font-semibold text-white">Gap Analysis</h4>
          </div>
          <div className="space-y-2 text-sm">
            <div className="flex justify-between">
              <span className="text-slate-400">High Priority:</span>
              <span className="text-red-400 font-medium">{data.overview.highPriorityGaps || 0}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-slate-400">Learning Resources:</span>
              <span className="text-green-400 font-medium">{data.overview.learningResources || 0}</span>
            </div>
          </div>
        </div>

        {/* Market Intelligence Summary */}
        <div className="bg-slate-800 rounded-xl p-4 border border-slate-600">
          <div className="flex items-center mb-3">
            <i className="fas fa-chart-line text-green-500 text-lg mr-2"></i>
            <h4 className="text-lg font-semibold text-white">Market Intelligence</h4>
          </div>
          <div className="space-y-2 text-sm">
            <div className="flex justify-between">
              <span className="text-slate-400">Job Postings:</span>
              <span className="text-white font-medium">{data.marketIntelligence.job_postings_found || 0}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-slate-400">Market Insights:</span>
              <span className="text-blue-400 font-medium">{data.overview.marketInsights || 0}</span>
            </div>
          </div>
        </div>
      </div>

      {/* Target Role Information */}
      {data.targetRole.title && (
        <div className="bg-slate-800 rounded-xl p-6 border border-slate-600">
          <div className="flex items-center mb-4">
            <i className="fas fa-bullseye text-purple-500 text-xl mr-3"></i>
            <h3 className="text-xl font-semibold text-white">Target Role Details</h3>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <h4 className="text-lg font-medium text-white mb-2">{data.targetRole.title}</h4>
              <p className="text-slate-400 mb-2">{data.targetRole.company} • {data.targetRole.location}</p>
              {data.targetRole.experience_years > 0 && (
                <p className="text-slate-400">Required Experience: {data.targetRole.experience_years} years</p>
              )}
            </div>
            <div>
              {data.targetRole.required_skills?.length > 0 && (
                <div>
                  <h5 className="text-white font-medium mb-2">Required Skills:</h5>
                  <div className="flex flex-wrap gap-1">
                    {data.targetRole.required_skills.slice(0, 5).map((skill, index) => (
                      <span key={index} className="bg-slate-700 text-slate-300 px-2 py-1 rounded text-xs">
                        {skill}
                      </span>
                    ))}
                    {data.targetRole.required_skills.length > 5 && (
                      <span className="text-slate-400 text-xs">+{data.targetRole.required_skills.length - 5} more</span>
                    )}
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>
      )}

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
              <div>
                <h4 className="text-lg font-semibold text-white">{rec.title}</h4>
                <p className="text-primary text-sm">Skill: {rec.skill_name}</p>
              </div>
              <div className="flex items-center space-x-2">
                {rec.rating && (
                  <div className="flex items-center">
                    <i className="fas fa-star text-yellow-500 text-sm mr-1"></i>
                    <span className="text-sm text-slate-400">{rec.rating}</span>
                  </div>
                )}
                <span className={`px-2 py-1 rounded text-xs font-medium ${
                  rec.difficulty === 'advanced' ? 'bg-red-500/20 text-red-400' :
                  rec.difficulty === 'intermediate' ? 'bg-yellow-500/20 text-yellow-400' :
                  'bg-green-500/20 text-green-400'
                }`}>
                  {rec.difficulty || 'Intermediate'}
                </span>
              </div>
            </div>
            
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-4">
              <div>
                <span className="text-slate-400 text-sm">Provider:</span>
                <p className="text-white">{rec.provider || 'Online Platform'}</p>
              </div>
              <div>
                <span className="text-slate-400 text-sm">Duration:</span>
                <p className="text-white">{rec.duration || '4-6 weeks'}</p>
              </div>
              <div>
                <span className="text-slate-400 text-sm">Cost:</span>
                <p className="text-white">{rec.cost || 'Free'}</p>
              </div>
            </div>
            
            <div className="flex items-center justify-between">
              <span className={`px-3 py-1 rounded-full text-sm font-medium ${
                rec.type === 'course' ? 'bg-blue-500/20 text-blue-400' :
                rec.type === 'tutorial' ? 'bg-green-500/20 text-green-400' :
                rec.type === 'certification' ? 'bg-purple-500/20 text-purple-400' :
                'bg-slate-500/20 text-slate-400'
              }`}>
                {rec.type || 'Course'}
              </span>
              
              {rec.url && (
                <a
                  href={rec.url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="bg-primary text-white px-4 py-2 rounded-lg text-sm hover:bg-primary/80 transition-colors"
                >
                  View Resource →
                </a>
              )}
            </div>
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

      {/* Market Summary */}
      {data.marketIntelligence && Object.keys(data.marketIntelligence).length > 0 && (
        <div className="bg-gradient-to-r from-slate-800 to-slate-700 rounded-xl p-6 border border-slate-600">
          <h4 className="text-lg font-semibold text-white mb-4">Market Overview</h4>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="text-center">
              <div className="text-2xl font-bold text-blue-500">
                {data.marketIntelligence.job_postings_found || 0}
              </div>
              <div className="text-slate-400 text-sm">Job Postings Found</div>
            </div>
            <div className="text-center">
              <div className="text-2xl font-bold text-green-500">
                {data.marketIntelligence.salary_insights?.average ? 
                  `$${data.marketIntelligence.salary_insights.average.toLocaleString()}` : 
                  'N/A'
                }
              </div>
              <div className="text-slate-400 text-sm">Average Salary</div>
            </div>
            <div className="text-center">
              <div className="text-2xl font-bold text-purple-500">
                {data.marketIntelligence.market_trends?.length || 0}
              </div>
              <div className="text-slate-400 text-sm">Market Trends</div>
            </div>
          </div>
        </div>
      )}

      {/* Individual Skill Market Insights */}
      {data.marketInsights.length > 0 ? (
        data.marketInsights.map((insight, index) => (
          <div key={index} className="bg-slate-800 rounded-xl p-6 border border-slate-600">
            <div className="flex justify-between items-start mb-4">
              <h4 className="text-lg font-semibold text-white">{insight.skill_name}</h4>
              <span className={`px-3 py-1 rounded-full text-sm font-medium ${
                insight.demand_level === 'high' ? 'bg-green-500/20 text-green-400' :
                insight.demand_level === 'medium' ? 'bg-yellow-500/20 text-yellow-400' :
                'bg-red-500/20 text-red-400'
              }`}>
                {insight.demand_level || 'medium'} demand
              </span>
            </div>
            
            <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-4">
              {insight.average_salary && (
                <div>
                  <span className="text-slate-400 text-sm">Average Salary:</span>
                  <p className="text-green-400 font-medium">${insight.average_salary.toLocaleString()}</p>
                </div>
              )}
              <div>
                <span className="text-slate-400 text-sm">Growth Trend:</span>
                <p className={`font-medium ${
                  insight.growth_trend === 'increasing' ? 'text-green-400' :
                  insight.growth_trend === 'stable' ? 'text-blue-400' :
                  'text-red-400'
                }`}>
                  {insight.growth_trend || 'stable'}
                </p>
              </div>
              {insight.job_postings_count && (
                <div>
                  <span className="text-slate-400 text-sm">Job Postings:</span>
                  <p className="text-blue-400 font-medium">{insight.job_postings_count.toLocaleString()}</p>
                </div>
              )}
              <div>
                <span className="text-slate-400 text-sm">Market Status:</span>
                <p className="text-purple-400 font-medium">Active</p>
              </div>
            </div>

            {insight.geographic_demand && (
              <div>
                <h5 className="text-white font-medium text-sm mb-2">Additional Skills:</h5>
                <div className="text-slate-400 text-sm">
                  {typeof insight.geographic_demand === 'object' && insight.geographic_demand !== null ? 
                    Object.entries(insight.geographic_demand).map(([key, value]) => (
                      <span key={key} className="inline-block mr-2 mb-1 px-2 py-1 bg-slate-700 rounded text-xs">
                        {key}
                      </span>
                    )) :
                    <span>{String(insight.geographic_demand)}</span>
                  }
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
        
        <div className="flex flex-col sm:flex-row space-y-2 sm:space-y-0 sm:space-x-3">
          {/* Status message */}
          {pdfStatus && (
            <div className="text-sm text-slate-300 flex items-center">
              <span>{pdfStatus}</span>
            </div>
          )}
          
          {/* PDF Download Buttons */}
          <button
            onClick={handleGenerateFullReport}
            disabled={isGeneratingPdf}
            className="bg-gradient-to-r from-primary to-secondary text-white font-medium py-3 px-6 rounded-lg hover:opacity-90 transition-opacity disabled:opacity-50 flex items-center space-x-2"
          >
            <i className={`fas ${isGeneratingPdf ? 'fa-spinner fa-spin' : 'fa-file-pdf'}`}></i>
            <span>{isGeneratingPdf ? 'Generating...' : 'Full Report PDF'}</span>
          </button>
          
          <button
            onClick={handleGenerateQuickSummary}
            disabled={isGeneratingPdf}
            className="bg-purple-600 text-white font-medium py-3 px-6 rounded-lg hover:bg-purple-700 transition-colors disabled:opacity-50 flex items-center space-x-2"
          >
            <i className={`fas ${isGeneratingPdf ? 'fa-spinner fa-spin' : 'fa-file-alt'}`}></i>
            <span>{isGeneratingPdf ? 'Generating...' : 'Quick Summary'}</span>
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

      {/* Report Download Link removed: PDF is now generated and downloaded in frontend */}
    </div>
  )
}