<script lang="ts">
  let { diff }: { diff: string } = $props()

  const lines = $derived(diff.split('\n'))
  // Everything above the first hunk names the file
  const firstHunk = $derived(lines.findIndex((line) => line.startsWith('@@')))

  function kind(line: string, index: number) {
    if (index < firstHunk) return 'diff-file'
    if (line.startsWith('@@')) return 'diff-hunk'
    if (line.startsWith('+')) return 'diff-add'
    return line.startsWith('-') ? 'diff-remove' : ''
  }
</script>

<pre class="diff">{#each lines as line, i}<span class={kind(line, i)}>{line || ' '}</span>{/each}</pre>
