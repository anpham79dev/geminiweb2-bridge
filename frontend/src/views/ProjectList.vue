<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { api, type Project } from '../api'
import ProjectForm from '../components/project/ProjectForm.vue'
import { useAction } from '../composables/useAction'
import { STATUS_LABEL } from '../constants'

const router = useRouter()
const { error, run } = useAction()
const projects = ref<Project[] | null>(null)

const open = (project: Project) => router.push(`/projects/${project.id}`)

onMounted(() =>
  run(async () => {
    projects.value = await api.projects()
  }),
)
</script>

<template>
  <div class="columns">
    <ProjectForm @created="open" />
    <section class="card">
      <h2>Models</h2>
      <p v-if="error" class="error" role="alert">{{ error }}</p>
      <p v-if="projects && !projects.length" class="muted">No models yet.</p>
      <ul class="plain">
        <li v-for="project in projects" :key="project.id">
          <RouterLink :to="`/projects/${project.id}`" class="row">
            <strong>{{ project.name }}</strong>
            <span class="tag">{{ STATUS_LABEL[project.status] }}</span>
          </RouterLink>
        </li>
      </ul>
    </section>
  </div>
</template>
