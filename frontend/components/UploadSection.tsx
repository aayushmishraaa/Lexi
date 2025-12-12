'use client'

import { useState, useCallback } from 'react'
import { Upload, FileText, Check, AlertCircle } from 'lucide-react'
import { uploadDocument, saveTemplate } from '@/lib/api'

interface UploadSectionProps {
  onTemplateSaved?: () => void
}

export default function UploadSection({ onTemplateSaved }: UploadSectionProps) {
  const [file, setFile] = useState<File | null>(null)
  const [uploading, setUploading] = useState(false)
  const [extractedData, setExtractedData] = useState<any>(null)
  const [title, setTitle] = useState('')
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [success, setSuccess] = useState<string | null>(null)

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0])
      setExtractedData(null)
      setError(null)
      setSuccess(null)
    }
  }

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault()
  }

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      setFile(e.dataTransfer.files[0])
      setExtractedData(null)
      setError(null)
      setSuccess(null)
    }
  }, [])

  const handleUpload = async () => {
    if (!file) return

    setUploading(true)
    setError(null)
    setSuccess(null)

    try {
      const data = await uploadDocument(file)
      setExtractedData(data)
      setTitle(file.name.replace(/\.[^/.]+$/, ''))
      setSuccess('Document processed successfully! Review the variables below.')
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Error uploading document')
    } finally {
      setUploading(false)
    }
  }

  const handleSave = async () => {
    if (!extractedData || !title) return

    setSaving(true)
    setError(null)

    try {
      const result = await saveTemplate({
        document_id: extractedData.document_id,
        title,
        variables: extractedData.variables,
        metadata: extractedData.metadata,
        body_md: extractedData.preview,
      })

      setSuccess(`Template "${result.title}" saved successfully! Template ID: ${result.template_id}`)
      setFile(null)
      setExtractedData(null)
      setTitle('')
      
      if (onTemplateSaved) {
        onTemplateSaved()
      }
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Error saving template')
    } finally {
      setSaving(false)
    }
  }

  return (
    <div className="space-y-6">
      {/* Upload Area */}
      <div className="bg-white rounded-lg shadow p-6">
        <h2 className="text-xl font-semibold mb-4">Upload Legal Document</h2>

        {!extractedData && (
          <div
            onDragOver={handleDragOver}
            onDrop={handleDrop}
            className="border-2 border-dashed border-gray-300 rounded-lg p-12 text-center hover:border-primary transition-colors cursor-pointer"
          >
            <input
              type="file"
              id="file-upload"
              accept=".pdf,.docx"
              onChange={handleFileChange}
              className="hidden"
            />
            <label htmlFor="file-upload" className="cursor-pointer">
              <Upload className="mx-auto h-12 w-12 text-gray-400" />
              <p className="mt-2 text-sm text-gray-600">
                {file ? file.name : 'Click to upload or drag and drop'}
              </p>
              <p className="text-xs text-gray-500 mt-1">PDF or DOCX (max 10MB)</p>
            </label>
          </div>
        )}

        {file && !extractedData && (
          <div className="mt-4 flex items-center justify-between bg-gray-50 p-4 rounded">
            <div className="flex items-center space-x-3">
              <FileText className="text-primary" />
              <span className="text-sm font-medium">{file.name}</span>
              <span className="text-xs text-gray-500">
                ({(file.size / 1024 / 1024).toFixed(2)} MB)
              </span>
            </div>
            <button
              onClick={handleUpload}
              disabled={uploading}
              className="px-4 py-2 bg-primary text-white rounded hover:bg-blue-600 disabled:bg-gray-300 disabled:cursor-not-allowed"
            >
              {uploading ? 'Processing...' : 'Process Document'}
            </button>
          </div>
        )}
      </div>

      {/* Alerts */}
      {error && (
        <div className="bg-red-50 border border-red-200 rounded-lg p-4 flex items-start space-x-3">
          <AlertCircle className="text-red-500 flex-shrink-0 mt-0.5" />
          <div>
            <h3 className="font-medium text-red-800">Error</h3>
            <p className="text-sm text-red-700">{error}</p>
          </div>
        </div>
      )}

      {success && (
        <div className="bg-green-50 border border-green-200 rounded-lg p-4 flex items-start space-x-3">
          <Check className="text-green-500 flex-shrink-0 mt-0.5" />
          <div>
            <h3 className="font-medium text-green-800">Success</h3>
            <p className="text-sm text-green-700">{success}</p>
          </div>
        </div>
      )}

      {/* Extracted Variables */}
      {extractedData && (
        <div className="bg-white rounded-lg shadow p-6">
          <h2 className="text-xl font-semibold mb-4">Review Detected Variables</h2>

          <div className="mb-4">
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Template Title
            </label>
            <input
              type="text"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-primary focus:border-primary"
              placeholder="Enter template title..."
            />
          </div>

          <div className="mb-4 p-4 bg-gray-50 rounded">
            <h3 className="text-sm font-medium text-gray-700 mb-2">Metadata</h3>
            <div className="grid grid-cols-2 gap-4 text-sm">
              <div>
                <span className="text-gray-500">Document Type:</span>{' '}
                <span className="font-medium">{extractedData.metadata.doc_type}</span>
              </div>
              <div>
                <span className="text-gray-500">Jurisdiction:</span>{' '}
                <span className="font-medium">{extractedData.metadata.jurisdiction}</span>
              </div>
            </div>
            <div className="mt-2">
              <span className="text-gray-500 text-sm">Tags:</span>
              <div className="flex flex-wrap gap-2 mt-1">
                {extractedData.metadata.similarity_tags.map((tag: string, idx: number) => (
                  <span
                    key={idx}
                    className="px-2 py-1 bg-blue-100 text-blue-700 rounded text-xs"
                  >
                    {tag}
                  </span>
                ))}
              </div>
            </div>
          </div>

          <div className="space-y-3 max-h-96 overflow-y-auto">
            {extractedData.variables.map((variable: any, idx: number) => (
              <div key={idx} className="border border-gray-200 rounded-lg p-4">
                <div className="flex items-start justify-between">
                  <div className="flex-1">
                    <div className="flex items-center space-x-2">
                      <code className="text-sm font-mono bg-gray-100 px-2 py-1 rounded">
                        {'{{'}{variable.key}{'}}'}
                      </code>
                      {variable.required && (
                        <span className="text-xs bg-red-100 text-red-700 px-2 py-0.5 rounded">
                          Required
                        </span>
                      )}
                    </div>
                    <p className="text-sm font-medium text-gray-900 mt-2">{variable.label}</p>
                    <p className="text-xs text-gray-600 mt-1">{variable.description}</p>
                    {variable.example && (
                      <p className="text-xs text-gray-500 mt-1">
                        Example: <span className="font-mono">{variable.example}</span>
                      </p>
                    )}
                  </div>
                </div>
              </div>
            ))}
          </div>

          <div className="mt-6 flex space-x-3">
            <button
              onClick={handleSave}
              disabled={saving || !title}
              className="flex-1 px-4 py-2 bg-primary text-white rounded hover:bg-blue-600 disabled:bg-gray-300 disabled:cursor-not-allowed"
            >
              {saving ? 'Saving...' : 'Save as Template'}
            </button>
            <button
              onClick={() => {
                setExtractedData(null)
                setFile(null)
                setTitle('')
              }}
              className="px-4 py-2 border border-gray-300 rounded hover:bg-gray-50"
            >
              Discard
            </button>
          </div>
        </div>
      )}
    </div>
  )
}
