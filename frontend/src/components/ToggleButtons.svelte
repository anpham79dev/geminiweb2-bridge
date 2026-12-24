<script lang="ts" generics="T extends string">
  interface Props {
    options: { id: T; label: string; disabled?: boolean }[]
    value: T
    disabled?: boolean
    onselect: (id: T) => void
  }
  let { options, value, disabled = false, onselect }: Props = $props()
</script>

{#each options as option (option.id)}
  <button
    class={{ active: value === option.id }}
    aria-pressed={value === option.id}
    disabled={disabled || option.disabled}
    onclick={() => onselect(option.id)}
  >
    {option.label}
  </button>
{/each}
