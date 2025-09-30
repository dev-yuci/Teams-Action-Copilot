'use client'

import { useState } from 'react'
import { motion } from 'framer-motion'
import { useDropzone } from 'react-dropzone'
import { 
  CloudArrowUpIcon, 
  DocumentTextIcon, 
  XMarkIcon,
  Cog6ToothIcon
} from '@heroicons/react/24/outline'
import { Switch } from '@headlessui/react'

interface FileUploadProps {
  onAnalyze: (formData: FormData) => void
}

export default function FileUpload({ onAnalyze }: FileUploadProps) {
  const [file, setFile] = useState<File | null>(null)
  const [textInput, setTextInput] = useState('')
  const [useModel, setUseModel] = useState(true)
  const [piiRedaction, setPiiRedaction] = useState(false)
  const [inputMode, setInputMode] = useState<'file' | 'text'>('file')

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    accept: {
      'text/vtt': ['.vtt'],
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx']
    },
    maxFiles: 1,
    onDrop: (acceptedFiles) => {
      if (acceptedFiles.length > 0) {
        setFile(acceptedFiles[0])
        setInputMode('file')
      }
    }
  })

  const handleSubmit = () => {
    const formData = new FormData()
    
    if (inputMode === 'file' && file) {
      formData.append('file', file)
    } else if (inputMode === 'text' && textInput.trim()) {
      formData.append('text', textInput.trim())
    } else {
      return
    }
    
    formData.append('use_model', useModel.toString())
    formData.append('pii_redaction', piiRedaction.toString())
    
    onAnalyze(formData)
  }

  const canSubmit = (inputMode === 'file' && file) || (inputMode === 'text' && textInput.trim())

  return (
    <div className="bg-white/70 backdrop-blur-sm rounded-3xl p-8 border border-gray-200/50 shadow-lg">
      {/* Mode Toggle */}
      <div className="flex justify-center mb-6">
        <div className="bg-gray-100 p-1 rounded-xl">
          <button
            onClick={() => setInputMode('file')}
            className={`px-6 py-2 rounded-lg font-medium transition-all duration-200 ${
              inputMode === 'file'
                ? 'bg-white text-blue-600 shadow-sm'
                : 'text-gray-600 hover:text-gray-900'
            }`}
          >
            File Upload
          </button>
          <button
            onClick={() => setInputMode('text')}
            className={`px-6 py-2 rounded-lg font-medium transition-all duration-200 ${
              inputMode === 'text'
                ? 'bg-white text-blue-600 shadow-sm'
                : 'text-gray-600 hover:text-gray-900'
            }`}
          >
            Paste Text
          </button>
        </div>
      </div>

      {/* File Upload Mode */}
      {inputMode === 'file' && (
        <motion.div
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.3 }}
        >
          <div
            {...getRootProps()}
            className={`border-2 border-dashed rounded-2xl p-8 text-center cursor-pointer transition-all duration-300 ${
              isDragActive
                ? 'border-blue-500 bg-blue-50'
                : file
                ? 'border-green-400 bg-green-50'
                : 'border-gray-300 hover:border-gray-400 hover:bg-gray-50'
            }`}
          >
            <input {...getInputProps()} />
            
            {file ? (
              <div className="space-y-4">
                <div className="bg-green-100 w-16 h-16 rounded-2xl flex items-center justify-center mx-auto">
                  <DocumentTextIcon className="h-8 w-8 text-green-600" />
                </div>
                <div>
                  <p className="text-lg font-semibold text-green-900">{file.name}</p>
                  <p className="text-green-700">
                    {(file.size / 1024 / 1024).toFixed(2)} MB • {file.type.includes('vtt') ? 'VTT' : 'DOCX'}
                  </p>
                </div>
                <button
                  onClick={(e) => {
                    e.stopPropagation()
                    setFile(null)
                  }}
                  className="inline-flex items-center space-x-2 text-red-600 hover:text-red-800 font-medium"
                >
                  <XMarkIcon className="h-4 w-4" />
                  <span>Remove</span>
                </button>
              </div>
            ) : (
              <div className="space-y-4">
                <div className={`w-16 h-16 rounded-2xl flex items-center justify-center mx-auto ${
                  isDragActive ? 'bg-blue-100' : 'bg-gray-100'
                }`}>
                  <CloudArrowUpIcon className={`h-8 w-8 ${
                    isDragActive ? 'text-blue-600' : 'text-gray-600'
                  }`} />
                </div>
                <div>
                  <p className="text-lg font-semibold text-gray-900">
                    {isDragActive ? 'Drop your file here' : 'Upload your transcript'}
                  </p>
                  <p className="text-gray-600 mt-1">
                    Drag & drop or click to browse • VTT, DOCX files supported
                  </p>
                </div>
              </div>
            )}
          </div>
        </motion.div>
      )}

      {/* Text Input Mode */}
      {inputMode === 'text' && (
        <motion.div
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.3 }}
        >
          <div className="space-y-4">
            <label className="block text-sm font-medium text-gray-700">
              Paste your meeting transcript
            </label>
            <textarea
              value={textInput}
              onChange={(e) => setTextInput(e.target.value)}
              placeholder="Paste your meeting transcript here... Each line should contain speaker dialogue or meeting content."
              className="w-full h-40 px-4 py-3 border border-gray-300 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-transparent resize-none"
            />
            <p className="text-sm text-gray-500">
              {textInput.length} characters • {textInput.split('\\n').filter(line => line.trim()).length} lines
            </p>
          </div>
        </motion.div>
      )}

      {/* Options */}
      <div className="mt-8 space-y-4">
        <h3 className="text-lg font-semibold text-gray-900 flex items-center space-x-2">
          <Cog6ToothIcon className="h-5 w-5" />
          <span>Analysis Options</span>
        </h3>
        
        <div className="grid sm:grid-cols-2 gap-4">
          {/* ML Model Toggle */}
          <div className="flex items-center justify-between p-4 bg-gray-50 rounded-xl">
            <div>
              <h4 className="font-medium text-gray-900">AI Model</h4>
              <p className="text-sm text-gray-600">Use ML model for enhanced accuracy</p>
            </div>
            <Switch
              checked={useModel}
              onChange={setUseModel}
              className={`${
                useModel ? 'bg-blue-600' : 'bg-gray-200'
              } relative inline-flex h-6 w-11 items-center rounded-full transition-colors focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2`}
            >
              <span
                className={`${
                  useModel ? 'translate-x-6' : 'translate-x-1'
                } inline-block h-4 w-4 transform rounded-full bg-white transition-transform`}
              />
            </Switch>
          </div>

          {/* PII Redaction Toggle */}
          <div className="flex items-center justify-between p-4 bg-gray-50 rounded-xl">
            <div>
              <h4 className="font-medium text-gray-900">PII Protection</h4>
              <p className="text-sm text-gray-600">Mask emails and phone numbers</p>
            </div>
            <Switch
              checked={piiRedaction}
              onChange={setPiiRedaction}
              className={`${
                piiRedaction ? 'bg-blue-600' : 'bg-gray-200'
              } relative inline-flex h-6 w-11 items-center rounded-full transition-colors focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2`}
            >
              <span
                className={`${
                  piiRedaction ? 'translate-x-6' : 'translate-x-1'
                } inline-block h-4 w-4 transform rounded-full bg-white transition-transform`}
              />
            </Switch>
          </div>
        </div>
      </div>

      {/* Analyze Button */}
      <motion.button
        onClick={handleSubmit}
        disabled={!canSubmit}
        whileHover={canSubmit ? { scale: 1.02 } : {}}
        whileTap={canSubmit ? { scale: 0.98 } : {}}
        className={`w-full mt-8 py-4 px-6 rounded-xl font-semibold text-lg transition-all duration-200 ${
          canSubmit
            ? 'bg-gradient-to-r from-blue-600 to-indigo-600 text-white hover:from-blue-700 hover:to-indigo-700 shadow-lg hover:shadow-xl'
            : 'bg-gray-200 text-gray-500 cursor-not-allowed'
        }`}
      >
        {canSubmit ? '✨ Analyze Transcript' : 'Please upload a file or enter text'}
      </motion.button>
    </div>
  )
}
