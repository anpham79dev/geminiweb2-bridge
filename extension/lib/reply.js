/** Wait for Gemini to finish and read its reply. */
import * as backend from './backend.js'
import { BackendError, DeliveryError } from './errors.js'
import { getSettings } from './settings.js'
import { sleep } from './wait.js'

const POLL_MS = 1000
const HEARTBEAT_MS = 10_000
const STUCK_MS = 60_000
const GIVE_UP_MS = 30 * 60_000
// Polls without change before the text counts as finished
const STABLE_POLLS = 3
const STABLE_POLLS_WITHOUT_MARKER = 30

/** The finished reply to the last question, null if it is not needed any more. */
export async function waitForReply(chat, id) {
  const start = Date.now()
  const progress = new Progress()
  let nextHeartbeat = 0
  while (Date.now() - start < GIVE_UP_MS) {
    if (Date.now() >= nextHeartbeat) {
      if (!(await isStillNeeded(id))) return null
      nextHeartbeat = Date.now() + HEARTBEAT_MS
    }
    const reply = await chat.call('readReply')
    if (progress.add(reply)) return reply.text
    if (progress.isStuck()) await chat.show()
    await sleep(POLL_MS)
  }
  throw new DeliveryError('slow', `No finished reply after 30 minutes. ${await chat.call('describePage')}`)
}

/** Keep the reply through a short backend outage. */
export async function saveReply(id, text, chatUrl) {
  for (;;) {
    try {
      return await backend.saveReply(id, text, chatUrl)
    } catch (error) {
      if (!(error instanceof BackendError) || error.status !== 0) throw error
      await sleep(5000)
      if (!(await getSettings()).enabled) throw error
    }
  }
}

async function isStillNeeded(id) {
  if (!(await getSettings()).enabled) return false
  try {
    return await backend.isWanted(id)
  } catch (error) {
    if (error instanceof BackendError && error.status === 0) return true
    throw error
  }
}

/** Decides from repeated readings whether a reply is complete. */
class Progress {
  #last = ''
  #same = 0
  #changedAt = Date.now()
  #shown = false

  add(reply) {
    const text = reply?.text ?? ''
    this.#same = text === this.#last ? this.#same + 1 : 0
    if (this.#same === 0) this.#changedAt = Date.now()
    this.#last = text
    if (!text || reply.generating) return false
    return this.#same >= (reply.complete ? STABLE_POLLS : STABLE_POLLS_WITHOUT_MARKER)
  }

  /** True once if nothing has changed for a while. */
  isStuck() {
    if (this.#shown || Date.now() - this.#changedAt < STUCK_MS) return false
    this.#shown = true
    return true
  }
}
