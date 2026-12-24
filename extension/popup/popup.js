import { Chat } from '../lib/chat.js'
import { getSettings, getStatus, saveSettings } from '../lib/settings.js'

const element = (id) => document.getElementById(id)

async function render() {
  const { enabled, account } = await getSettings()
  element('enabled').checked = enabled
  element('enabled').disabled = !account
  element('status').textContent = enabled ? await getStatus() : 'Off'
  element('account').textContent = account?.email ?? 'None yet. Choose one before switching on.'
}

/** The Gemini tab in front, or any other Gemini tab. */
async function findGeminiTab() {
  const tabs = await chrome.tabs.query({ url: 'https://gemini.google.com/*' })
  return tabs.find((tab) => tab.active) ?? tabs[0]
}

async function readAccount() {
  const tab = await findGeminiTab()
  if (!tab) throw new Error('Open Gemini in a tab first.')
  const chat = new Chat(tab.id)
  const { email } = await chat.call('readState')
  if (!email) throw new Error('No signed-in account found in the Gemini tab.')
  return { email, home: await chat.call('readHome') }
}

async function chooseAccount() {
  element('problem').textContent = ''
  try {
    await saveSettings({ account: await readAccount() })
  } catch (error) {
    element('problem').textContent = error.message
  }
}

element('choose').addEventListener('click', chooseAccount)
element('enabled').addEventListener('change', (event) => saveSettings({ enabled: event.target.checked }))
chrome.storage.onChanged.addListener(render)
render()
