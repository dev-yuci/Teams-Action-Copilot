'use client'

import { useState } from 'react'
import { motion } from 'framer-motion'
import { 
  ChartBarIcon,
  DocumentArrowDownIcon,
  UserIcon,
  CalendarIcon,
  ExclamationTriangleIcon,
  CheckCircleIcon,
  ClockIcon,
  SparklesIcon,
  FunnelIcon,
  ArrowsUpDownIcon,
  InformationCircleIcon,
  EyeIcon,
  StarIcon,
  AdjustmentsHorizontalIcon
} from '@heroicons/react/24/outline'
import ExportModal from './ExportModal'
import AdvancedAnalytics from './AdvancedAnalytics'

interface AnalysisResultsProps {
  results: {
    success: boolean
    summary: {
      total_decisions: number
      total_actions: number
      flagged_actions: number
      unique_assignees: number
      high_priority_actions: number
      transcript_lines: number
    }
    decisions: any[]
    actions: any[]
    flagged_actions: any[]
    analytics?: {
      confidence_scores: {
        actions: number
        decisions: number
      }
      language_detection: {
        turkish_content: number
        english_content: number
      }
      quality_metrics: {
        success_rate: number
        items_per_line: number
        items_with_timestamps: number
        items_with_speakers: number
        average_line_length: number
      }
    }
    advanced_analytics?: {
      meeting_efficiency: any
      sentiment_analysis: any
      team_performance: any
    }
    processing_info: {
      pii_redacted: boolean
      ml_model_used: boolean
      timestamp: string
      cache_key?: string
    }
  }
}

