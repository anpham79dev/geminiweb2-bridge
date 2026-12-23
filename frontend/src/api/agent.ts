import { request } from './http'

export type AgentMode = 'ask' | 'edit'
export type ActionStatus = 'pending' | 'running' | 'done' | 'failed' | 'rejected' | 'undone'

export interface AgentAction {
  id: number
  type: 'list_files' | 'read_file' | 'search' | 'edit_file' | 'create_file' | 'delete_file' | 'run_command'
  payload: { path?: string; text?: string; command?: string; reason?: string }
  status: ActionStatus
  result: string
  diff: string
}

export interface AgentTurn {
  id: number
  number: number
  user_message: string
  reply_status: 'continue' | 'question' | 'done' | null
  reply_message: string
  plan: string[]
  error: string | null
  actions: AgentAction[]
}

export interface AgentSession {
  id: number
  title: string
  workspace: string
  mode: AgentMode
  updated_at: string
}

export interface AgentSessionDetail extends AgentSession {
  state: 'waiting_reply' | 'reviewing' | 'waiting_user'
  turns: AgentTurn[]
}

const detail = (method: string, path: string, body?: unknown) =>
  request<AgentSessionDetail>(method, `/agent${path}`, body)

export const agentApi = {
  sessions: () => request<AgentSession[]>('GET', '/agent/sessions'),
  create: (body: { workspace: string; mode: AgentMode; message: string }) =>
    request<AgentSession>('POST', '/agent/sessions', body),
  session: (id: number) => detail('GET', `/sessions/${id}`),
  setMode: (id: number, mode: AgentMode) => detail('PATCH', `/sessions/${id}`, { mode }),
  send: (id: number, text: string) => detail('POST', `/sessions/${id}/messages`, { text }),
  prompt: (id: number, fresh: boolean) =>
    request<{ text: string }>('GET', `/agent/sessions/${id}/prompt?fresh=${fresh}`),
  reply: (id: number, text: string) => detail('POST', `/sessions/${id}/replies`, { text }),
  approveChanges: (id: number) => detail('POST', `/sessions/${id}/approve-changes`),
  approve: (actionId: number) => detail('POST', `/actions/${actionId}/approve`),
  reject: (actionId: number, reason: string) => detail('POST', `/actions/${actionId}/reject`, { reason }),
  undo: (actionId: number) => detail('POST', `/actions/${actionId}/undo`),
}
