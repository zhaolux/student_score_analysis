import { http } from '../http'

export interface AIChatPayload {
  question: string
  use_rag: boolean
  provider: 'auto' | 'kimi' | 'openai' | 'local'
}

export interface AIChatResponse {
  answer: string
  provider: string
  rag_enabled: boolean
}

export async function chatWithAI(payload: AIChatPayload) {
  const { data } = await http.post<AIChatResponse>('/ai/chat', payload)
  return data
}