export default function AnalysisResults({ results }: AnalysisResultsProps) {
  const [activeTab, setActiveTab] = useState<'overview' | 'actions' | 'decisions' | 'flagged' | 'advanced'>('overview')
  const [sortBy, setSortBy] = useState<'timestamp' | 'priority' | 'confidence'>('timestamp')
  const [filterPriority, setFilterPriority] = useState<'all' | 'high' | 'medium' | 'low'>('all')
  const [showDetails, setShowDetails] = useState(false)
  const [showExportModal, setShowExportModal] = useState(false)

  const handleExport = async (format: 'docx' | 'csv', exportOptions?: any) => {
    try {
      const requestData = {
        analysis_data: results,
        export_options: exportOptions || {}
      }
      
      const response = await fetch(`http://localhost:8000/api/export/${format}`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(requestData),
      })

      if (response.ok) {
        const blob = await response.blob()
        const url = window.URL.createObjectURL(blob)
        const a = document.createElement('a')
        a.href = url
        
        // Get filename from response headers or use default
        const contentDisposition = response.headers.get('content-disposition')
        let filename = `meeting_analysis.${format}`
        if (contentDisposition) {
          const filenameMatch = contentDisposition.match(/filename="?(.+)"?/)
          if (filenameMatch) {
            filename = filenameMatch[1]
          }
        }
        
        a.download = filename
        document.body.appendChild(a)
        a.click()
        document.body.removeChild(a)
        window.URL.revokeObjectURL(url)
      }
    } catch (error) {
      console.error('Export failed:', error)
    }
  }

  const getPriorityColor = (priority: string) => {
    switch (priority?.toLowerCase()) {
      case 'high': return 'bg-red-100 text-red-800 border-red-200'
      case 'medium': return 'bg-yellow-100 text-yellow-800 border-yellow-200'
      case 'low': return 'bg-green-100 text-green-800 border-green-200'
      default: return 'bg-gray-100 text-gray-800 border-gray-200'
    }
  }

  const getConfidenceColor = (confidence: number) => {
    if (confidence >= 0.8) return 'text-green-600'
    if (confidence >= 0.6) return 'text-yellow-600'
    return 'text-red-600'
  }

  const sortItems = (items: any[], sortBy: string) => {
    return [...items].sort((a, b) => {
      switch (sortBy) {
        case 'priority':
          const priorityOrder = { 'High': 3, 'Medium': 2, 'Low': 1 }
          return (priorityOrder[b.priority as keyof typeof priorityOrder] || 0) - (priorityOrder[a.priority as keyof typeof priorityOrder] || 0)
        case 'confidence':
          return (b.confidence || 0) - (a.confidence || 0)
        case 'timestamp':
        default:
          const getTime = (item: any) => {
            if (!item.ts) return 9999
            const parts = item.ts.split(':')
            return parseInt(parts[0]) * 60 + parseInt(parts[1] || '0')
          }
          return getTime(a) - getTime(b)
      }
    })
  }

  const filterItems = (items: any[], priority: string) => {
    if (priority === 'all') return items
    return items.filter(item => item.priority?.toLowerCase() === priority)
  }

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.6 }}
      className="space-y-8"
    >
      {/* Header */}
      <div className="text-center">
        <motion.div
          initial={{ scale: 0 }}
          animate={{ scale: 1 }}
          transition={{ duration: 0.5, type: "spring" }}
          className="inline-flex items-center space-x-2 bg-green-100 text-green-800 px-4 py-2 rounded-full mb-4"
        >
          <CheckCircleIcon className="h-5 w-5" />
          <span className="font-semibold">Analysis Complete!</span>
        </motion.div>
        <h2 className="text-3xl font-bold text-gray-900">Meeting Analysis Results</h2>
        <p className="text-gray-600 mt-2">
          Processed {results.summary.transcript_lines} transcript lines • 
          {results.processing_info.ml_model_used ? ' 🤖 AI Enhanced' : ' 📋 Rule-based'} • 
          {new Date(results.processing_info.timestamp).toLocaleString()}
        </p>
        <div className="flex justify-center space-x-4 mt-3 text-sm">
          <span className="bg-blue-50 text-blue-700 px-3 py-1 rounded-full">
            📊 {((results.summary.total_actions + results.summary.total_decisions) / results.summary.transcript_lines * 100).toFixed(1)}% extraction rate
          </span>
          <span className="bg-green-50 text-green-700 px-3 py-1 rounded-full">
            ⚡ {results.summary.flagged_actions === 0 ? 'Perfect Quality' : `${results.summary.flagged_actions} flagged`}
          </span>
        </div>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
          className="bg-white rounded-xl p-6 border border-gray-200 shadow-sm"
        >
          <div className="flex items-center justify-between">
            <div>
              <p className="text-2xl font-bold text-blue-600">{results.summary.total_actions}</p>
              <p className="text-sm text-gray-600">Action Items</p>
            </div>
            <div className="bg-blue-100 p-2 rounded-lg">
              <CheckCircleIcon className="h-6 w-6 text-blue-600" />
            </div>
          </div>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2 }}
          className="bg-white rounded-xl p-6 border border-gray-200 shadow-sm"
        >
          <div className="flex items-center justify-between">
            <div>
              <p className="text-2xl font-bold text-indigo-600">{results.summary.total_decisions}</p>
              <p className="text-sm text-gray-600">Decisions</p>
            </div>
            <div className="bg-indigo-100 p-2 rounded-lg">
              <SparklesIcon className="h-6 w-6 text-indigo-600" />
            </div>
          </div>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.3 }}
          className="bg-white rounded-xl p-6 border border-gray-200 shadow-sm"
        >
          <div className="flex items-center justify-between">
            <div>
              <p className="text-2xl font-bold text-green-600">{results.summary.unique_assignees}</p>
              <p className="text-sm text-gray-600">Assignees</p>
            </div>
            <div className="bg-green-100 p-2 rounded-lg">
              <UserIcon className="h-6 w-6 text-green-600" />
            </div>
          </div>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.4 }}
          className="bg-white rounded-xl p-6 border border-gray-200 shadow-sm"
        >
          <div className="flex items-center justify-between">
            <div>
              <p className="text-2xl font-bold text-red-600">{results.summary.high_priority_actions}</p>
              <p className="text-sm text-gray-600">High Priority</p>
            </div>
            <div className="bg-red-100 p-2 rounded-lg">
              <ExclamationTriangleIcon className="h-6 w-6 text-red-600" />
            </div>
          </div>
        </motion.div>
      </div>

      {/* Export Buttons */}
      <div className="flex flex-wrap gap-4 justify-center">
        <motion.button
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
          onClick={() => setShowExportModal(true)}
          className="flex items-center space-x-2 bg-gradient-to-r from-blue-600 to-indigo-600 text-white px-6 py-3 rounded-xl font-medium hover:from-blue-700 hover:to-indigo-700 transition-all shadow-lg"
        >
          <AdjustmentsHorizontalIcon className="h-5 w-5" />
          <span>📊 Advanced Export</span>
        </motion.button>
        
        <motion.button
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
          onClick={() => handleExport('docx')}
          className="flex items-center space-x-2 bg-blue-600 text-white px-6 py-3 rounded-xl font-medium hover:bg-blue-700 transition-colors"
        >
          <DocumentArrowDownIcon className="h-5 w-5" />
          <span>Quick DOCX</span>
        </motion.button>
        
        <motion.button
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
          onClick={() => handleExport('csv')}
          className="flex items-center space-x-2 bg-green-600 text-white px-6 py-3 rounded-xl font-medium hover:bg-green-700 transition-colors"
        >
          <ChartBarIcon className="h-5 w-5" />
          <span>Quick CSV</span>
        </motion.button>
      </div>

      {/* Tabs */}
      <div className="bg-white rounded-2xl border border-gray-200 overflow-hidden">
        <div className="border-b border-gray-200">
          <nav className="flex space-x-8 px-6">
            {[
              { id: 'overview', label: 'Overview', count: null },
              { id: 'actions', label: 'Action Items', count: results.summary.total_actions },
              { id: 'decisions', label: 'Decisions', count: results.summary.total_decisions },
              { id: 'flagged', label: 'Flagged', count: results.summary.flagged_actions },
              { id: 'advanced', label: 'Advanced Analytics', count: null, icon: SparklesIcon }
            ].map((tab) => (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id as any)}
                className={`py-4 px-2 border-b-2 font-medium text-sm transition-colors ${
                  activeTab === tab.id
                    ? 'border-blue-500 text-blue-600'
                    : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                }`}
              >
                <span className="inline-flex items-center gap-1">
                  {tab.icon && <tab.icon className="h-4 w-4" />}
                  {tab.label}
                  {tab.count !== null && (
                    <span className={`ml-2 px-2 py-1 rounded-full text-xs ${
                      activeTab === tab.id ? 'bg-blue-100 text-blue-600' : 'bg-gray-100 text-gray-600'
                    }`}>
                      {tab.count}
                    </span>
                  )}
                </span>
              </button>
            ))}
          </nav>
        </div>

        <div className="p-6">
          {/* Overview Tab */}
          {activeTab === 'overview' && (
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              className="space-y-6"
            >
              <h3 className="text-lg font-semibold text-gray-900">Processing Summary</h3>
              <div className="grid md:grid-cols-3 gap-6">
                <div className="space-y-3">
                  <h4 className="font-medium text-gray-900">Analysis Details</h4>
                  <div className="space-y-2 text-sm">
                    <div className="flex justify-between">
                      <span className="text-gray-600">ML Model Used:</span>
                      <span className={results.processing_info.ml_model_used ? 'text-green-600' : 'text-gray-600'}>
                        {results.processing_info.ml_model_used ? 'Yes' : 'No'}
                      </span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-600">PII Redacted:</span>
                      <span className={results.processing_info.pii_redacted ? 'text-blue-600' : 'text-gray-600'}>
                        {results.processing_info.pii_redacted ? 'Yes' : 'No'}
                      </span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-600">Processing Time:</span>
                      <span className="text-gray-900">
                        {new Date(results.processing_info.timestamp).toLocaleTimeString()}
                      </span>
                    </div>
                  </div>
                </div>
                
                <div className="space-y-3">
                  <h4 className="font-medium text-gray-900">Quality Metrics</h4>
                  <div className="space-y-2 text-sm">
                    <div className="flex justify-between items-center">
                      <span className="text-gray-600">Success Rate:</span>
                      <div className="flex items-center space-x-1">
                        <span className="text-green-600 font-medium">
                          {results.analytics?.quality_metrics?.success_rate || 
                           Math.round(((results.summary.total_actions + results.summary.total_decisions) / results.summary.transcript_lines) * 100)}%
                        </span>
                        <InformationCircleIcon className="h-4 w-4 text-gray-400" title="Percentage of transcript lines that contained actionable items" />
                      </div>
                    </div>
                    <div className="flex justify-between items-center">
                      <span className="text-gray-600">Items per Line:</span>
                      <div className="flex items-center space-x-1">
                        <span className="text-gray-900">
                          {results.analytics?.quality_metrics?.items_per_line || 
                           ((results.summary.total_actions + results.summary.total_decisions) / results.summary.transcript_lines * 100).toFixed(1)}%
                        </span>
                        <InformationCircleIcon className="h-4 w-4 text-gray-400" title="Average actionable items found per transcript line" />
                      </div>
                    </div>
                    <div className="flex justify-between items-center">
                      <span className="text-gray-600">With Timestamps:</span>
                      <div className="flex items-center space-x-1">
                        <span className="text-gray-900">
                          {results.analytics?.quality_metrics?.items_with_timestamps?.toFixed(1) || '0.0'}%
                        </span>
                        <InformationCircleIcon className="h-4 w-4 text-gray-400" title="Percentage of transcript lines with valid timestamps" />
                      </div>
                    </div>
                    <div className="flex justify-between items-center">
                      <span className="text-gray-600">With Speakers:</span>
                      <div className="flex items-center space-x-1">
                        <span className="text-gray-900">
                          {results.analytics?.quality_metrics?.items_with_speakers?.toFixed(1) || '0.0'}%
                        </span>
                        <InformationCircleIcon className="h-4 w-4 text-gray-400" title="Percentage of transcript lines with identified speakers" />
                      </div>
                    </div>
                  </div>
                </div>

                <div className="space-y-3">
                  <h4 className="font-medium text-gray-900">Confidence Scores</h4>
                  <div className="space-y-2 text-sm">
                    <div className="flex justify-between items-center">
                      <span className="text-gray-600">Action Items:</span>
                      <div className="flex items-center space-x-2">
                        <div className="flex items-center">
                          {[...Array(5)].map((_, i) => (
                            <StarIcon
                              key={i}
                              className={`h-3 w-3 ${
                                i < Math.round((results.analytics?.confidence_scores?.actions || 0) * 5)
                                  ? 'text-yellow-400 fill-current'
                                  : 'text-gray-300'
                              }`}
                            />
                          ))}
                        </div>
                        <span className={`font-medium ${getConfidenceColor(results.analytics?.confidence_scores?.actions || 0)}`}>
                          {((results.analytics?.confidence_scores?.actions || 0) * 100).toFixed(0)}%
                        </span>
                      </div>
                    </div>
                    <div className="flex justify-between items-center">
                      <span className="text-gray-600">Decisions:</span>
                      <div className="flex items-center space-x-2">
                        <div className="flex items-center">
                          {[...Array(5)].map((_, i) => (
                            <StarIcon
                              key={i}
                              className={`h-3 w-3 ${
                                i < Math.round((results.analytics?.confidence_scores?.decisions || 0) * 5)
                                  ? 'text-yellow-400 fill-current'
                                  : 'text-gray-300'
                              }`}
                            />
                          ))}
                        </div>
                        <span className={`font-medium ${getConfidenceColor(results.analytics?.confidence_scores?.decisions || 0)}`}>
                          {((results.analytics?.confidence_scores?.decisions || 0) * 100).toFixed(0)}%
                        </span>
                      </div>
                    </div>
                    <div className="flex justify-between items-center">
                      <span className="text-gray-600">Language Mix:</span>
                      <div className="flex items-center space-x-1">
                        <span className="text-xs bg-blue-100 text-blue-800 px-2 py-1 rounded">
                          TR: {results.analytics?.language_detection?.turkish_content?.toFixed(0) || 0}%
                        </span>
                        <span className="text-xs bg-green-100 text-green-800 px-2 py-1 rounded">
                          EN: {results.analytics?.language_detection?.english_content?.toFixed(0) || 0}%
                        </span>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </motion.div>
          )}

          {/* Action Items Tab */}
          {activeTab === 'actions' && (
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              className="space-y-4"
            >
              {/* Filters and Controls */}
              <div className="flex flex-wrap gap-4 p-4 bg-gray-50 rounded-lg">
                <div className="flex items-center space-x-2">
                  <FunnelIcon className="h-4 w-4 text-gray-500" />
                  <select
                    value={filterPriority}
                    onChange={(e) => setFilterPriority(e.target.value as any)}
                    className="text-sm border border-gray-300 rounded px-2 py-1"
                  >
                    <option value="all">All Priorities</option>
                    <option value="high">High Priority</option>
                    <option value="medium">Medium Priority</option>
                    <option value="low">Low Priority</option>
                  </select>
                </div>
                <div className="flex items-center space-x-2">
                  <ArrowsUpDownIcon className="h-4 w-4 text-gray-500" />
                  <select
                    value={sortBy}
                    onChange={(e) => setSortBy(e.target.value as any)}
                    className="text-sm border border-gray-300 rounded px-2 py-1"
                  >
                    <option value="timestamp">Sort by Time</option>
                    <option value="priority">Sort by Priority</option>
                    <option value="confidence">Sort by Confidence</option>
                  </select>
                </div>
                <button
                  onClick={() => setShowDetails(!showDetails)}
                  className="flex items-center space-x-1 text-sm bg-blue-100 text-blue-700 px-3 py-1 rounded hover:bg-blue-200"
                >
                  <EyeIcon className="h-4 w-4" />
                  <span>{showDetails ? 'Hide' : 'Show'} Details</span>
                </button>
              </div>

              {sortItems(filterItems(results.actions, filterPriority), sortBy).map((action, index) => (
                <motion.div
                  key={index}
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: index * 0.1 }}
                  className="border border-gray-200 rounded-xl p-4 hover:shadow-sm transition-shadow"
                >
                  <div className="flex items-start justify-between mb-3">
                    <div className="flex-1">
                      <p className="text-gray-900 font-medium">{action.text}</p>
                      {showDetails && action.evidence && action.evidence !== action.text && (
                        <p className="text-sm text-gray-600 mt-1 italic">
                          Evidence: "{action.evidence}"
                        </p>
                      )}
                    </div>
                    <div className="flex items-center space-x-2">
                      {showDetails && action.confidence && (
                        <div className="flex items-center space-x-1">
                          <span className={`text-xs font-medium ${getConfidenceColor(action.confidence)}`}>
                            {(action.confidence * 100).toFixed(0)}%
                          </span>
                          <div className="flex items-center">
                            {[...Array(3)].map((_, i) => (
                              <div
                                key={i}
                                className={`h-1 w-2 mr-0.5 rounded ${
                                  i < Math.round(action.confidence * 3)
                                    ? action.confidence >= 0.8 ? 'bg-green-500'
                                      : action.confidence >= 0.6 ? 'bg-yellow-500'
                                      : 'bg-red-500'
                                    : 'bg-gray-300'
                                }`}
                              />
                            ))}
                          </div>
                        </div>
                      )}
                      <span className={`px-2 py-1 rounded-full text-xs font-medium border ${getPriorityColor(action.priority)}`}>
                        {action.priority || 'Medium'}
                      </span>
                    </div>
                  </div>
                  
                  <div className="flex flex-wrap gap-4 text-sm text-gray-600">
                    {action.owner && (
                      <div className="flex items-center space-x-1">
                        <UserIcon className="h-4 w-4" />
                        <span className="font-medium">{action.owner}</span>
                      </div>
                    )}
                    {action.due && (
                      <div className="flex items-center space-x-1">
                        <CalendarIcon className="h-4 w-4" />
                        <span>{action.due}</span>
                      </div>
                    )}
                    {action.ts && (
                      <div className="flex items-center space-x-1">
                        <ClockIcon className="h-4 w-4" />
                        <span>{action.ts}</span>
                      </div>
                    )}
                    {showDetails && (
                      <>
                        {action.all_assignees && action.all_assignees.length > 0 && (
                          <div className="flex items-center space-x-1">
                            <span className="text-xs text-gray-500">All mentioned:</span>
                            <span className="text-xs">{action.all_assignees.join(', ')}</span>
                          </div>
                        )}
                        {action.all_dates && action.all_dates.length > 0 && (
                          <div className="flex items-center space-x-1">
                            <span className="text-xs text-gray-500">Dates found:</span>
                            <span className="text-xs">{action.all_dates.join(', ')}</span>
                          </div>
                        )}
                      </>
                    )}
                  </div>
                </motion.div>
              ))}
            </motion.div>
          )}

          {/* Decisions Tab */}
          {activeTab === 'decisions' && (
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              className="space-y-4"
            >
              {/* Controls for Decisions */}
              <div className="flex flex-wrap gap-4 p-4 bg-gray-50 rounded-lg">
                <div className="flex items-center space-x-2">
                  <ArrowsUpDownIcon className="h-4 w-4 text-gray-500" />
                  <select
                    value={sortBy}
                    onChange={(e) => setSortBy(e.target.value as any)}
                    className="text-sm border border-gray-300 rounded px-2 py-1"
                  >
                    <option value="timestamp">Sort by Time</option>
                    <option value="confidence">Sort by Confidence</option>
                  </select>
                </div>
                <button
                  onClick={() => setShowDetails(!showDetails)}
                  className="flex items-center space-x-1 text-sm bg-indigo-100 text-indigo-700 px-3 py-1 rounded hover:bg-indigo-200"
                >
                  <EyeIcon className="h-4 w-4" />
                  <span>{showDetails ? 'Hide' : 'Show'} Details</span>
                </button>
              </div>

              {sortItems(results.decisions, sortBy).map((decision, index) => (
                <motion.div
                  key={index}
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: index * 0.1 }}
                  className="border border-gray-200 rounded-xl p-4 hover:shadow-sm transition-shadow"
                >
                  <div className="flex items-start justify-between mb-2">
                    <p className="text-gray-900 font-medium flex-1">{decision.text}</p>
                    {showDetails && decision.confidence && (
                      <div className="flex items-center space-x-1 ml-2">
                        <span className={`text-xs font-medium ${getConfidenceColor(decision.confidence)}`}>
                          {(decision.confidence * 100).toFixed(0)}%
                        </span>
                        <div className="flex items-center">
                          {[...Array(3)].map((_, i) => (
                            <div
                              key={i}
                              className={`h-1 w-2 mr-0.5 rounded ${
                                i < Math.round(decision.confidence * 3)
                                  ? decision.confidence >= 0.8 ? 'bg-green-500'
                                    : decision.confidence >= 0.6 ? 'bg-yellow-500'
                                    : 'bg-red-500'
                                  : 'bg-gray-300'
                              }`}
                            />
                          ))}
                        </div>
                      </div>
                    )}
                  </div>
                  <div className="flex flex-wrap gap-4 text-sm text-gray-600">
                    {decision.stakeholders && decision.stakeholders.length > 0 && (
                      <div className="flex items-center space-x-1">
                        <UserIcon className="h-4 w-4" />
                        <span className="font-medium">{decision.stakeholders.join(', ')}</span>
                      </div>
                    )}
                    {decision.decision_type && (
                      <span className="bg-indigo-100 text-indigo-800 px-2 py-1 rounded-full text-xs">
                        {decision.decision_type}
                      </span>
                    )}
                    {decision.ts && (
                      <div className="flex items-center space-x-1">
                        <ClockIcon className="h-4 w-4" />
                        <span>{decision.ts}</span>
                      </div>
                    )}
                    {showDetails && decision.evidence && decision.evidence !== decision.text && (
                      <div className="w-full mt-2 p-2 bg-gray-50 rounded text-xs italic">
                        Evidence: "{decision.evidence}"
                      </div>
                    )}
                  </div>
                </motion.div>
              ))}
            </motion.div>
          )}

          {/* Flagged Tab */}
          {activeTab === 'flagged' && (
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              className="space-y-4"
            >
              {results.flagged_actions.length > 0 ? (
                results.flagged_actions.map((item, index) => (
                  <motion.div
                    key={index}
                    initial={{ opacity: 0, x: -20 }}
                    animate={{ opacity: 1, x: 0 }}
                    transition={{ delay: index * 0.1 }}
                    className="border border-yellow-200 bg-yellow-50 rounded-xl p-4"
                  >
                    <div className="flex items-start space-x-3">
                      <ExclamationTriangleIcon className="h-5 w-5 text-yellow-600 flex-shrink-0 mt-0.5" />
                      <div className="flex-1">
                        <div className="flex items-start justify-between">
                          <p className="text-gray-900 font-medium flex-1">{item.text}</p>
                          {item.confidence && (
                            <span className={`text-xs font-medium ml-2 ${getConfidenceColor(item.confidence)}`}>
                              {(item.confidence * 100).toFixed(0)}% confidence
                            </span>
                          )}
                        </div>
                        <p className="text-sm text-yellow-700 mt-1">
                          Flagged: {item.evidence && item.evidence.length < 15 ? 'Too short evidence' : 
                                   !item.ts ? 'Missing timestamp' : 'Quality check failed'}
                        </p>
                        {showDetails && item.evidence && (
                          <p className="text-xs text-gray-600 mt-2 p-2 bg-white rounded">
                            Evidence: "{item.evidence}"
                          </p>
                        )}
                      </div>
                    </div>
                  </motion.div>
                ))
              ) : (
                <div className="text-center py-8 text-gray-500">
                  <CheckCircleIcon className="h-12 w-12 mx-auto mb-3 text-green-500" />
                  <p className="text-lg font-medium mb-2">Excellent Quality! ✨</p>
                  <p>All action items passed the quality check with sufficient evidence and timestamps.</p>
                </div>
              )}
              
              {/* Controls for Flagged Items */}
              {results.flagged_actions.length > 0 && (
                <div className="flex justify-center mt-4">
                  <button
                    onClick={() => setShowDetails(!showDetails)}
                    className="flex items-center space-x-1 text-sm bg-yellow-100 text-yellow-700 px-3 py-1 rounded hover:bg-yellow-200"
                  >
                    <EyeIcon className="h-4 w-4" />
                    <span>{showDetails ? 'Hide' : 'Show'} Evidence Details</span>
                  </button>
                </div>
              )}
            </motion.div>
          )}

          {/* Advanced Analytics Tab */}
          {activeTab === 'advanced' && results.advanced_analytics && (
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              className="space-y-6"
            >
              <AdvancedAnalytics analytics={results.advanced_analytics} />
            </motion.div>
          )}

          {/* No Advanced Analytics Available */}
          {activeTab === 'advanced' && !results.advanced_analytics && (
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              className="text-center py-12"
            >
              <SparklesIcon className="h-16 w-16 text-gray-300 mx-auto mb-4" />
              <h3 className="text-lg font-medium text-gray-900 mb-2">Advanced Analytics Not Available</h3>
              <p className="text-gray-600">
                Advanced analytics data is not available for this analysis. 
                Please try re-analyzing your transcript to access these features.
              </p>
            </motion.div>
          )}
        </div>
      </div>
      
      {/* Export Modal */}
      <ExportModal
        isOpen={showExportModal}
        onClose={() => setShowExportModal(false)}
        results={results}
        onExport={handleExport}
      />
    </motion.div>
  )
}
