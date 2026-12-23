<script setup lang="ts">
import { reactive } from 'vue'
import { api, type Project } from '../../api'
import { useAction } from '../../composables/useAction'

const emit = defineEmits<{ created: [project: Project] }>()
const { busy, error, run } = useAction()
const draft = reactive({ name: '', prompt: '', kind: 'hard' })

const create = () => run(async () => emit('created', await api.createProject(draft)))
</script>

<template>
  <form class="card" @submit.prevent="create">
    <h2>New model</h2>
    <label>Name<input v-model.trim="draft.name" required maxlength="120" placeholder="Upholstered wooden chair" /></label>
    <label>
      Requirements
      <textarea
        v-model.trim="draft.prompt"
        required
        rows="5"
        maxlength="5000"
        placeholder="Oak dining chair, curved tapered legs, beige fabric cushion, 85 cm high, 48 cm wide"
      />
    </label>
    <label>
      Type
      <select v-model="draft.kind">
        <option value="hard">Hard surface: Gemini describes, Blender builds</option>
        <option value="organic">Organic: upload a GLB from Tripo or Hunyuan</option>
      </select>
    </label>
    <button class="primary" :disabled="busy">Create</button>
    <p v-if="error" class="error" role="alert">{{ error }}</p>
  </form>
</template>
