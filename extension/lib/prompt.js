/** Put a prompt into the input box and send it once. */
import * as backend from './backend.js'
import { DeliveryError } from './errors.js'
import { waitFor } from './wait.js'

const INPUT_MS = 5000
const ATTACH_MS = 5000
const UPLOAD_MS = 60_000
const SEND_MS = 20_000
const CHAT_URL_MS = 15_000
const ATTACH_METHODS = ['paste', 'drop']

/** Used when a prompt is too long for the input box. */
export const fileName = (message) => `prompt-${message.id}.txt`

/** Returns false if the text does not fit, then the backend was asked for a shorter one. */
export async function fillPrompt(chat, message) {
  const { id, text } = message
  if (await putText(chat, text)) return true
  const accepted = await chat.call('measureAccepted', text)
  if (!accepted) throw new DeliveryError('layout', `The input box changed the text. ${await chat.call('describePage')}`)
  if (await attachPrompt(chat, fileName(message), text)) return true
  await backend.askShorter(id, accepted)
  return false
}

/** Press send. From here on the message may have been sent, so it is never repeated. */
export async function pressSend(chat) {
  await chat.call('pressSend')
  if (!(await waitFor(() => chat.call('isComposerEmpty'), SEND_MS))) {
    throw new DeliveryError('uncertain', `The text stayed in the input box. ${await chat.call('describePage')}`)
  }
}

/** A new chat gets its address shortly after the first message. */
export function waitForChatUrl(chat) {
  return waitFor(async () => {
    const url = await chat.url()
    return url && /\/app\/\w+$/.test(url) ? url : null
  }, CHAT_URL_MS)
}

export async function waitUntilSendable(chat) {
  if (!(await waitFor(() => chat.call('canSend'), UPLOAD_MS))) {
    throw new DeliveryError('layout', `The send button did not appear. ${await chat.call('describePage')}`)
  }
}

async function putText(chat, text) {
  await chat.call('setText', text)
  return waitFor(() => chat.call('hasText', text), INPUT_MS)
}

async function attachPrompt(chat, name, text) {
  await chat.call('setText', '')
  for (const method of ATTACH_METHODS) {
    await chat.call('attachText', name, text, method)
    if (await waitFor(() => chat.call('hasAttachment', name), ATTACH_MS)) {
      return putText(chat, `The whole message is in the attached file ${name}. Read all of it and do what it says.`)
    }
  }
  return false
}
