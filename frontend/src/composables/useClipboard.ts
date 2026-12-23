import { ref } from 'vue'

export function useClipboard() {
  const message = ref('')

  async function copy(text: string, done = 'Copied') {
    try {
      await navigator.clipboard.writeText(text)
      message.value = done
    } catch {
      message.value = 'The browser blocked the clipboard, copy from the box below'
    }
  }

  return { message, copy }
}
