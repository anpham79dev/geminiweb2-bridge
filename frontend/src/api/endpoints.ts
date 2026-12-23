import { form, request } from './http'
import type { Project, ProjectDetail, PromptBundle, PromptKind, Stage } from './types'

export const fileUrl = (versionId: number, name: string) => `/api/versions/${versionId}/files/${name}`

export const api = {
  health: () => request<{ blender: string | null }>('GET', '/health'),
  projects: () => request<Project[]>('GET', '/projects'),
  createProject: (body: { name: string; prompt: string; kind: string }) => request<Project>('POST', '/projects', body),
  project: (id: number) => request<ProjectDetail>('GET', `/projects/${id}`),
  patch: (id: number, body: { stage?: Stage; locked_parts?: string[] }) =>
    request<ProjectDetail>('PATCH', `/projects/${id}`, body),
  uploadConcept: (id: number, file: File) =>
    request<ProjectDetail>('POST', `/projects/${id}/concepts`, form({ file })),
  uploadGlb: (id: number, file: File, height: number, triangles: number) =>
    request<ProjectDetail>(
      'POST',
      `/projects/${id}/glb`,
      form({ file, target_height: String(height), max_triangles: String(triangles) }),
    ),
  action: (id: number, name: 'skip-concept' | 'cancel' | 'reopen') =>
    request<ProjectDetail>('POST', `/projects/${id}/${name}`),
  prompt: (id: number, kind: PromptKind, versionId: number | null, note: string) => {
    const query = new URLSearchParams({ kind, note })
    if (versionId !== null) query.set('version_id', String(versionId))
    return request<PromptBundle>('GET', `/projects/${id}/prompt?${query}`)
  },
  reply: (id: number, kind: PromptKind, versionId: number | null, text: string) =>
    request<ProjectDetail>('POST', `/projects/${id}/replies`, { kind, version_id: versionId, text }),
  decide: (id: number, versionId: number, approved: boolean, note = '') =>
    request<ProjectDetail>('POST', `/projects/${id}/versions/${versionId}/decision`, { approved, note }),
}
