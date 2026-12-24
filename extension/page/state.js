/** Can the page be used, and by which account? */
;(() => {
  const EMAIL = /[\w.+-]+@[\w-]+(\.[\w-]+)+/
  const ACCOUNT = 'a[href*="accounts.google.com"][aria-label*="@"], header [aria-label*="@"], [role="banner"] [aria-label*="@"]'
  const SIGN_IN = 'a[href*="accounts.google.com/ServiceLogin"]'
  const CAPTCHA = 'form#captcha-form, iframe[src*="recaptcha"][src*="bframe"]'
  const { all, findButton, isVisible, textOf } = geminiDom

  const readEmail = () =>
    all(ACCOUNT)
      .map((element) => EMAIL.exec(element.getAttribute('aria-label'))?.[0].toLowerCase())
      .find(Boolean) ?? ''

  geminiPage.readState = () => ({
    ready: document.querySelector('rich-textarea .ql-editor') !== null,
    email: readEmail(),
    signedOut: !readEmail() && document.querySelector(SIGN_IN) !== null,
    blocked: location.pathname.startsWith('/sorry') || all(CAPTCHA).some(isVisible),
  })

  /** The address of this account's Gemini, for example https://gemini.google.com/u/1 */
  geminiPage.readHome = () => location.origin + (/^\/u\/\d+/.exec(location.pathname)?.[0] ?? '')

  /** For error reports: which parts were found, without any content. */
  geminiPage.describePage = () =>
    JSON.stringify({
      composer: all('rich-textarea .ql-editor').length,
      send: Boolean(findButton('arrow_upward')),
      stop: Boolean(findButton('stop')),
      picker: textOf(document.querySelector('[data-test-id="bard-mode-menu-button"]')),
      replies: all('model-response').length,
      account: Boolean(readEmail()),
      notice: textOf(all('mat-snack-bar-container, [role="alertdialog"], mat-dialog-container').find(isVisible)).slice(0, 300),
    })
})()
