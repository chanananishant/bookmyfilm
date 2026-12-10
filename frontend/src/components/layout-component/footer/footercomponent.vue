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