<script setup lang="ts">
import { ref } from 'vue'

defineProps<{ busy: boolean; extra: boolean }>()
const emit = defineEmits<{ send: [text: string] }>()
const text = ref('')

function send() {
  emit('send', text.value)
  text.value = ''
}
</script>

<template>
  <form class="card" @submit.prevent="send">
    <label>
      {{ extra ? 'Add instructions before sending' : 'Send a follow-up' }}
      <textarea v-model.trim="text" rows="2" required />
    </label>
    <button :disabled="busy || !text">{{ extra ? 'Add to prompt' : 'Send' }}</button>
  </form>
</template>
