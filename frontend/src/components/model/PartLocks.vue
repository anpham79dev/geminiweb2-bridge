<script setup lang="ts">
const props = defineProps<{ partIds: string[]; locked: string[]; disabled: boolean }>()
const emit = defineEmits<{ change: [locked: string[]] }>()

function toggle(id: string) {
  const next = new Set(props.locked)
  if (!next.delete(id)) next.add(id)
  emit('change', [...next])
}
</script>

<template>
  <section class="card">
    <h2>Lock finished parts</h2>
    <p class="muted">Gemini cannot change locked parts.</p>
    <div class="chips">
      <label v-for="id in partIds" :key="id">
        <input type="checkbox" :checked="locked.includes(id)" :disabled="disabled" @change="toggle(id)" />
        {{ id }}
      </label>
    </div>
  </section>
</template>
