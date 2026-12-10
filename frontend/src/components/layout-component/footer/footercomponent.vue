<<<<<<< HEAD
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
      <div class="flex flex-col items-center gap-1 sm:items-end">
        <a
          href="https://bookmyfilm.de/impressum"
          :class="[
            'text-sm font-medium transition-colors',
            isDarkMode ? 'text-slate-300! hover:text-[#FFC24D]!' : 'text-slate-700! hover:text-[#D08400]!'
          ]"
        >
          Impressum
        </a>
        <p :class="['text-xs', isDarkMode ? 'text-slate-500' : 'text-slate-400']">
          © {{ year }} Book My Film
        </p>
      </div>
    </div>
  </footer>
</template>
=======
<script setup>
import { computed, inject } from 'vue'
import { RouterLink } from 'vue-router'

const theme = inject('theme')
const isDarkMode = computed(() => theme?.isDarkMode?.value ?? false)
const year = new Date().getFullYear()
</script>

<template>
  <footer
    :class="[
      'border-t transition-colors duration-300',
      isDarkMode ? 'footer-dark border-slate-700/40 bg-slate-900' : 'footer-light border-slate-200 bg-white'
    ]"
  >
    <div class="mx-auto flex max-w-7xl flex-col items-center gap-3 px-4 py-6 text-sm sm:flex-row sm:justify-between">
      <p>&copy; {{ year }} bookmyfilm.de</p>
      <nav aria-label="Rechtliches">
        <RouterLink to="/impressum" class="footer-link rounded focus-visible:outline-2 focus-visible:outline-offset-4">
          Impressum
        </RouterLink>
      </nav>
    </div>
  </footer>
</template>

<style scoped>
.footer-light {
  color: #475569;
}

.footer-dark {
  color: #cbd5e1;
}

.footer-light .footer-link {
  color: #334155;
}

.footer-dark .footer-link {
  color: #e2e8f0;
}

.footer-link:hover {
  text-decoration: underline;
}
</style>
>>>>>>> master
