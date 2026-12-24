import type { ActionStatus, AgentAction, AgentMode } from './api/agent'
import type { Stage, Status } from './api/types'

export const STAGES: { id: Stage; label: string }[] = [
  { id: 'blockout', label: 'Blockout' },
  { id: 'form', label: 'Form' },
  { id: 'detail', label: 'Detail' },
  { id: 'material', label: 'Material' },
]

export const STATUS_LABEL: Record<Status, string> = {
  draft: 'Waiting for concept',
  waiting_concept_approval: 'Concept awaiting approval',
  waiting_manual_input: 'Waiting for pasted reply',
  model_processing: 'Blender is building',
  waiting_model_approval: 'Model awaiting approval',
  completed: 'Completed',
  cancelled: 'Cancelled',
}

export const CONCEPT_STATUSES: Status[] = ['draft', 'waiting_concept_approval']
export const CLOSED_STATUSES: Status[] = ['completed', 'cancelled']

export const AGENT_MODES: { id: AgentMode; label: string }[] = [
  { id: 'ask', label: 'Ask' },
  { id: 'edit', label: 'Edit' },
]

export const ACTION_LABEL: Record<AgentAction['type'], string> = {
  list_files: 'List files',
  read_file: 'Read',
  search: 'Search',
  edit_file: 'Edit',
  create_file: 'Create',
  delete_file: 'Delete',
  run_command: 'Run command',
}

export const ACTION_STATUS_LABEL: Record<ActionStatus, string> = {
  pending: 'Awaiting approval',
  running: 'Running',
  done: 'Done',
  failed: 'Failed',
  rejected: 'Rejected',
  undone: 'Undone',
}
