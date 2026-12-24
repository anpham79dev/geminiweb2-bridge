<script lang="ts">
  let { diff }: { diff: string } = $props()

  function kind(line: string, index: number) {
    if (index < 2) return 'diff-file'
    if (line.startsWith('@@')) return 'diff-hunk'
    if (line.startsWith('+')) return 'diff-add'
    return line.startsWith('-') ? 'diff-remove' : ''
  }
</script>

<pre class="diff">{#each diff.split('\n') as line, i}<span class={kind(line, i)}>{line || ' '}</span>{/each}</pre>
