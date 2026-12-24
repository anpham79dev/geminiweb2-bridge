/** Read Gemini's replies. */
;(() => {
  const { all, findButton } = geminiDom
  const lastQuestion = () => all('user-query').at(-1)
  const squash = (text) => text.replace(/\s+/g, '')

  /** JSON is shown as a folding tree, the complete text is in a hidden copy next to it. */
  const readCode = (block) =>
    (block.querySelector('pre.only-show-to-message-actions code') ?? block.querySelector('code'))?.textContent ?? ''

  /** Text in document order, with code blocks fenced. */
  function readText(content) {
    const parts = []
    const visit = (node) => {
      if (node.nodeType === Node.TEXT_NODE) parts.push(node.textContent)
      else if (node.nodeName === 'CODE-BLOCK') parts.push(`\n\`\`\`json\n${readCode(node)}\n\`\`\`\n`)
      else node.childNodes.forEach(visit)
    }
    visit(content)
    return parts.join('').trim()
  }

  /** The reply below the last question, undefined while there is none. */
  function lastReply() {
    const question = lastQuestion()
    const reply = all('model-response').at(-1)
    const follows = question && reply && question.compareDocumentPosition(reply) & Node.DOCUMENT_POSITION_FOLLOWING
    return follows ? reply : undefined
  }

  geminiPage.hasHistory = () => Boolean(lastQuestion())

  geminiPage.readReply = () => {
    const reply = lastReply()
    const content = reply?.querySelector('[id^="model-response-message-content"]')
    return {
      text: content ? readText(content) : '',
      complete: Boolean(reply?.querySelector('.response-footer.complete, message-actions')),
      generating: Boolean(findButton('stop')),
    }
  }

  /** Whether this message, or the file it was sent as, is the last question in the chat. */
  geminiPage.isLastQuestion = (text, attachment) => {
    const asked = squash(lastQuestion()?.textContent ?? '')
    return asked.includes(squash(text)) || asked.includes(attachment.replace(/\.\w+$/, ''))
  }
})()
