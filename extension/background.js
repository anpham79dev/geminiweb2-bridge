import { work } from './lib/worker.js'

// Chrome stops an idle extension. The alarm starts it again.
const keepAlive = () => chrome.alarms.create('keep-alive', { periodInMinutes: 0.5 })

chrome.runtime.onInstalled.addListener(keepAlive)
chrome.runtime.onStartup.addListener(keepAlive)
chrome.alarms.onAlarm.addListener(work)
chrome.storage.onChanged.addListener((changes, area) => {
  if (area === 'local' && changes.enabled?.newValue) work()
})
work()
