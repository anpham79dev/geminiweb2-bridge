export type Stage = 'blockout' | 'form' | 'detail' | 'material'
export type PromptKind = 'concept' | 'initial' | 'revision' | 'critic'
export type Status =
  | 'draft'
  | 'waiting_concept_approval'
  | 'waiting_manual_input'
  | 'model_processing'
  | 'waiting_model_approval'
  | 'completed'
  | 'cancelled'

export interface Finding {
  level: 'error' | 'warning'
  code: string
  part_id: string
  message: string
}

export interface Report {
  metrics: { size: number[]; triangles: number; parts: { id: string; size: number[]; triangles: number }[] }
  findings: Finding[]
  sheets: string[]
}

export interface Version {
  id: number
  parent_id: number | null
  kind: 'concept' | 'model'
  number: number
  stage: Stage | ''
  status: 'building' | 'ready' | 'failed'
  scene: Record<string, unknown> | null
  report: Report | null
  score: number | null
  critic_score: number | null
  error: string | null
  approved: boolean
  created_at: string
}

export interface Step {
  id: number
  kind: 'initial' | 'revision' | 'critic'
  base_version_id: number | null
  result_version_id: number | null
  issues: { part_id: string; problem: string; fix: string }[]
  error: string | null
  created_at: string
}

export interface Project {
  id: number
  name: string
  prompt: string
  kind: 'hard' | 'organic'
  status: Status
  stage: Stage
  locked_parts: string[]
  updated_at: string
}

export interface ProjectDetail extends Project {
  versions: Version[]
  steps: Step[]
  best_version_id: number | null
  stalled: boolean
}

export interface PromptBundle {
  text: string
  attachments: { version_id: number; file: string }[]
}
