<script setup lang="ts">
import { fileUrl, type PromptBundle } from '../../api'

defineProps<{ attachments: PromptBundle['attachments'] }>()
</script>

<template>
  <p>2. Drag these images into Gemini:</p>
  <div class="thumbs">
    <a
      v-for="item in attachments"
      :key="item.file"
      :href="fileUrl(item.version_id, item.file)"
      :download="item.file"
      :title="`Download ${item.file}`"
    >
      <img :src="fileUrl(item.version_id, item.file)" :alt="item.file" />
    </a>
  </div>
</template>
