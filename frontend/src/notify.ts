import type { AgentSessionDetail } from './api/agent'
import { RUN_STATUS_LABEL } from './constants'

/** Browsers only ask after a click, so call this from a button. */
export function allowNotifications() {
  if ('Notification' in window && Notification.permission === 'default') void Notification.requestPermission()
}

/** Tell the user that a run has ended. */
export function notify(session: AgentSessionDetail) {
  if (!session.run || !('Notification' in window) || Notification.permission !== 'granted') return
  const notification = new Notification(RUN_STATUS_LABEL[session.run.status], { body: session.title })
  notification.onclick = () => window.focus()
}
