<script setup lang="ts">
import { agentApi, type AgentMode } from '../api/agent'
import ExchangePanel from '../components/agent/ExchangePanel.vue'
import MessageBox from '../components/agent/MessageBox.vue'
import TurnCard from '../components/agent/TurnCard.vue'
import { useAgentSession } from '../composables/useAgentSession'
import { AGENT_MODES } from '../constants'

const props = defineProps<{ id: number }>()
const { session, busy, error, pendingChanges, change, update } = useAgentSession(() => props.id)

const setMode = (mode: AgentMode) => change(() => agentApi.setMode(props.id, mode))
</script>

<template>
  <div class="conversation">
    <template v-if="session">
      <div class="heading">
        <div>
          <h1>{{ session.title }}</h1>
          <p class="muted">{{ session.workspace }}</p>
        </div>
        <button
          v-for="mode in AGENT_MODES"
          :key="mode.id"
          :class="{ active: session.mode === mode.id }"
          :aria-pressed="session.mode === mode.id"
          :disabled="busy || session.state === 'reviewing'"
          @click="setMode(mode.id)"
        >
          {{ mode.label }}
        </button>
      </div>
      <TurnCard
        v-for="turn in session.turns"
        :key="turn.id"
        :turn="turn"
        :busy="busy"
        @approve="(action) => change(() => agentApi.approve(action))"
        @reject="(action, reason) => change(() => agentApi.reject(action, reason))"
        @undo="(action) => change(() => agentApi.undo(action))"
      />
      <button
        v-if="pendingChanges.length > 1"
        class="primary"
        :disabled="busy"
        @click="change(() => agentApi.approveChanges(id))"
      >
        Apply all {{ pendingChanges.length }} file changes
      </button>
      <ExchangePanel v-if="session.state === 'waiting_reply'" :session="session" @updated="update" />
      <MessageBox
        v-if="session.state !== 'reviewing'"
        :busy="busy"
        :extra="session.state === 'waiting_reply'"
        @send="(text) => change(() => agentApi.send(id, text))"
      />
    </template>
    <p v-if="error" class="error" role="alert">{{ error }}</p>
  </div>
</template>
