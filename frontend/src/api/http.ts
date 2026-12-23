export class ApiError extends Error {
  constructor(
    message: string,
    readonly repairPrompt = '',
  ) {
    super(message)
  }
}

export async function request<T>(method: string, path: string, body?: unknown): Promise<T> {
  const response = await send(method, path, body)
  const data = await response.json().catch(() => null)
  if (!response.ok) throw new ApiError(errorMessage(data?.detail, response.status), data?.repair_prompt)
  return data as T
}

export function form(fields: Record<string, string | Blob>): FormData {
  const data = new FormData()
  for (const [key, value] of Object.entries(fields)) data.append(key, value)
  return data
}

async function send(method: string, path: string, body: unknown): Promise<Response> {
  const headers: Record<string, string> = { 'X-Studio-Client': '1' }
  let payload: BodyInit | undefined
  if (body instanceof FormData) {
    payload = body
  } else if (body !== undefined) {
    headers['Content-Type'] = 'application/json'
    payload = JSON.stringify(body)
  }
  try {
    return await fetch(`/api${path}`, { method, headers, body: payload })
  } catch {
    throw new ApiError('Could not connect to the backend')
  }
}

function errorMessage(detail: unknown, status: number): string {
  if (Array.isArray(detail)) return detail.map((d: { msg: string }) => d.msg).join('; ')
  return typeof detail === 'string' ? detail : `Server error (${status})`
}
