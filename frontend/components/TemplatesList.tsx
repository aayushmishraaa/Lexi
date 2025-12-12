'use client'

import { useEffect, useState } from 'react'
import { FileText, Calendar, Tag } from 'lucide-react'
import { getTemplates } from '@/lib/api'

interface TemplatesListProps {
  refresh?: number
}

export default function TemplatesList({ refresh }: TemplatesListProps) {
  const [templates, setTemplates] = useState<any[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadTemplates()
  }, [refresh])

  const loadTemplates = async () => {
    setLoading(true)
    try {
      const data = await getTemplates()
      setTemplates(data)
    } catch (error) {
      console.error('Error loading templates:', error)
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return (
      <div className="text-center py-12">
        <div className="inline-block animate-spin rounded-full h-8 w-8 border-4 border-gray-300 border-t-primary"></div>
        <p className="mt-2 text-gray-600">Loading templates...</p>
      </div>
    )
  }

  if (templates.length === 0) {
    return (
      <div className="text-center py-12 bg-white rounded-lg shadow">
        <FileText className="mx-auto h-12 w-12 text-gray-400" />
        <h3 className="mt-2 text-sm font-medium text-gray-900">No templates</h3>
        <p className="mt-1 text-sm text-gray-500">Get started by uploading a document.</p>
      </div>
    )
  }

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h2 className="text-xl font-semibold">Saved Templates</h2>
        <span className="text-sm text-gray-500">{templates.length} templates</span>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {templates.map((template) => (
          <div key={template.id} className="bg-white border rounded-lg p-4 hover:shadow-md transition-shadow">
            <div className="flex items-start justify-between mb-3">
              <div className="flex-1">
                <h3 className="font-semibold text-lg">{template.title}</h3>
                <p className="text-xs text-gray-500 mt-1">{template.template_id}</p>
              </div>
              <FileText className="text-primary flex-shrink-0" size={20} />
            </div>

            <p className="text-sm text-gray-600 mb-3 line-clamp-2">
              {template.file_description || 'No description'}
            </p>

            <div className="space-y-2">
              <div className="flex items-center text-xs text-gray-500">
                <Tag size={14} className="mr-1" />
                <span>{template.doc_type}</span>
                <span className="mx-2">•</span>
                <span>{template.jurisdiction}</span>
              </div>

              <div className="flex items-center text-xs text-gray-500">
                <Calendar size={14} className="mr-1" />
                <span>{new Date(template.created_at).toLocaleDateString()}</span>
                <span className="mx-2">•</span>
                <span>{template.variable_count} variables</span>
              </div>

              {template.similarity_tags && template.similarity_tags.length > 0 && (
                <div className="flex flex-wrap gap-1 mt-2">
                  {template.similarity_tags.slice(0, 3).map((tag: string, idx: number) => (
                    <span
                      key={idx}
                      className="px-2 py-0.5 bg-blue-50 text-blue-600 rounded text-xs"
                    >
                      {tag}
                    </span>
                  ))}
                  {template.similarity_tags.length > 3 && (
                    <span className="text-xs text-gray-400">
                      +{template.similarity_tags.length - 3} more
                    </span>
                  )}
                </div>
              )}
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
