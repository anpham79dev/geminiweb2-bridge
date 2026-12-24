import type { ActionStatus, AgentAction, AgentMode, RunStatus } from './api/agent'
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
  { id: 'auto', label: 'Auto' },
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
  skipped: 'Skipped',
  undone: 'Undone',
}

export const FILE_CHANGES: AgentAction['type'][] = ['edit_file', 'create_file', 'delete_file']

export const FILE_STATUS_LABEL = { A: 'added', M: 'modified', D: 'deleted' }

export const RUN_STATUS_LABEL: Record<RunStatus, string> = {
  running: 'Working',
  paused: 'Paused',
  locked: 'Locked after a warning',
  stopped: 'Stopped',
  done: 'Done',
}

/** Why a run paused or stopped, and what to do about it. */
export const RUN_REASON: Record<string, string> = {
  user: 'You stopped this run.',
  question: 'Gemini needs an answer from you. Reply below.',
  limit: 'The limit of messages for one run was reached. Send a follow-up to go on.',
  same_failure: 'The same command failed 3 times in a row with the same result.',
  bad_json: 'Gemini returned broken JSON even after two requests to fix it.',
  refused: 'Gemini refused to do the task.',
  quota: 'The Gemini quota seems to be used up. Resume when it is available again.',
  unknown_reply: 'Gemini replied with something the tool does not understand, so nothing more was sent.',
  blocked: 'Gemini shows a captcha or a warning. Look at the Gemini tab yourself before unlocking.',
  signed_out: 'Gemini asks to sign in. Sign in yourself before unlocking.',
  wrong_account: 'The Gemini tab does not use the chosen account. Check the extension popup.',
  wrong_model: 'Carbon with High thinking could not be selected, so nothing was sent.',
  layout: 'The Gemini page did not work as expected.',
  uncertain: 'It is not certain whether the last message was sent.',
  slow: 'Gemini has not finished its reply in time.',
  too_long: 'The prompt is too long for Gemini, even after shortening.',
  extension_lost: 'The Chrome extension is not connected.',
  restarted: 'The backend was restarted during this run.',
  internal: 'Unexpected error in the backend.',
}
