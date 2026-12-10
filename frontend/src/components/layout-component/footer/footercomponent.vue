<script setup>
import { computed, inject } from 'vue'
import { RouterLink } from 'vue-router'

import logoTaglineLight from '../../../assets/images/logo-horizontal-tagline-de-light.svg'
import logoTaglineDark from '../../../assets/images/logo-horizontal-tagline-de-dark.svg'

const theme = inject('theme')
const isDarkMode = computed(() => theme?.isDarkMode?.value ?? false)
const year = new Date().getFullYear()
</script>

<template>
  <footer
    :class="[
      'shrink-0 border-t transition-colors duration-300',
      isDarkMode ? 'footer-dark border-slate-700/40 bg-slate-900' : 'footer-light border-slate-200 bg-white'
    ]"
  >
    <div class="mx-auto flex max-w-7xl items-center justify-between gap-4 px-4 py-3 text-sm">
      <RouterLink
        to="/"
        class="hidden shrink-0 sm:block"
        title="BookMyFilm – Startseite"
      >
        <img
          :src="isDarkMode ? logoTaglineDark : logoTaglineLight"
          alt="BookMyFilm – Alle Kinos auf einen Blick"
          class="h-8 w-auto"
        />
      </RouterLink>
      <div class="flex w-full items-center justify-between gap-6 sm:w-auto sm:justify-end">
        <p class="text-xs">&copy; {{ year }} Book My Film</p>
        <nav aria-label="Rechtliches">
          <RouterLink
            to="/impressum"
            class="footer-link rounded font-medium focus-visible:outline-2 focus-visible:outline-offset-4"
          >
            Impressum
          </RouterLink>
        </nav>
      </div>
    </div>
  </footer>
</template>

<style scoped>
.footer-light {
  color: #64748b;
}

.footer-dark {
  color: #94a3b8;
}

.footer-light .footer-link {
  color: #334155;
}

.footer-dark .footer-link {
  color: #e2e8f0;
}

.footer-light .footer-link:hover {
  color: #d08400;
}

.footer-dark .footer-link:hover {
  color: #ffc24d;
}
</style>
