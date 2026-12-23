<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { ModelStage } from '../../three/ModelStage'

const props = defineProps<{ url: string }>()
const host = ref<HTMLDivElement>()
const wireframe = ref(false)
const error = ref('')
let stage: ModelStage | undefined

async function load() {
  error.value = ''
  try {
    await stage?.load(props.url)
  } catch {
    error.value = 'Could not open the GLB file'
  }
}

onMounted(() => {
  try {
    stage = new ModelStage(host.value!)
  } catch {
    error.value = 'The browser does not support WebGL'
    return
  }
  load()
})
watch(() => props.url, load)
watch(wireframe, (enabled) => stage?.setWireframe(enabled))
onBeforeUnmount(() => stage?.dispose())
</script>

<template>
  <div class="viewer">
    <div ref="host" class="viewer-canvas" />
    <label class="viewer-toggle"><input v-model="wireframe" type="checkbox" /> Wireframe</label>
    <p v-if="error" class="error" role="alert">{{ error }}</p>
  </div>
</template>
