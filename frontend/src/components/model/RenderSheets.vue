<script setup lang="ts">
import { fileUrl } from '../../api'

defineProps<{ versionId: number; sheets: string[] }>()
</script>

<template>
  <section class="card">
    <h2>Renders</h2>
    <a v-for="name in sheets" :key="name" :href="fileUrl(versionId, name)" target="_blank">
      <img class="sheet" :src="fileUrl(versionId, name)" :alt="name" loading="lazy" />
    </a>
  </section>
</template>
