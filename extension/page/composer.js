/** The input box and the send button. */
;(() => {
  const { all, findButton, isDisabled, isVisible } = geminiDom

  function editor() {
    const found = document.querySelector('rich-textarea .ql-editor')
    if (!found) throw new Error('The input box is missing')
    return found
  }

  const splitLines = (text) => text.split(/\r\n|\r|\n/)
  const normalize = (line) => line.replace(/\u00a0/g, ' ')
  const readLines = () => [...editor().children].map((line) => normalize(line.textContent))

  function toParagraph(line) {
    const paragraph = document.createElement('p')
    paragraph.append(line || document.createElement('br'))
    return paragraph
  }

  /** Written line by line. Pasting would turn lines such as "- a" into formatted lists. */
  geminiPage.setText = (text) => editor().replaceChildren(...splitLines(text).map(toParagraph))

  geminiPage.hasText = (text) => {
    const wanted = splitLines(text)
    const lines = readLines()
    return lines.length === wanted.length && wanted.every((line, i) => normalize(line) === lines[i])
  }

  /** The number of characters kept if the box cut the end off, otherwise 0. */
  geminiPage.measureAccepted = (text) => {
    const accepted = readLines().join('\n')
    const wanted = splitLines(text).map(normalize).join('\n')
    return accepted.length < wanted.length && wanted.startsWith(accepted) ? accepted.length : 0
  }

  geminiPage.isComposerEmpty = () => editor().textContent.trim() === ''

  geminiPage.attachText = (name, text, method) => {
    const data = new DataTransfer()
    data.items.add(new File([text], name, { type: 'text/plain' }))
    const options = { bubbles: true, cancelable: true }
    editor().focus()
    if (method === 'paste') {
      editor().dispatchEvent(new ClipboardEvent('paste', { ...options, clipboardData: data }))
    } else {
      for (const type of ['dragenter', 'dragover', 'drop']) {
        editor().dispatchEvent(new DragEvent(type, { ...options, dataTransfer: data }))
      }
    }
  }

  /** The name may be shown without its extension or only as a label. */
  geminiPage.hasAttachment = (name) => {
    const stem = name.replace(/\.\w+$/, '')
    return all('input-area-v2 *').some(
      (element) =>
        !element.closest('.ql-editor') &&
        [element.childElementCount ? '' : element.textContent, element.getAttribute('aria-label'), element.title].some((text) =>
          text?.includes(stem),
        ),
    )
  }

  const isUploading = () => all('input-area-v2 [role="progressbar"]').some(isVisible)

  geminiPage.canSend = () => {
    const button = findButton('arrow_upward')
    return Boolean(button) && !isDisabled(button) && !isUploading()
  }

  geminiPage.pressSend = () => findButton('arrow_upward').click()
})()
