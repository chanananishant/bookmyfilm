<script setup>
import { computed, inject } from 'vue'

import logoTaglineLight from '../../../assets/images/logo-horizontal-tagline-de-light.svg'
import logoTaglineDark from '../../../assets/images/logo-horizontal-tagline-de-dark.svg'

const theme = inject('theme')
const isDarkMode = computed(() => theme?.isDarkMode?.value ?? false)
const year = new Date().getFullYear()
</script>

<template>
  <footer
    :class="[
      'mt-10 border-t transition-colors duration-300',
      isDarkMode ? 'border-slate-700/40 bg-slate-900/95' : 'border-slate-200 bg-white'
    ]"
  >
    <div
      class="w-full max-w-7xl mx-auto px-4 pt-8 pb-6 flex flex-col items-center gap-4 sm:flex-row sm:items-end sm:justify-between"
    >
      <img
        :src="isDarkMode ? logoTaglineDark : logoTaglineLight"
        alt="BookMyFilm – Alle Kinos auf einen Blick"
        class="h-10 w-auto"
      />
      <p :class="['text-xs', isDarkMode ? 'text-slate-500' : 'text-slate-400']">
        © {{ year }} Book My Film
      </p>
    </div>
  </footer>
</template>
