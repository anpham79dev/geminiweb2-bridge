<script lang="ts">
  import { fileUrl, type PromptBundle } from '../../api'

  let { attachments }: { attachments: PromptBundle['attachments'] } = $props()
</script>

<p>2. Drag these images into Gemini:</p>
<div class="thumbs">
  {#each attachments as item (item.file)}
    <a href={fileUrl(item.version_id, item.file)} download={item.file} title="Download {item.file}">
      <img src={fileUrl(item.version_id, item.file)} alt={item.file} />
    </a>
  {/each}
</div>
