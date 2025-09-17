/**
 * API Client for AI Skill Gap Analyst Backend
 * Handles all HTTP requests to the FastAPI backend
 */

// API Configuration
const API_CONFIG = {
  BASE_URL: process.env.NEXT_PUBLIC_API_URL || 'http://127.0.0.1:8000',
  TIMEOUT: 30000, // 30 seconds
  VERSION: 'v1'
}

// API Endpoints
const ENDPOINTS = {
  // Health & Status
  ROOT: '/',
  HEALTH: '/api/v1/health/',
  
  // CV Analysis
  CV_UPLOAD: '/api/v1/analysis/cv/upload',
  CV_GET: (id) => `/api/v1/analysis/cv/${id}`,
  
  // Gap Analysis
  GAP_ANALYSIS: '/api/v1/analysis/gap-analysis',
  GAP_GET: (id) => `/api/v1/analysis/gap-analysis/${id}`,
  
  // Market Intelligence
  MARKET_INTELLIGENCE: '/api/v1/analysis/market-intelligence',
  
  // Report Generation
  GENERATE_REPORT: '/api/v1/reports/generate',
  
  // Full System Test
  FULL_TEST: '/api/v1/analysis/fulltest'
}

/**
 * Custom API Error class
 */
class APIError extends Error {
  constructor(message, status, details = null) {
    super(message)
    this.name = 'APIError'
    this.status = status
    this.details = details
  }
}

/**
 * HTTP Client with error handling and request/response interceptors
 */
class APIClient {
  constructor() {
    this.baseURL = API_CONFIG.BASE_URL
    this.timeout = API_CONFIG.TIMEOUT
  }

  /**
   * Generic request method
   */
  async request(endpoint, options = {}) {
    const url = `${this.baseURL}${endpoint}`
    
    const config = {
      method: 'GET',
      headers: {
        'Content-Type': 'application/json',
        ...options.headers
      },
      ...options
    }

    // Add timeout using AbortController
    const controller = new AbortController()
    const timeoutId = setTimeout(() => controller.abort(), this.timeout)
    config.signal = controller.signal

    try {
      console.log(`🚀 API Request: ${config.method} ${url}`)
      
      const response = await fetch(url, config)
      clearTimeout(timeoutId)

      // Handle non-JSON responses (like file downloads)
      const contentType = response.headers.get('content-type')
      
      if (!response.ok) {
        let errorData = {}
        try {
          errorData = contentType?.includes('application/json') 
            ? await response.json() 
            : { message: await response.text() }
        } catch {
          errorData = { message: 'Unknown error occurred' }
        }
        
        throw new APIError(
          errorData.message || `HTTP ${response.status}`,
          response.status,
          errorData
        )
      }

      // Return response based on content type
      if (contentType?.includes('application/json')) {
        const data = await response.json()
        console.log(`✅ API Response: ${config.method} ${url}`, data)
        return data
      } else {
        // For file downloads or other content types
        return response
      }

    } catch (error) {
      clearTimeout(timeoutId)
      
      if (error.name === 'AbortError') {
        throw new APIError('Request timeout', 408)
      }
      
      if (error instanceof APIError) {
        throw error
      }
      
      // Network or other errors
      console.error(`❌ API Error: ${config.method} ${url}`, error)
      throw new APIError(
        error.message || 'Network error occurred',
        0,
        { originalError: error }
      )
    }
  }

  // HTTP Methods
  async get(endpoint, params = {}) {
    const queryString = new URLSearchParams(params).toString()
    const url = queryString ? `${endpoint}?${queryString}` : endpoint
    return this.request(url, { method: 'GET' })
  }

  async post(endpoint, data, options = {}) {
    return this.request(endpoint, {
      method: 'POST',
      body: data instanceof FormData ? data : JSON.stringify(data),
      headers: data instanceof FormData ? {} : { 'Content-Type': 'application/json' },
      ...options
    })
  }

  async put(endpoint, data) {
    return this.request(endpoint, {
      method: 'PUT',
      body: JSON.stringify(data)
    })
  }

  async delete(endpoint) {
    return this.request(endpoint, { method: 'DELETE' })
  }
}

// Create API client instance
const apiClient = new APIClient()

/**
 * API Service Methods
 */
export const api = {
  // Health & Status
  async getRoot() {
    return apiClient.get(ENDPOINTS.ROOT)
  },

  async getHealth() {
    return apiClient.get(ENDPOINTS.HEALTH)
  },

  // CV Analysis
  async uploadCV(file, analysisConfig = {}) {
    const formData = new FormData()
    formData.append('file', file)
    
    // Add analysis configuration
    if (analysisConfig.analysis_type) {
      formData.append('analysis_type', analysisConfig.analysis_type)
    }
    if (analysisConfig.include_recommendations !== undefined) {
      formData.append('include_recommendations', analysisConfig.include_recommendations)
    }

    return apiClient.post(ENDPOINTS.CV_UPLOAD, formData)
  },

  async getCVAnalysis(analysisId) {
    return apiClient.get(ENDPOINTS.CV_GET(analysisId))
  },

  // Gap Analysis
  async performGapAnalysis(requestData) {
    return apiClient.post(ENDPOINTS.GAP_ANALYSIS, requestData)
  },

  async getGapAnalysis(analysisId) {
    return apiClient.get(ENDPOINTS.GAP_GET(analysisId))
  },

  // Market Intelligence
  async getMarketIntelligence(requestData) {
    return apiClient.post(ENDPOINTS.MARKET_INTELLIGENCE, requestData)
  },

  // Report Generation
  async generateReport(requestData) {
    return apiClient.post(ENDPOINTS.GENERATE_REPORT, requestData)
  },

  // Full System Test
  async runFullTest(formData) {
    return apiClient.post(ENDPOINTS.FULL_TEST, formData)
  },

  // Utility methods
  async testConnection() {
    try {
      const result = await this.getHealth()
      return { success: true, data: result }
    } catch (error) {
      return { success: false, error: error.message }
    }
  }
}

// Export error class for component usage
export { APIError }

// Export configuration for debugging
export { API_CONFIG, ENDPOINTS }
