/** Shared by the scripts in this folder. They never wait, because Chrome slows down timers in hidden tabs. */
globalThis.geminiPage = {}
globalThis.geminiDom = {
  all: (selector, root = document) => [...root.querySelectorAll(selector)],
  isVisible: (element) => element.getClientRects().length > 0,
  isDisabled: (element) => element.disabled === true || element.getAttribute('aria-disabled') === 'true',
  textOf: (element) => (element?.innerText ?? '').replace(/\s+/g, ' ').trim(),

  /** Buttons are recognized by their icon, their labels depend on the display language. */
  findButton: (icon) =>
    geminiDom
      .all(`input-area-v2 button mat-icon[data-mat-icon-name="${icon}"]`)
      .map((element) => element.closest('button'))
      .find(geminiDom.isVisible),
}
