/** The backend on this machine decides what is sent and when. */
import { BackendError } from './errors.js'

export const BACKEND = 'http://127.0.0.1:8787'
const TIMEOUT_MS = 28_000

export const next = async () => (await post('/next')).message
export const isWanted = async (id) => (await post(`/messages/${id}/heartbeat`)).wanted
export const reportSent = (id, chatUrl) => post(`/messages/${id}/progress`, { status: 'sent', chat_url: chatUrl })
export const saveReply = (id, text, chatUrl) => post(`/messages/${id}/reply`, { text, chat_url: chatUrl })
export const askShorter = (id, limit) => post(`/messages/${id}/too-long`, { limit })
export const reportFailure = (id, reason, sent, detail) =>
  post(`/messages/${id}/failure`, { reason, sent, detail: detail.slice(0, 5000) })

/** False if the run was stopped meanwhile, then nothing may be sent. */
export async function maySend(id) {
  try {
    await post(`/messages/${id}/progress`, { status: 'sending' })
    return true
  } catch (error) {
    if (error instanceof BackendError && error.status === 409) return false
    throw error
  }
}

async function post(path, body) {
  const response = await send(path, body)
  if (!response.ok) throw new BackendError(response.status, `Backend error ${response.status}: ${await response.text()}`)
  return response.status === 204 ? null : response.json()
}

async function send(path, body) {
  try {
    return await fetch(`${BACKEND}/api/bridge${path}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'X-Studio-Client': '1' },
      body: body && JSON.stringify(body),
      signal: AbortSignal.timeout(TIMEOUT_MS),
    })
  } catch {
    throw new BackendError(0, 'Could not connect to the backend')
  }
}
