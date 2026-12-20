<script setup>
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
</script>

<template>
  <aside
    :data-ad-placement="placement"
    :data-ad-format="orientation"
    aria-hidden="true"
    :class="[
      'grid',
      orientation === 'vertical'
        ? 'min-h-[600px] w-40'
        : 'col-span-full min-h-[100px] w-full',
    ]"
  />
</template>
