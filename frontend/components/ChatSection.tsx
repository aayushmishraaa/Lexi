'use client'

import { useState, useRef, useEffect } from 'react'
import { Send, Loader2, CheckCircle, Download, Copy } from 'lucide-react'
import ReactMarkdown from 'react-markdown'
import {
  matchTemplate,
  generateQuestions,
  generateDraft,
  searchWebTemplates,
  bootstrapFromWeb,
} from '@/lib/api'

interface Message {
  type: 'user' | 'assistant' | 'template-match' | 'questions' | 'draft' | 'web-search'
  content: any
}

export default function ChatSection() {
  const [messages, setMessages] = useState<Message[]>([])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [currentFlow, setCurrentFlow] = useState<any>(null)
  const messagesEndRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  const handleSend = async () => {
    if (!input.trim() || loading) return

    const userMessage = input.trim()
    setInput('')
    setMessages((prev) => [...prev, { type: 'user', content: userMessage }])
    setLoading(true)

    try {
      // Match template
      const matchResult = await matchTemplate(userMessage)

      if (matchResult.best_match) {
        setMessages((prev) => [...prev, { type: 'template-match', content: matchResult }])
        setCurrentFlow({ userQuery: userMessage, matchResult })
      } else {
        // No template found - offer web search
        setMessages((prev) => [
          ...prev,
          {
            type: 'assistant',
            content: matchResult.message || 'No suitable template found. Would you like to search the web for similar templates?',
          },
          { type: 'web-search', content: { query: userMessage } },
        ])
        setCurrentFlow({ userQuery: userMessage, needsWebSearch: true })
      }
    } catch (error: any) {
      setMessages((prev) => [
        ...prev,
        { type: 'assistant', content: 'Error: ' + (error.response?.data?.detail || error.message) },
      ])
    } finally {
      setLoading(false)
    }
  }

  const handleSelectTemplate = async (templateId: string) => {
    setLoading(true)

    try {
      const questionsResult = await generateQuestions(templateId, currentFlow.userQuery)
      setMessages((prev) => [...prev, { type: 'questions', content: questionsResult }])
      setCurrentFlow({ ...currentFlow, templateId, questionsResult })
    } catch (error: any) {
      setMessages((prev) => [
        ...prev,
        { type: 'assistant', content: 'Error: ' + (error.response?.data?.detail || error.message) },
      ])
    } finally {
      setLoading(false)
    }
  }

  const handleSubmitAnswers = async (answers: any) => {
    setLoading(true)

    try {
      const draftResult = await generateDraft(
        currentFlow.templateId,
        currentFlow.userQuery,
        answers
      )
      setMessages((prev) => [...prev, { type: 'draft', content: draftResult }])
      setCurrentFlow(null)
    } catch (error: any) {
      setMessages((prev) => [
        ...prev,
        { type: 'assistant', content: 'Error: ' + (error.response?.data?.detail || error.message) },
      ])
    } finally {
      setLoading(false)
    }
  }

  const handleWebSearch = async (query: string) => {
    setLoading(true)

    try {
      const searchResult = await searchWebTemplates(query)
      setMessages((prev) => [
        ...prev,
        { type: 'assistant', content: 'Found the following templates online:' },
        { type: 'web-search', content: { ...searchResult, query } },
      ])
    } catch (error: any) {
      setMessages((prev) => [
        ...prev,
        {
          type: 'assistant',
          content: error.response?.data?.detail || 'Web search is not available. Please configure EXA_API_KEY.',
        },
      ])
    } finally {
      setLoading(false)
    }
  }

  const copyToClipboard = (text: string) => {
    navigator.clipboard.writeText(text)
  }

  const downloadMarkdown = (content: string, filename: string) => {
    const blob = new Blob([content], { type: 'text/markdown' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = filename
    a.click()
    URL.revokeObjectURL(url)
  }

  return (
    <div className="space-y-6">
      <div className="bg-white rounded-lg shadow">
        {/* Chat Messages */}
        <div className="h-[600px] overflow-y-auto p-6 space-y-4">
          {messages.length === 0 && (
            <div className="text-center text-gray-500 mt-20">
              <p className="text-lg font-medium">Start a conversation</p>
              <p className="text-sm mt-2">
                Try: "Draft a notice to insurer in India" or use /draft command
              </p>
            </div>
          )}

          {messages.map((message, idx) => (
            <div key={idx}>
              {message.type === 'user' && (
                <div className="flex justify-end">
                  <div className="bg-primary text-white rounded-lg px-4 py-2 max-w-2xl">
                    {message.content}
                  </div>
                </div>
              )}

              {message.type === 'assistant' && (
                <div className="flex justify-start">
                  <div className="bg-gray-100 rounded-lg px-4 py-2 max-w-2xl">
                    {message.content}
                  </div>
                </div>
              )}

              {message.type === 'template-match' && (
                <TemplateMatchCard
                  data={message.content}
                  onSelect={handleSelectTemplate}
                  loading={loading}
                />
              )}

              {message.type === 'questions' && (
                <QuestionsCard
                  data={message.content}
                  onSubmit={handleSubmitAnswers}
                  loading={loading}
                />
              )}

              {message.type === 'draft' && (
                <DraftCard
                  data={message.content}
                  onCopy={copyToClipboard}
                  onDownload={downloadMarkdown}
                />
              )}

              {message.type === 'web-search' && (
                <WebSearchCard
                  data={message.content}
                  onSearch={handleWebSearch}
                  loading={loading}
                />
              )}
            </div>
          ))}

          {loading && (
            <div className="flex justify-start">
              <div className="bg-gray-100 rounded-lg px-4 py-2">
                <Loader2 className="animate-spin" size={20} />
              </div>
            </div>
          )}

          <div ref={messagesEndRef} />
        </div>

        {/* Input */}
        <div className="border-t p-4">
          <div className="flex space-x-2">
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyPress={(e) => e.key === 'Enter' && handleSend()}
              placeholder="Type your message or use /draft to start..."
              className="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:ring-primary focus:border-primary"
              disabled={loading}
            />
            <button
              onClick={handleSend}
              disabled={loading || !input.trim()}
              className="px-4 py-2 bg-primary text-white rounded-lg hover:bg-blue-600 disabled:bg-gray-300 disabled:cursor-not-allowed"
            >
              <Send size={20} />
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}

function TemplateMatchCard({ data, onSelect, loading }: any) {
  return (
    <div className="bg-white border rounded-lg p-4 max-w-2xl">
      <h3 className="font-semibold text-lg mb-2">Template Match</h3>
      <div className="bg-blue-50 border border-blue-200 rounded p-3 mb-3">
        <div className="flex items-start justify-between">
          <div className="flex-1">
            <p className="font-medium">{data.best_match.title}</p>
            <p className="text-sm text-gray-600 mt-1">{data.best_match.justification}</p>
            <p className="text-xs text-gray-500 mt-1">
              Confidence: {(data.best_match.confidence * 100).toFixed(0)}%
            </p>
          </div>
          <CheckCircle className="text-green-500" size={20} />
        </div>
      </div>
      <button
        onClick={() => onSelect(data.best_match.template_id)}
        disabled={loading}
        className="w-full px-4 py-2 bg-primary text-white rounded hover:bg-blue-600 disabled:bg-gray-300"
      >
        {loading ? 'Loading...' : 'Use This Template'}
      </button>
    </div>
  )
}

function QuestionsCard({ data, onSubmit, loading }: any) {
  const [answers, setAnswers] = useState<any>({})

  const handleSubmit = () => {
    onSubmit(answers)
  }

  useEffect(() => {
    // Prefill answers
    const prefilled: any = {}
    data.questions.forEach((q: any) => {
      if (q.prefilled_value) {
        prefilled[q.key] = q.prefilled_value
      }
    })
    setAnswers(prefilled)
  }, [data])

  return (
    <div className="bg-white border rounded-lg p-4 max-w-2xl">
      <h3 className="font-semibold text-lg mb-4">Please provide the following information:</h3>
      <div className="space-y-4">
        {data.questions.map((q: any, idx: number) => (
          <div key={idx}>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              {q.question}
            </label>
            {q.hint && <p className="text-xs text-gray-500 mb-1">{q.hint}</p>}
            <input
              type="text"
              value={answers[q.key] || ''}
              onChange={(e) => setAnswers({ ...answers, [q.key]: e.target.value })}
              className="w-full px-3 py-2 border border-gray-300 rounded focus:ring-primary focus:border-primary text-sm"
              placeholder={q.hint || ''}
            />
          </div>
        ))}
      </div>
      <button
        onClick={handleSubmit}
        disabled={loading}
        className="w-full mt-4 px-4 py-2 bg-primary text-white rounded hover:bg-blue-600 disabled:bg-gray-300"
      >
        {loading ? 'Generating...' : 'Generate Draft'}
      </button>
    </div>
  )
}

function DraftCard({ data, onCopy, onDownload }: any) {
  return (
    <div className="bg-white border rounded-lg p-4 max-w-4xl">
      <h3 className="font-semibold text-lg mb-2 flex items-center space-x-2">
        <CheckCircle className="text-green-500" />
        <span>Draft Generated</span>
      </h3>
      <div className="bg-gray-50 rounded p-4 max-h-96 overflow-y-auto mb-4">
        <ReactMarkdown className="prose prose-sm max-w-none">{data.draft}</ReactMarkdown>
      </div>
      <div className="flex space-x-2">
        <button
          onClick={() => onCopy(data.draft)}
          className="flex items-center space-x-2 px-4 py-2 border border-gray-300 rounded hover:bg-gray-50"
        >
          <Copy size={16} />
          <span>Copy</span>
        </button>
        <button
          onClick={() => onDownload(data.draft, `draft_${data.instance_id}.md`)}
          className="flex items-center space-x-2 px-4 py-2 border border-gray-300 rounded hover:bg-gray-50"
        >
          <Download size={16} />
          <span>Download .md</span>
        </button>
      </div>
    </div>
  )
}

function WebSearchCard({ data, onSearch, loading }: any) {
  if (!data.results) {
    return (
      <div className="bg-white border rounded-lg p-4 max-w-2xl">
        <button
          onClick={() => onSearch(data.query)}
          disabled={loading}
          className="w-full px-4 py-2 bg-purple-600 text-white rounded hover:bg-purple-700 disabled:bg-gray-300"
        >
          {loading ? 'Searching...' : 'Search Web for Templates'}
        </button>
      </div>
    )
  }

  return (
    <div className="bg-white border rounded-lg p-4 max-w-2xl">
      <h3 className="font-semibold mb-3">Web Search Results</h3>
      <div className="space-y-2">
        {data.results.map((result: any, idx: number) => (
          <div key={idx} className="border rounded p-3 hover:bg-gray-50">
            <p className="font-medium text-sm">{result.title}</p>
            <p className="text-xs text-gray-600 mt-1">{result.url}</p>
            <p className="text-xs text-gray-500 mt-1">
              Score: {(result.score * 100).toFixed(0)}%
            </p>
          </div>
        ))}
      </div>
      <p className="text-xs text-gray-500 mt-3">
        Note: Web search integration requires EXA_API_KEY configuration
      </p>
    </div>
  )
}
