/** Take messages from the backend, one at a time, while the extension is switched on. */
import * as backend from './backend.js'
import { deliver, finishInterrupted } from './deliver.js'
import { getSettings, setStatus } from './settings.js'
import { sleep } from './wait.js'

const RETRY_MS = 5000
let working = false

export async function work() {
  if (working) return
  working = true
  try {
    while ((await getSettings()).enabled) await step()
  } finally {
    working = false
  }
}

async function step() {
  try {
    await finishInterrupted()
    await setStatus('Connected, waiting for work')
    const message = await backend.next()
    if (!message) return
    await setStatus('Working on a message')
    await deliver(message)
  } catch (error) {
    await setStatus(error.message)
    await sleep(RETRY_MS)
  }
}
