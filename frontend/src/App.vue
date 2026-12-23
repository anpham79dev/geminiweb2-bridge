<script setup lang="ts">
import { useRoute } from 'vue-router'
import BlenderNotice from './components/BlenderNotice.vue'

const route = useRoute()
</script>

<template>
  <header class="topbar">
    <strong>Gemini Bridge</strong>
    <nav>
      <RouterLink to="/" :class="{ current: !route.meta.blender }">Agent code</RouterLink>
      <RouterLink to="/blender" :class="{ current: route.meta.blender }">Blender</RouterLink>
    </nav>
  </header>
  <BlenderNotice v-if="route.meta.blender" />
  <main><RouterView /></main>
</template>
