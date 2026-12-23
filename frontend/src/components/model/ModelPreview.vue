<script setup lang="ts">
import { computed, ref } from 'vue'
import { fileUrl, type Version } from '../../api'
import GlbViewer from './GlbViewer.vue'

const props = defineProps<{ version: Version; candidates: Version[]; canApprove: boolean }>()
defineEmits<{ approve: [] }>()

const compareId = ref<number | null>(null)
const others = computed(() => props.candidates.filter((v) => v.id !== props.version.id))
const compared = computed(() => others.value.find((v) => v.id === compareId.value))
</script>

<template>
  <section class="card">
    <div class="viewers">
      <figure v-for="v in compared ? [version, compared] : [version]" :key="v === version ? 'main' : 'compare'">
        <GlbViewer :url="fileUrl(v.id, 'model.glb')" />
        <figcaption>v{{ v.number }}</figcaption>
      </figure>
    </div>
    <div class="actions">
      <label v-if="others.length" class="inline">
        Compare with
        <select v-model="compareId">
          <option :value="null">None</option>
          <option v-for="v in others" :key="v.id" :value="v.id">v{{ v.number }}</option>
        </select>
      </label>
      <a class="button" :href="fileUrl(version.id, 'model.glb')" :download="`model_v${version.number}.glb`">Download GLB</a>
      <button v-if="canApprove" class="primary" @click="$emit('approve')">Approve v{{ version.number }}</button>
    </div>
  </section>
</template>
