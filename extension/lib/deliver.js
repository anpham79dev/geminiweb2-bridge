/** Deliver one message: open the chat, check everything, send once, return the reply. */
import * as backend from './backend.js'
import { currentChat, markClean, openChat } from './chat.js'
import { BackendError, DeliveryError } from './errors.js'
import { chooseModel } from './model.js'
import { fileName, fillPrompt, pressSend, waitForChatUrl, waitUntilSendable } from './prompt.js'
import { saveReply, waitForReply } from './reply.js'
import { getSettings } from './settings.js'
import { waitFor } from './wait.js'

const HISTORY_MS = 20_000
// How far a message got. Kept in session storage because Chrome may stop the extension at any time.
const PREPARING = 'preparing'
const SENDING = 'sending'
const WAITING = 'waiting'

export async function deliver(message) {
  await run(message, message.collect ? WAITING : PREPARING, async () => {
    const chat = await openAccountChat(message.chat_url)
    if (message.collect) await collect(chat, message)
    else if (await send(chat, message)) await returnReply(chat, message)
  })
}

/** After Chrome stopped the extension: go on waiting, or report where it stopped. */
export async function finishInterrupted() {
  const { current } = await chrome.storage.session.get({ current: null })
  if (!current) return
  await run(current.message, current.stage, async () => {
    if (current.stage === PREPARING) throw new DeliveryError('layout', 'Chrome stopped the extension before sending')
    if (current.stage === SENDING) throw new DeliveryError('uncertain', 'Chrome stopped the extension while sending')
    await collect(await currentChat(), current.message)
  })
}

/** Run the steps and report a failure to the backend with whether the message may have been sent. */
async function run(message, stage, steps) {
  await setStage(message, stage)
  try {
    await steps()
  } catch (error) {
    if (error instanceof BackendError) throw error
    const { current } = await chrome.storage.session.get('current')
    const reason = error instanceof DeliveryError ? error.reason : 'layout'
    await backend.reportFailure(message.id, reason, current.stage !== PREPARING, error.message)
  } finally {
    await chrome.storage.session.remove('current')
  }
}

async function openAccountChat(url) {
  const { account } = await getSettings()
  if (!account) throw new DeliveryError('wrong_account', 'Choose the account in the extension popup first')
  const chat = await openChat(url, account.home)
  const { email } = await chat.waitReady()
  if (email !== account.email) throw new DeliveryError('wrong_account', 'The tab uses another account than the chosen one')
  if (url && !(await waitFor(() => chat.call('hasHistory'), HISTORY_MS))) {
    throw new DeliveryError('layout', 'The chat of this run could not be opened')
  }
  return chat
}

/** Returns whether the message was sent. */
async function send(chat, message) {
  await chooseModel(chat)
  if (!(await fillPrompt(chat, message))) return false
  await waitUntilSendable(chat)
  await setStage(message, SENDING)
  if (!(await backend.maySend(message.id))) return false
  await pressSend(chat)
  await backend.reportSent(message.id, await waitForChatUrl(chat))
  return true
}

/** Read the reply to a message sent earlier, but only if it really is the last one in the chat. */
async function collect(chat, message) {
  const isLast = () => chat.call('isLastQuestion', message.text, fileName(message))
  if (!(await waitFor(isLast, HISTORY_MS))) {
    throw new DeliveryError('uncertain', 'This message is not the last one in the chat')
  }
  await returnReply(chat, message)
}

async function returnReply(chat, message) {
  await setStage(message, WAITING)
  const text = await waitForReply(chat, message.id)
  if (text === null) return
  await saveReply(message.id, text, await waitForChatUrl(chat))
  await markClean()
}

const setStage = (message, stage) => chrome.storage.session.set({ current: { message, stage } })
