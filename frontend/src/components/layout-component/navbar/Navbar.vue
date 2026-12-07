<script setup>
import { computed, inject } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'

import logoUrlLight from '../../../assets/images/bookmyfilm-light.png'
import logoUrlDark from '../../../assets/images/bookmyfilm-dark.png'

const route = useRoute()
const router = useRouter()

const theme = inject('theme')
const isDarkMode = computed(() => theme?.isDarkMode?.value ?? false)
const toggleTheme = () => theme?.toggleTheme?.()

const query = computed({
  get: () => (route.query.q ?? '') || '',
  set: (v) => {
    const next = { ...route.query }
    if (v) next.q = v
    else delete next.q
    router.replace({ query: next })
  },
})

const activeCity = 'München'

function submitSearch() {
  const search = String(query.value).trim()
  const nextQuery = { ...route.query }

  if (search) nextQuery.q = search
  else delete nextQuery.q

  if (route.path === '/') {
    router.replace({ path: '/', query: nextQuery })
  } else {
    router.push({
      path: '/',
      query: { ...nextQuery, city: nextQuery.city || activeCity },
    })
  }
}

const sunIcon = `<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="5"></circle><line x1="12" y1="1" x2="12" y2="3"></line><line x1="12" y1="21" x2="12" y2="23"></line><line x1="4.22" y1="4.22" x2="5.64" y2="5.64"></line><line x1="18.36" y1="18.36" x2="19.78" y2="19.78"></line><line x1="1" y1="12" x2="3" y2="12"></line><line x1="21" y1="12" x2="23" y2="12"></line><line x1="4.22" y1="19.78" x2="5.64" y2="18.36"></line><line x1="18.36" y1="5.64" x2="19.78" y2="4.22"></line></svg>`

const moonIcon = `<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"></path></svg>`
</script>

<template>
  <header
    :class="[
      'sticky top-0 z-50 border-b backdrop-blur-xl transition-all duration-300',
      isDarkMode
        ? 'border-slate-700/40 bg-slate-900/95 shadow-lg shadow-black/20'
        : 'border-slate-200 bg-white/95 shadow-sm'
    ]"
  >
    <div
      class="w-full max-w-7xl mx-auto px-3 sm:px-4 py-3 grid grid-cols-[minmax(0,1fr)_auto] items-center gap-x-3 gap-y-3 sm:grid-cols-[minmax(0,1fr)_minmax(0,4fr)_minmax(0,1fr)] sm:gap-x-5"
    >
      <RouterLink
        :to="{
          path: '/',
          query: { city: 'München' }
        }"
        :class="[
          'group col-start-1 row-start-1 justify-self-start rounded-lg focus:outline-none focus-visible:ring-2 focus-visible:ring-blue-500/90 focus-visible:ring-offset-2',
          isDarkMode ? 'focus-visible:ring-offset-slate-900' : 'focus-visible:ring-offset-white'
        ]"
        title="BookMyFilm — Startseite"
      >
        <img
          :src="isDarkMode ? logoUrlDark : logoUrlLight"
          alt="BookMyFilm"
          class="h-14 sm:h-24 md:h-28 w-auto object-contain drop-shadow-[0_2px_6px_rgba(0,0,0,0.4)]"
        />
      </RouterLink>

      <form
        class="col-span-2 row-start-2 min-w-0 w-full max-w-4xl justify-self-center sm:col-span-1 sm:col-start-2 sm:row-start-1"
        @submit.prevent="submitSearch"
      >
        <div class="flex items-center gap-2">
          <input
            v-model="query"
            type="text"
            placeholder="Filme oder Kinos suchen…"
            :class="[
              'w-full rounded-full border px-4 py-2.5 text-sm outline-none focus:ring-2 focus:ring-blue-500/50 focus:border-blue-500/40 transition-colors',
              isDarkMode
                ? 'border-slate-700 bg-slate-800 text-slate-100 placeholder:text-slate-500'
                : 'border-slate-200 bg-slate-50 text-slate-900 placeholder:text-slate-400'
            ]"
          />

          <button
            type="submit"
            :class="[
              'shrink-0 rounded-full px-4 py-2.5 text-sm font-semibold transition-colors',
              isDarkMode
                ? 'border border-slate-600 text-slate-300 hover:border-slate-500 hover:bg-slate-800'
                : 'border border-slate-300 text-slate-700 hover:border-slate-500 hover:bg-slate-100'
            ]"
          >
            Suchen
          </button>
        </div>
      </form>

      <button
        type="button"
        @click="toggleTheme"
        :class="[
          'col-start-2 row-start-1 justify-self-end rounded-full p-2.5 transition-colors sm:col-start-3',
          isDarkMode
            ? 'text-yellow-400 hover:bg-slate-800'
            : 'text-slate-600 hover:bg-slate-100'
        ]"
        :title="isDarkMode ? 'Light Mode' : 'Dark Mode'"
      >
        <span v-if="isDarkMode" v-html="sunIcon"></span>
        <span v-else v-html="moonIcon"></span>
      </button>

    </div>
  </header>
</template>
