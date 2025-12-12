import axios from 'axios'

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

export const uploadDocument = async (file: File) => {
  const formData = new FormData()
  formData.append('file', file)

  const response = await axios.post(`${API_BASE_URL}/api/upload`, formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  })

  return response.data
}

export const saveTemplate = async (data: {
  document_id: number
  title: string
  variables: any[]
  metadata: any
  body_md: string
}) => {
  const formData = new FormData()
  formData.append('document_id', data.document_id.toString())
  formData.append('title', data.title)
  formData.append('variables', JSON.stringify(data.variables))
  formData.append('metadata', JSON.stringify(data.metadata))
  formData.append('body_md', data.body_md)

  const response = await axios.post(`${API_BASE_URL}/api/templates`, formData)
  return response.data
}

export const getTemplates = async () => {
  const response = await api.get('/api/templates')
  return response.data
}

export const getTemplate = async (templateId: string) => {
  const response = await api.get(`/api/templates/${templateId}`)
  return response.data
}

export const matchTemplate = async (query: string) => {
  const formData = new FormData()
  formData.append('query', query)

  const response = await axios.post(`${API_BASE_URL}/api/chat/match`, formData)
  return response.data
}

export const generateQuestions = async (templateId: string, userQuery: string) => {
  const formData = new FormData()
  formData.append('template_id', templateId)
  formData.append('user_query', userQuery)

  const response = await axios.post(`${API_BASE_URL}/api/chat/questions`, formData)
  return response.data
}

export const generateDraft = async (templateId: string, userQuery: string, answers: any) => {
  const formData = new FormData()
  formData.append('template_id', templateId)
  formData.append('user_query', userQuery)
  formData.append('answers', JSON.stringify(answers))

  const response = await axios.post(`${API_BASE_URL}/api/chat/generate`, formData)
  return response.data
}

export const searchWebTemplates = async (query: string) => {
  const formData = new FormData()
  formData.append('query', query)

  const response = await axios.post(`${API_BASE_URL}/api/search/web`, formData)
  return response.data
}

export const bootstrapFromWeb = async (resultIndex: number, searchResults: any[]) => {
  const formData = new FormData()
  formData.append('result_index', resultIndex.toString())
  formData.append('search_results', JSON.stringify(searchResults))

  const response = await axios.post(`${API_BASE_URL}/api/search/bootstrap`, formData)
  return response.data
}

export const getInstances = async () => {
  const response = await api.get('/api/instances')
  return response.data
}

// UOIONHHC tracking
export default api
