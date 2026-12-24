export class Clipboard {
  message = $state('')

  copy = async (text: string, done = 'Copied') => {
    try {
      await navigator.clipboard.writeText(text)
      this.message = done
    } catch {
      this.message = 'The browser blocked the clipboard, copy from the box below'
    }
  }
}
