/** The model menu. Model names are the same in every language, "High" is not. */
;(() => {
  const OPTIONS = { carbon: /\bcarbon\b/i, high: /(^|\s)(high|cao)(\s|$)/i }
  const PICKER = '[data-test-id="bard-mode-menu-button"]'
  const ITEMS = '.cdk-overlay-pane [role="menuitemradio"]'
  const { all, isDisabled, isVisible, textOf } = geminiDom

  const items = () => all(ITEMS).filter(isVisible)
  const findItem = (option) => items().find((item) => OPTIONS[option].test(textOf(item)))

  const findSubmenuTrigger = () =>
    all('.cdk-overlay-pane [value="thinking_level"], .cdk-overlay-pane [role="menuitem"][aria-haspopup]')
      .filter((item) => item.getAttribute('aria-haspopup') !== 'false')
      .find(isVisible)

  geminiPage.isModelShown = () => {
    const shown = textOf(document.querySelector(PICKER))
    return Object.values(OPTIONS).every((pattern) => pattern.test(shown))
  }

  geminiPage.clickPicker = () => document.querySelector(PICKER).click()
  geminiPage.isMenuOpen = () => items().length > 0
  geminiPage.clickOption = (option) => findItem(option).click()

  geminiPage.findOption = (option) => {
    const item = findItem(option)
    return item ? { checked: item.getAttribute('aria-checked') === 'true', disabled: isDisabled(item) } : null
  }

  geminiPage.openSubmenu = () => {
    const trigger = findSubmenuTrigger()
    if (trigger && trigger.getAttribute('aria-expanded') !== 'true') trigger.click()
    return Boolean(trigger)
  }

  geminiPage.describeMenu = () =>
    JSON.stringify({ picker: textOf(document.querySelector(PICKER)), options: all('.cdk-overlay-pane [role^="menuitem"]').map(textOf) })
})()
