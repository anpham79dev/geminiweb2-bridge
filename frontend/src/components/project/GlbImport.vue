<script setup lang="ts">
import { ref } from 'vue'
import { api, type ProjectDetail } from '../../api'
import { useAction } from '../../composables/useAction'

const props = defineProps<{ project: ProjectDetail }>()
const emit = defineEmits<{ updated: [project: ProjectDetail] }>()

const { busy, error, run } = useAction()
const file = ref<File | null>(null)
const height = ref(1)
const triangles = ref(100000)

function pick(event: Event) {
  file.value = (event.target as HTMLInputElement).files?.[0] ?? null
}

const submit = () =>
  run(async () => {
    if (file.value) emit('updated', await api.uploadGlb(props.project.id, file.value, height.value, triangles.value))
  })
</script>

<template>
  <form class="card" @submit.prevent="submit">
    <h2>Import GLB</h2>
    <p class="muted">Create the model in Tripo or Hunyuan 3D, then upload it. Blender will scale it, place it on the floor and reduce the polygon count.</p>
    <label>GLB file<input type="file" accept=".glb" required @change="pick" /></label>
    <label>Height (m)<input v-model.number="height" type="number" min="0.001" max="1000" step="any" required /></label>
    <label>Maximum triangles<input v-model.number="triangles" type="number" min="100" max="2000000" required /></label>
    <button class="primary" :disabled="busy || !file">Upload and process</button>
    <p v-if="error" class="error" role="alert">{{ error }}</p>
  </form>
</template>
