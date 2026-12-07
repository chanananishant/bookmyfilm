<script setup>
import { computed, inject } from 'vue'

defineProps({
  placement: {
    type: String,
    required: true,
  },
  orientation: {
    type: String,
    default: 'horizontal',
    validator: (value) => ['horizontal', 'vertical'].includes(value),
  },
})

const theme = inject('theme', null)
const isDarkMode = computed(() => theme?.isDarkMode?.value ?? false)
</script>

<template>
  <aside
    :data-ad-placement="placement"
    :data-ad-format="orientation"
    aria-label="Werbung"
    :class="[
      'grid place-items-center overflow-hidden rounded-lg border border-dashed text-center',
      orientation === 'vertical'
        ? 'min-h-[600px] w-40'
        : 'col-span-full min-h-[100px] w-full',
      isDarkMode
        ? 'border-slate-700 bg-slate-900/40 text-slate-500'
        : 'border-slate-300 bg-slate-100/60 text-slate-400',
    ]"
  >
    <span class="px-3 text-xs tracking-wide">Werbung</span>
  </aside>
</template>
