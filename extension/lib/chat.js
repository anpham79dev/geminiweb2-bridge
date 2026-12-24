/** The Gemini tab used by the extension, and calls to the functions in page/. */
import { DeliveryError } from './errors.js'
import { sleep, waitFor } from './wait.js'

const PAGE_FILES = ['dom', 'state', 'composer', 'model', 'replies'].map((name) => `page/${name}.js`)
const LOAD_MS = 60_000
const READY_MS = 30_000

/** Open a chat, or a new one without url. A tab left clean by the last message is used as it is. */
export async function openChat(url, home) {
  const { tabId, clean } = await chrome.storage.session.get({ tabId: null, clean: false })
  const tab = tabId === null ? null : await getTab(tabId)
  await chrome.storage.session.set({ clean: false })
  if (tab && clean && url && tab.url === url) return new Chat(tab.id)
  return load(tab, url ?? `${home}/app`)
}

export async function currentChat() {
  const { tabId } = await chrome.storage.session.get({ tabId: null })
  const tab = tabId === null ? null : await getTab(tabId)
  if (!tab) throw new DeliveryError('layout', 'The Gemini tab was closed')
  return new Chat(tab.id)
}

export const markClean = () => chrome.storage.session.set({ clean: true })

async function load(tab, url) {
  if (tab) await chrome.tabs.update(tab.id, { url })
  else tab = await openWindow(url)
  await sleep(500)
  await waitFor(async () => (await getTab(tab.id))?.status === 'complete', LOAD_MS)
  return new Chat(tab.id)
}

/** A window of its own keeps the page visible, Chrome slows down hidden pages. */
async function openWindow(url) {
  const window = await chrome.windows.create({ url, focused: false, width: 1100, height: 900 })
  const [tab] = window.tabs
  await chrome.storage.session.set({ tabId: tab.id })
  return tab
}

async function getTab(tabId) {
  try {
    return await chrome.tabs.get(tabId)
  } catch {
    return null
  }
}

export class Chat {
  constructor(tabId) {
    this.tabId = tabId
  }

  /** Run a function from page/ inside the tab. */
  async call(name, ...args) {
    const outcome = (await this.#run(name, args)) ?? (await this.#inject(), await this.#run(name, args))
    if (outcome?.error) throw new DeliveryError('layout', `${name}: ${outcome.error}`)
    return outcome?.value
  }

  /** The address without query, null once the tab has left Gemini (the extension cannot see other sites). */
  async url() {
    const tab = await getTab(this.tabId)
    if (!tab) throw new DeliveryError('layout', 'The Gemini tab was closed')
    return tab.url ? tab.url.split(/[?#]/)[0] : null
  }

  /** Wait until the page can be used. */
  async waitReady() {
    const state = await waitFor(async () => {
      if ((await this.url()) === null) throw new DeliveryError('signed_out', 'Gemini redirected the tab to another site')
      const found = await this.call('readState')
      return found.blocked || (found.ready && (found.email || found.signedOut)) ? found : null
    }, READY_MS)
    if (state?.blocked) throw new DeliveryError('blocked', 'Gemini shows a captcha or a warning')
    if (state?.signedOut) throw new DeliveryError('signed_out', 'Gemini asks to sign in')
    if (!state) throw new DeliveryError('layout', `The page did not become usable. ${await this.call('describePage')}`)
    return state
  }

  /** Bring the window to the front, for when Chrome has put the page to sleep. */
  async show() {
    const tab = await chrome.tabs.update(this.tabId, { active: true })
    await chrome.windows.update(tab.windowId, { focused: true })
  }

  async #inject() {
    await this.#execute({ files: PAGE_FILES })
  }

  /** Null if page/ is not loaded in the tab yet. */
  async #run(name, args) {
    const [{ result }] = await this.#execute({ func: callPage, args: [name, args] })
    return result
  }

  async #execute(script) {
    try {
      return await chrome.scripting.executeScript({ target: { tabId: this.tabId }, ...script })
    } catch (error) {
      const gone = (await this.url()) === null
      throw gone
        ? new DeliveryError('signed_out', 'Gemini redirected the tab to another site')
        : new DeliveryError('layout', `Could not use the Gemini tab: ${error.message}`)
    }
  }
}

/** Runs inside the tab. */
function callPage(name, args) {
  const page = globalThis.geminiPage
  if (!page) return null
  try {
    return { value: page[name](...args) ?? null }
  } catch (error) {
    return { error: String(error) }
  }
}
