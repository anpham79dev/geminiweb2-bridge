<script setup lang="ts">
import { computed, ref } from 'vue'
import { api, fileUrl, type ProjectDetail } from '../../api'
import { useAction } from '../../composables/useAction'
import { useClipboard } from '../../composables/useClipboard'

const props = defineProps<{ project: ProjectDetail }>()
const emit = defineEmits<{ updated: [project: ProjectDetail] }>()

const { busy, error, run } = useAction()
const { message, copy } = useClipboard()
const promptText = ref('')
const latest = computed(() => props.project.versions.filter((v) => v.kind === 'concept').at(-1))
const pending = computed(() => ['draft', 'waiting_concept_approval'].includes(props.project.status))
const canApprove = computed(() => latest.value && props.project.status === 'waiting_concept_approval')

const change = (action: () => Promise<ProjectDetail>) => run(async () => emit('updated', await action()))
const approve = () => change(() => api.decide(props.project.id, latest.value!.id, true))
const skip = () => change(() => api.action(props.project.id, 'skip-concept'))

const copyPrompt = () =>
  run(async () => {
    promptText.value = (await api.prompt(props.project.id, 'concept', null, '')).text
    await copy(promptText.value)
  })

function upload(event: Event) {
  const input = event.target as HTMLInputElement
  const file = input.files?.[0]
  input.value = ''
  if (file) change(() => api.uploadConcept(props.project.id, file))
}
</script>

<template>
  <section class="card">
    <h2>Concept</h2>
    <a v-if="latest" :href="fileUrl(latest.id, 'concept.png')" target="_blank">
      <img class="concept" :src="fileUrl(latest.id, 'concept.png')" :alt="`Concept v${latest.number}`" />
    </a>
    <template v-if="pending">
      <button :disabled="busy" @click="copyPrompt">Copy image prompt</button>
      <span class="muted" role="status"> {{ message }}</span>
      <textarea v-if="promptText" :value="promptText" readonly rows="4" class="code" aria-label="Image prompt" />
      <label>Upload image<input type="file" accept="image/png,image/jpeg,image/webp" @change="upload" /></label>
      <div class="actions">
        <button v-if="canApprove" class="primary" :disabled="busy" @click="approve">Approve concept v{{ latest!.number }}</button>
        <button :disabled="busy" @click="skip">Skip concept</button>
      </div>
    </template>
    <p v-else-if="!latest" class="muted">No concept used.</p>
    <p v-if="error" class="error" role="alert">{{ error }}</p>
  </section>
</template>
