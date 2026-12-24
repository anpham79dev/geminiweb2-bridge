/** Settings stay in this browser. The account email is never sent to the backend. */

/** account: { email, home } where home is the Gemini address of that account. */
export async function getSettings() {
  return chrome.storage.local.get({ enabled: false, account: null })
}

export const saveSettings = (values) => chrome.storage.local.set(values)

/** Shown in the popup. */
export const setStatus = (text) => chrome.storage.session.set({ status: text })
export const getStatus = async () => (await chrome.storage.session.get({ status: '' })).status
