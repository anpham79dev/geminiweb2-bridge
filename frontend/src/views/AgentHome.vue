<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { agentApi, type AgentSession } from '../api/agent'
import SessionForm from '../components/agent/SessionForm.vue'
import { useAction } from '../composables/useAction'

const router = useRouter()
const { error, run } = useAction()
const sessions = ref<AgentSession[] | null>(null)
const recent = computed(() => [...new Set(sessions.value?.map((s) => s.workspace))])

const open = (session: AgentSession) => router.push(`/sessions/${session.id}`)

onMounted(() =>
  run(async () => {
    sessions.value = await agentApi.sessions()
  }),
)
</script>

<template>
  <div class="columns">
    <SessionForm :recent="recent" @created="open" />
    <section class="card">
      <h2>Sessions</h2>
      <p v-if="error" class="error" role="alert">{{ error }}</p>
      <p v-if="sessions && !sessions.length" class="muted">No sessions yet.</p>
      <ul class="plain">
        <li v-for="session in sessions" :key="session.id">
          <RouterLink :to="`/sessions/${session.id}`" class="row">
            <strong>{{ session.title }}</strong>
            <span class="muted">{{ session.workspace }}</span>
          </RouterLink>
        </li>
      </ul>
    </section>
  </div>
</template>
