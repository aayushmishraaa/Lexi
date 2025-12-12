'use client'

import { useState } from 'react'
import UploadSection from '@/components/UploadSection'
import ChatSection from '@/components/ChatSection'
import TemplatesList from '@/components/TemplatesList'
import { FileText, MessageSquare, Database } from 'lucide-react'

export default function Home() {
  const [activeTab, setActiveTab] = useState<'upload' | 'chat' | 'templates'>('upload')
  const [refreshTemplates, setRefreshTemplates] = useState(0)

  const handleTemplateSaved = () => {
    setRefreshTemplates(prev => prev + 1)
  }

  return (
    <main className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-bold text-gray-900">Lexi</h1>
              <p className="text-sm text-gray-600">Legal Document Assistant</p>
            </div>
            <div className="text-xs text-gray-400">Powered by Gemini AI</div>
          </div>
        </div>
      </header>

      {/* Navigation Tabs */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 mt-6">
        <div className="flex space-x-4 border-b border-gray-200">
          <button
            onClick={() => setActiveTab('upload')}
            className={`flex items-center space-x-2 px-4 py-3 border-b-2 font-medium text-sm transition-colors ${
              activeTab === 'upload'
                ? 'border-primary text-primary'
                : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
            }`}
          >
            <FileText size={18} />
            <span>Upload Document</span>
          </button>
          <button
            onClick={() => setActiveTab('chat')}
            className={`flex items-center space-x-2 px-4 py-3 border-b-2 font-medium text-sm transition-colors ${
              activeTab === 'chat'
                ? 'border-primary text-primary'
                : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
            }`}
          >
            <MessageSquare size={18} />
            <span>Draft Document</span>
          </button>
          <button
            onClick={() => setActiveTab('templates')}
            className={`flex items-center space-x-2 px-4 py-3 border-b-2 font-medium text-sm transition-colors ${
              activeTab === 'templates'
                ? 'border-primary text-primary'
                : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
            }`}
          >
            <Database size={18} />
            <span>Templates</span>
          </button>
        </div>
      </div>

      {/* Content */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {activeTab === 'upload' && <UploadSection onTemplateSaved={handleTemplateSaved} />}
        {activeTab === 'chat' && <ChatSection />}
        {activeTab === 'templates' && <TemplatesList refresh={refreshTemplates} />}
      </div>

      {/* Footer */}
      <footer className="mt-12 py-6 text-center text-sm text-gray-500">
        <p>© 2025 Lexi - Legal Document Assistant</p>
      </footer>
    </main>
  )
}
