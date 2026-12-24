import type { AgentSessionDetail } from './agent'
import { request } from './http'

/** A file that differs from the snapshot taken before the run. */
export interface ChangedFile {
  path: string
  status: 'A' | 'M' | 'D'
  diff: string
  by_gemini: boolean
}

const run = <T = AgentSessionDetail>(method: string, id: number, name: string, body?: unknown) =>
  request<T>(method, `/agent/sessions/${id}/run/${name}`, body)

export const autoApi = {
  stop: (id: number) => run('POST', id, 'stop'),
  unlock: (id: number) => run('POST', id, 'unlock'),
  resume: (id: number, sendAgain: boolean) => run('POST', id, 'resume', { send_again: sendAgain }),
  undoAll: (id: number) => run<{ kept: string[] }>('POST', id, 'undo'),
  changes: (id: number) => run<ChangedFile[]>('GET', id, 'changes'),
  restore: (id: number, paths: string[]) => run<ChangedFile[]>('POST', id, 'restore', { paths }),
  commands: (workspace: string) =>
    request<{ commands: string[] }>('GET', `/agent/commands?${new URLSearchParams({ workspace })}`),
  saveCommands: (workspace: string, commands: string[]) =>
    request<{ commands: string[] }>('PUT', '/agent/commands', { workspace, commands }),
  extension: () => request<{ online: boolean }>('GET', '/bridge/status'),
}
