'use client'

import { useState, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import {
  XMarkIcon,
  DocumentArrowDownIcon,
  ChartBarIcon,
  AdjustmentsHorizontalIcon,
  ClockIcon,
  UserIcon,
  StarIcon,
  FunnelIcon
} from '@heroicons/react/24/outline'

interface ExportModalProps {
  isOpen: boolean
  onClose: () => void
  results: any
  onExport: (format: 'docx' | 'csv', options: any) => void
}

export default function ExportModal({ isOpen, onClose, results, onExport }: ExportModalProps) {
  const [exportOptions, setExportOptions] = useState({
    priorities: ['all'],
    owners: ['all'],
    time_range: { start: '', end: '' },
    min_confidence: 0.0,
    max_items: '',
    include_flagged: false,
    include_analytics: true
  })
  
  const [availableOptions, setAvailableOptions] = useState<any>(null)
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    if (isOpen && results) {
      fetchAvailableOptions()
    }
  }, [isOpen, results])

  const fetchAvailableOptions = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/export/options', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(results)
      })
      const data = await response.json()
      if (data.success) {
        setAvailableOptions(data.options)
        // Set default time range
        setExportOptions(prev => ({
          ...prev,
          time_range: {
            start: data.options.time_range?.earliest || '',
            end: data.options.time_range?.latest || ''
          }
        }))
      }
    } catch (error) {
      console.error('Failed to fetch export options:', error)
    }
  }

  const handleExport = async (format: 'docx' | 'csv') => {
    setLoading(true)
    try {
      const options = { ...exportOptions }
      
      // Clean up options
      if (options.priorities.includes('all')) {
        options.priorities = ['all']
      }
      if (options.owners.includes('all')) {
        options.owners = ['all']
      }
      if (!options.time_range.start && !options.time_range.end) {
        if ('time_range' in options && (!options.time_range?.start && !options.time_range?.end)) {
          (options as any).time_range = undefined
        }
      }
      if (!options.max_items) {
        (options as any).max_items = undefined
      }

      await onExport(format, options)
      onClose()
    } catch (error) {
      console.error('Export failed:', error)
    } finally {
      setLoading(false)
    }
  }

  const updatePriorities = (priority: string) => {
    setExportOptions(prev => {
      let newPriorities = [...prev.priorities]
      
      if (priority === 'all') {
        newPriorities = ['all']
      } else {
        // Remove 'all' if selecting specific priority
        newPriorities = newPriorities.filter(p => p !== 'all')
        
        if (newPriorities.includes(priority)) {
          newPriorities = newPriorities.filter(p => p !== priority)
        } else {
          newPriorities.push(priority)
        }
        
        // If no priorities selected, default to 'all'
        if (newPriorities.length === 0) {
          newPriorities = ['all']
        }
      }
      
      return { ...prev, priorities: newPriorities }
    })
  }

  const updateOwners = (owner: string) => {
    setExportOptions(prev => {
      let newOwners = [...prev.owners]
      
      if (owner === 'all') {
        newOwners = ['all']
      } else {
        newOwners = newOwners.filter(o => o !== 'all')
        
        if (newOwners.includes(owner)) {
          newOwners = newOwners.filter(o => o !== owner)
        } else {
          newOwners.push(owner)
        }
        
        if (newOwners.length === 0) {
          newOwners = ['all']
        }
      }
      
      return { ...prev, owners: newOwners }
    })
  }

  const getPreviewCount = () => {
    if (!availableOptions) return { actions: 0, decisions: 0 }
    
    let actionCount = availableOptions.total_actions
    let decisionCount = availableOptions.total_decisions
    
    // Estimate filtering effects (simplified)
    if (!exportOptions.priorities.includes('all')) {
      actionCount = Math.floor(actionCount * (exportOptions.priorities.length / 3))
    }
    
    if (exportOptions.max_items) {
      actionCount = Math.min(actionCount, parseInt(exportOptions.max_items))
    }
    
    return { actions: actionCount, decisions: decisionCount }
  }

  const previewCount = getPreviewCount()

  return (
        <AnimatePresence>
      {isOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
          {/* Backdrop */}
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="absolute inset-0 bg-black bg-opacity-50"
            onClick={onClose}
          />
          
          {/* Modal */}
          <motion.div
            initial={{ opacity: 0, scale: 0.95 }}
            animate={{ opacity: 1, scale: 1 }}
            exit={{ opacity: 0, scale: 0.95 }}
            className="relative bg-white rounded-2xl shadow-xl max-w-2xl w-full max-h-[90vh] overflow-hidden flex flex-col z-10"
          >
              {/* Header */}
              <div className="bg-gradient-to-r from-blue-600 to-indigo-600 px-6 py-4">
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-3">
                    <AdjustmentsHorizontalIcon className="h-6 w-6 text-white" />
                    <h2 className="text-xl font-semibold text-white">Export Options</h2>
                  </div>
                  <button
                    onClick={onClose}
                    className="text-white hover:bg-white/20 rounded-lg p-1 transition-colors"
                  >
                    <XMarkIcon className="h-5 w-5" />
                  </button>
                </div>
                <p className="text-blue-100 mt-2 text-sm">
                  Customize your export to include only the data you need
                </p>
              </div>

                             <div className="p-6 overflow-y-auto flex-1 max-h-[calc(90vh-200px)]">
                {/* Enhanced Preview Stats */}
                <div className="bg-gradient-to-r from-blue-50 to-indigo-50 rounded-xl p-5 mb-6 border border-blue-100">
                  <h3 className="font-medium text-gray-900 mb-3 flex items-center">
                    <FunnelIcon className="h-5 w-5 mr-2 text-blue-600" />
                    📊 Export Preview
                  </h3>
                  <div className="grid grid-cols-2 gap-6 text-sm">
                    <div className="bg-white rounded-lg p-3 shadow-sm">
                      <div className="flex items-center justify-between">
                        <span className="text-gray-600 flex items-center">
                          🎯 Action Items
                        </span>
                        <span className="font-bold text-xl text-blue-600">{previewCount.actions}</span>
                      </div>
                      <div className="mt-2 text-xs text-gray-500">
                        {availableOptions?.total_actions ? 
                          `${Math.round((previewCount.actions / availableOptions.total_actions) * 100)}% of total` : 
                          'Filtered results'
                        }
                      </div>
                    </div>
                    <div className="bg-white rounded-lg p-3 shadow-sm">
                      <div className="flex items-center justify-between">
                        <span className="text-gray-600 flex items-center">
                          ⚡ Decisions
                        </span>
                        <span className="font-bold text-xl text-indigo-600">{previewCount.decisions}</span>
                      </div>
                      <div className="mt-2 text-xs text-gray-500">
                        {availableOptions?.total_decisions ? 
                          `${Math.round((previewCount.decisions / availableOptions.total_decisions) * 100)}% of total` : 
                          'Filtered results'
                        }
                      </div>
                    </div>
                  </div>
                  
                  {/* Document Preview */}
                  <div className="mt-4 p-3 bg-white rounded-lg border-l-4 border-blue-400">
                    <h4 className="font-medium text-gray-800 mb-2 flex items-center">
                      📄 Document Structure Preview
                    </h4>
                    <div className="text-xs text-gray-600 space-y-1">
                      <div>📋 Title: Teams Meeting Analysis Report</div>
                      <div>📊 Executive Summary: {previewCount.actions + previewCount.decisions} total items</div>
                      {previewCount.decisions > 0 && <div>⚡ Key Decisions: {previewCount.decisions} decisions table</div>}
                      {previewCount.actions > 0 && (
                        <div>
                          🎯 Action Items: 
                          {exportOptions.priorities.includes('High') || exportOptions.priorities.includes('all') ? ' High Priority,' : ''}
                          {exportOptions.priorities.includes('Medium') || exportOptions.priorities.includes('all') ? ' Medium Priority,' : ''}
                          {exportOptions.priorities.includes('Low') || exportOptions.priorities.includes('all') ? ' Low Priority' : ''}
                          {' sections'}
                        </div>
                      )}
                      <div>🔗 Professional footer with branding</div>
                    </div>
                  </div>
                </div>

                {/* Priority Filter */}
                <div className="mb-6">
                  <label className="block text-sm font-medium text-gray-700 mb-3">
                    📊 Priority Levels
                  </label>
                  <div className="flex flex-wrap gap-2">
                    {['all', 'High', 'Medium', 'Low'].map((priority) => (
                      <button
                        key={priority}
                        onClick={() => updatePriorities(priority)}
                        className={`px-3 py-2 rounded-lg text-sm font-medium transition-colors ${
                          exportOptions.priorities.includes(priority)
                            ? 'bg-blue-100 text-blue-800 border-2 border-blue-300'
                            : 'bg-gray-100 text-gray-700 hover:bg-gray-200 border-2 border-transparent'
                        }`}
                      >
                        {priority === 'all' ? '🎯 All Priorities' : 
                         priority === 'High' ? '🔴 High' :
                         priority === 'Medium' ? '🟡 Medium' : '🟢 Low'}
                      </button>
                    ))}
                  </div>
                </div>

                {/* Owner Filter */}
                {availableOptions?.owners && availableOptions.owners.length > 0 && (
                  <div className="mb-6">
                    <label className="block text-sm font-medium text-gray-700 mb-3">
                      👥 Assignees
                    </label>
                    <div className="flex flex-wrap gap-2">
                      <button
                        onClick={() => updateOwners('all')}
                        className={`px-3 py-2 rounded-lg text-sm font-medium transition-colors ${
                          exportOptions.owners.includes('all')
                            ? 'bg-green-100 text-green-800 border-2 border-green-300'
                            : 'bg-gray-100 text-gray-700 hover:bg-gray-200 border-2 border-transparent'
                        }`}
                      >
                        👥 All Assignees
                      </button>
                      {availableOptions.owners.map((owner: string) => (
                        <button
                          key={owner}
                          onClick={() => updateOwners(owner)}
                          className={`px-3 py-2 rounded-lg text-sm font-medium transition-colors ${
                            exportOptions.owners.includes(owner)
                              ? 'bg-green-100 text-green-800 border-2 border-green-300'
                              : 'bg-gray-100 text-gray-700 hover:bg-gray-200 border-2 border-transparent'
                          }`}
                        >
                          <UserIcon className="h-3 w-3 inline mr-1" />
                          {owner}
                        </button>
                      ))}
                    </div>
                  </div>
                )}

                {/* Time Range Filter */}
                <div className="mb-6">
                  <label className="block text-sm font-medium text-gray-700 mb-3">
                    ⏰ Time Range
                  </label>
                  <div className="grid grid-cols-2 gap-4">
                    <div>
                      <label className="block text-xs text-gray-500 mb-1">From</label>
                      <input
                        type="time"
                        value={exportOptions.time_range.start}
                        onChange={(e) => setExportOptions(prev => ({
                          ...prev,
                          time_range: { ...prev.time_range, start: e.target.value }
                        }))}
                        className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                      />
                    </div>
                    <div>
                      <label className="block text-xs text-gray-500 mb-1">To</label>
                      <input
                        type="time"
                        value={exportOptions.time_range.end}
                        onChange={(e) => setExportOptions(prev => ({
                          ...prev,
                          time_range: { ...prev.time_range, end: e.target.value }
                        }))}
                        className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                      />
                    </div>
                  </div>
                </div>

                {/* Confidence Filter */}
                <div className="mb-6">
                  <label className="block text-sm font-medium text-gray-700 mb-3">
                    ⭐ Minimum Confidence Level
                  </label>
                  <div className="flex items-center space-x-4">
                    <input
                      type="range"
                      min="0"
                      max="1"
                      step="0.1"
                      value={exportOptions.min_confidence}
                      onChange={(e) => setExportOptions(prev => ({
                        ...prev,
                        min_confidence: parseFloat(e.target.value)
                      }))}
                      className="flex-1"
                    />
                    <span className="text-sm font-medium text-gray-700 min-w-[60px]">
                      {(exportOptions.min_confidence * 100).toFixed(0)}%
                    </span>
                  </div>
                  <div className="flex justify-between text-xs text-gray-500 mt-1">
                    <span>Low</span>
                    <span>Medium</span>
                    <span>High</span>
                  </div>
                </div>

                {/* Max Items */}
                <div className="mb-6">
                  <label className="block text-sm font-medium text-gray-700 mb-3">
                    🔢 Limit Results (optional)
                  </label>
                  <input
                    type="number"
                    placeholder="e.g., 50 (leave empty for all)"
                    value={exportOptions.max_items}
                    onChange={(e) => setExportOptions(prev => ({
                      ...prev,
                      max_items: e.target.value
                    }))}
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                  />
                </div>

                {/* Additional Options */}
                <div className="space-y-3">
                  <label className="flex items-center">
                    <input
                      type="checkbox"
                      checked={exportOptions.include_flagged}
                      onChange={(e) => setExportOptions(prev => ({
                        ...prev,
                        include_flagged: e.target.checked
                      }))}
                      className="rounded border-gray-300 text-blue-600 focus:ring-blue-500"
                    />
                    <span className="ml-2 text-sm text-gray-700">
                      ⚠️ Include flagged items (lower quality)
                    </span>
                  </label>
                  
                  <label className="flex items-center">
                    <input
                      type="checkbox"
                      checked={exportOptions.include_analytics}
                      onChange={(e) => setExportOptions(prev => ({
                        ...prev,
                        include_analytics: e.target.checked
                      }))}
                      className="rounded border-gray-300 text-blue-600 focus:ring-blue-500"
                    />
                    <span className="ml-2 text-sm text-gray-700">
                      📊 Include analytics summary (DOCX only)
                    </span>
                  </label>
                </div>
              </div>

                                             {/* Enhanced Footer - Fixed at bottom */}
               <div className="bg-gradient-to-r from-gray-50 to-blue-50 px-6 py-3 border-t border-gray-200 flex-shrink-0">
                 <div className="flex justify-between items-center mb-3">
                   <div className="text-sm text-gray-700">
                     <div className="font-medium">📦 Ready to export {previewCount.actions + previewCount.decisions} items</div>
                     <div className="text-xs text-gray-500 mt-1">
                       {Math.max(1, Math.ceil((previewCount.actions + previewCount.decisions) * 0.5))} KB
                       {exportOptions.include_analytics && ' • With analytics'}
                     </div>
                   </div>
                   <div className="flex items-center space-x-2">
                     <span className="text-xs bg-blue-100 text-blue-800 px-2 py-1 rounded">📄 DOCX</span>
                     <span className="text-xs bg-green-100 text-green-800 px-2 py-1 rounded">📊 CSV</span>
                   </div>
                 </div>
                 
                 {/* Buttons section - Always visible */}
                 <div className="flex justify-between items-center gap-4">
                   <button
                     onClick={onClose}
                     className="px-4 py-2 text-gray-700 bg-white border border-gray-300 rounded-lg hover:bg-gray-50 transition-colors font-medium"
                   >
                     Cancel
                   </button>
                   <div className="flex space-x-3">
                     <motion.button
                       whileHover={{ scale: 1.02 }}
                       whileTap={{ scale: 0.98 }}
                       onClick={() => handleExport('docx')}
                       disabled={loading}
                       className="flex items-center space-x-2 bg-blue-600 text-white px-4 py-2 rounded-lg font-medium hover:bg-blue-700 disabled:opacity-50 transition-colors shadow-lg"
                     >
                       <DocumentArrowDownIcon className="h-4 w-4" />
                       <span>{loading ? 'Exporting...' : 'Export DOCX'}</span>
                     </motion.button>
                     <motion.button
                       whileHover={{ scale: 1.02 }}
                       whileTap={{ scale: 0.98 }}
                       onClick={() => handleExport('csv')}
                       disabled={loading}
                       className="flex items-center space-x-2 bg-green-600 text-white px-4 py-2 rounded-lg font-medium hover:bg-green-700 disabled:opacity-50 transition-colors shadow-lg"
                     >
                       <ChartBarIcon className="h-4 w-4" />
                       <span>{loading ? 'Exporting...' : 'Export CSV'}</span>
                     </motion.button>
                   </div>
                 </div>
               </div>
          </motion.div>
        </div>
      )}
    </AnimatePresence>
  )
}

