'use client'

import { useState } from 'react'

export default function SettingsModal({ showSettings, onClose }) {
  const [confidenceThreshold, setConfidenceThreshold] = useState(75)

  if (!showSettings) return null

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center">
      <div className="absolute inset-0 bg-black/50 backdrop-blur-sm" onClick={onClose}></div>
      <div className="relative bg-bg-secondary rounded-2xl p-6 w-full max-w-md mx-4 border border-border shadow-2xl">
        <div className="flex items-center justify-between mb-6">
          <h3 className="text-xl font-bold text-text-primary">Analysis Settings</h3>
          <button
            onClick={onClose}
            className="p-2 rounded-lg bg-bg-tertiary hover:bg-bg-tertiary/80 text-text-secondary hover:text-text-primary transition-all duration-200"
          >
            <i className="fas fa-times"></i>
          </button>
        </div>

        <div className="space-y-6">
          <div>
            <label className="block text-sm font-medium text-text-primary mb-2">
              Confidence Threshold: {confidenceThreshold}%
            </label>
            <div className="flex items-center space-x-3">
              <span className="text-sm text-text-muted">0%</span>
              <input
                type="range"
                min="0"
                max="100"
                value={confidenceThreshold}
                onChange={(e) => setConfidenceThreshold(e.target.value)}
                className="flex-1 h-2 bg-bg-tertiary rounded-lg appearance-none cursor-pointer"
              />
              <span className="text-sm text-text-muted">100%</span>
            </div>
            <p className="text-sm text-text-muted mt-2">
              Minimum confidence level for skill extraction
            </p>
          </div>

          <div>
            <h4 className="text-sm font-medium text-text-primary mb-3">Analysis Features</h4>
            <div className="space-y-3">
              <label className="flex items-center space-x-3">
                <input type="checkbox" defaultChecked className="rounded border-border" />
                <span className="text-sm text-text-secondary">Enhanced skill analysis</span>
              </label>
              <label className="flex items-center space-x-3">
                <input type="checkbox" defaultChecked className="rounded border-border" />
                <span className="text-sm text-text-secondary">Market intelligence</span>
              </label>
              <label className="flex items-center space-x-3">
                <input type="checkbox" defaultChecked className="rounded border-border" />
                <span className="text-sm text-text-secondary">Learning recommendations</span>
              </label>
            </div>
          </div>
        </div>

        <div className="mt-8 flex space-x-3">
          <button
            onClick={onClose}
            className="flex-1 bg-bg-tertiary hover:bg-bg-tertiary/80 text-text-primary font-medium py-3 px-4 rounded-lg transition-all duration-200"
          >
            Cancel
          </button>
          <button
            onClick={onClose}
            className="flex-1 bg-gradient-to-r from-primary to-secondary text-white font-medium py-3 px-4 rounded-lg hover:opacity-90 transition-all duration-200"
          >
            Save Settings
          </button>
        </div>
      </div>
    </div>
  )
}