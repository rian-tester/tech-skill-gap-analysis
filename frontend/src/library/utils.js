/**
 * Utility functions for the AI Skill Gap Analyst frontend
 */

/**
 * Combine CSS classes conditionally
 */
export function cn(...classes) {
  return classes.filter(Boolean).join(' ')
}

/**
 * Format file size in human readable format
 */
export function formatFileSize(bytes) {
  if (bytes === 0) return '0 Bytes'
  
  const k = 1024
  const sizes = ['Bytes', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  
  return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
}

/**
 * Validate file type for CV upload
 */
export function validateFileType(file) {
  const allowedTypes = [
    'application/pdf',
    'application/msword',
    'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
    'text/plain'
  ]
  
  const allowedExtensions = ['.pdf', '.doc', '.docx', '.txt']
  const fileExtension = file.name.toLowerCase().substring(file.name.lastIndexOf('.'))
  
  return {
    isValid: allowedTypes.includes(file.type) || allowedExtensions.includes(fileExtension),
    allowedTypes: allowedExtensions
  }
}

/**
 * Debounce function
 */
export function debounce(func, wait) {
  let timeout
  return function executedFunction(...args) {
    const later = () => {
      clearTimeout(timeout)
      func(...args)
    }
    clearTimeout(timeout)
    timeout = setTimeout(later, wait)
  }
}

/**
 * Generate unique ID
 */
export function generateId() {
  return Date.now().toString(36) + Math.random().toString(36).substr(2)
}

/**
 * Sleep/delay function
 */
export function sleep(ms) {
  return new Promise(resolve => setTimeout(resolve, ms))
}

/**
 * Format timestamp to readable string
 */
export function formatTimestamp(timestamp) {
  try {
    const date = new Date(timestamp)
    return date.toLocaleString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    })
  } catch {
    return 'Invalid date'
  }
}

/**
 * Calculate percentage with proper rounding
 */
export function calculatePercentage(value, total, decimals = 0) {
  if (total === 0) return 0
  return Number(((value / total) * 100).toFixed(decimals))
}

/**
 * Extract skill level color for UI
 */
export function getSkillLevelColor(level) {
  const colors = {
    beginner: 'text-yellow-400',
    intermediate: 'text-blue-400', 
    advanced: 'text-green-400',
    expert: 'text-purple-400'
  }
  return colors[level?.toLowerCase()] || 'text-gray-400'
}

/**
 * Format skill level for display
 */
export function formatSkillLevel(level) {
  if (!level) return 'Unknown'
  return level.charAt(0).toUpperCase() + level.slice(1).toLowerCase()
}

/**
 * Safe JSON parse with fallback
 */
export function safeJSONParse(str, fallback = null) {
  try {
    return JSON.parse(str)
  } catch {
    return fallback
  }
}
