<script setup>
import { computed } from 'vue'

const props = defineProps({
  ageGroup: {
    type: [String, Number],
    default: '',
  },
})

const value = computed(() => String(props.ageGroup ?? '').trim())
const isTbc = computed(() => value.value.toUpperCase() === 'TBC')
const isChildren = computed(() => value.value === '0' || value.value === '0+')

const label = computed(() => {
  if (!value.value) return ''
  if (isTbc.value) return 'TBC'
  if (isChildren.value) return 'Kinder'
  if (/^\d+\+?$/.test(value.value)) {
    return `${value.value.replace(/\+$/, '')}+`
  }
  return value.value
})

const badgeClass = computed(() => {
  if (isChildren.value) return 'bg-green-600 text-white'
  if (isTbc.value) return 'bg-yellow-300 text-yellow-950'
  return 'bg-slate-800 text-white'
})
</script>

<template>
  <span
    v-if="label"
    class="inline-flex items-center rounded px-2 py-1 text-xs font-bold leading-none shadow-sm"
    :class="badgeClass"
    :title="isTbc ? 'TO BE Certified' : undefined"
    :aria-label="isTbc ? 'TBC, TO BE Certified' : label"
  >
    {{ label }}
  </span>
</template>
