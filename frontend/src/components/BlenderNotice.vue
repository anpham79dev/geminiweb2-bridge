<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { api } from '../api'

const missing = ref(false)
onMounted(async () => {
  missing.value = await api.health().then((h) => !h.blender, () => false)
})
</script>

<template>
  <p v-if="missing" class="banner" role="alert">
    Blender mode needs Blender 4.5 LTS. Without it you can still create prompts but cannot build models.
  </p>
</template>
