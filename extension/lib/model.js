/** Select Carbon with High thinking, and check that the page shows both as selected. */
import { DeliveryError } from './errors.js'
import { sleep, waitFor } from './wait.js'

const ATTEMPTS = 2
const MENU_MS = 5000

export async function chooseModel(chat) {
  if (await chat.call('isModelShown')) return
  for (let attempt = 0; attempt < ATTEMPTS; attempt++) {
    await select(chat, 'carbon')
    await select(chat, 'high')
    const selected = (await isSelected(chat, 'carbon')) && (await isSelected(chat, 'high'))
    if (selected) return closeMenu(chat)
  }
  await fail(chat, 'Carbon with High thinking could not be selected.')
}

async function select(chat, option) {
  if (await isSelected(chat, option)) return
  await chat.call('clickOption', option)
  await sleep(500)
}

async function isSelected(chat, option) {
  const found = await openTo(chat, option)
  if (!found) await fail(chat, `The menu has no option for ${option}.`)
  if (found.disabled) await fail(chat, `The option for ${option} is not available.`)
  return found.checked
}

/** Open the menu, and the thinking submenu if the option is in there. */
async function openTo(chat, option) {
  if (!(await chat.call('isMenuOpen'))) await chat.call('clickPicker')
  if (!(await waitFor(() => chat.call('isMenuOpen'), MENU_MS))) await fail(chat, 'The model menu did not open.')
  const found = await chat.call('findOption', option)
  if (found || !(await chat.call('openSubmenu'))) return found
  return waitFor(() => chat.call('findOption', option), MENU_MS)
}

async function closeMenu(chat) {
  if (await chat.call('isMenuOpen')) await chat.call('clickPicker')
}

async function fail(chat, problem) {
  throw new DeliveryError('wrong_model', `${problem} ${await chat.call('describeMenu')}`)
}
