<script setup>
import { ref, watch, computed, inject } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import api from '../api'
import AgeGroupBadge from '../components/AgeGroupBadge.vue'

const movies = ref([])
const route = useRoute()
const router = useRouter()

const theme = inject('theme')
const isDarkMode = computed(() => theme?.isDarkMode?.value ?? false)
const rolloutCity = 'München'

const searchQuery = computed(() => normalizeSearch(route.query.q))

async function loadMovies() {
  const res = await api.get('/movies', { params: { city: rolloutCity } })
  movies.value = res.data
}

watch(
  () => route.query.city,
  () => {
    loadMovies()
  },
  { immediate: true }
)

function slugForMovie(movie) {
  return movie.slug || slugifyFallback(movie.title)
}

function slugifyFallback(title) {
  return String(title)
    .toLowerCase()
    .normalize('NFKD')
    .replace(/[\u0300-\u036f]/g, '')
    .replace(/[^\w\s-]/g, '')
    .trim()
    .replace(/\s+/g, '-')
}

function goToMovie(movie) {
  const q = { ...route.query, city: rolloutCity }
  router.push({
    path: `/movie/${slugForMovie(movie)}`,
    query: q,
  })
}

function genreLabel(genres) {
  if (!genres || !String(genres).trim()) return ''
  return String(genres)
}

function normalizeSearch(value) {
  return String(value ?? '')
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .toLocaleLowerCase('de-DE')
    .trim()
}

function ageGroupSearchLabel(ageGroup) {
  const value = String(ageGroup ?? '').trim()
  if (!value) return ''
  if (value.toUpperCase() === 'TBC') return 'TBC'
  if (value === '0' || value === '0+') return 'Kinder'
  return /^\d+\+?$/.test(value)
    ? `${value.replace(/\+$/, '')}+`
    : value
}

const visibleMovies = computed(() => {
  const term = searchQuery.value
  if (!term) return movies.value

  return movies.value.filter((movie) => {
    const releaseDate = movie.release_date
      ? new Date(`${movie.release_date}T12:00:00`).toLocaleDateString('de-DE')
      : ''
    const searchableText = [
      movie.title,
      movie.rating,
      movie.rating != null ? `${movie.rating}/10` : '',
      genreLabel(movie.genres),
      ageGroupSearchLabel(movie.age_group),
      movie.release_date,
      releaseDate,
    ]
      .map(normalizeSearch)
      .join(' ')

    return searchableText.includes(term)
  })
})

</script>

<template>
  <div class="w-full max-w-7xl mx-auto px-2 sm:px-4 py-6">

    <div class="flex flex-col lg:flex-row gap-6">

      <div class="flex-1 min-w-0 w-full">
        <div
          class="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 xl:grid-cols-5 gap-x-4 gap-y-6 w-full min-w-0 pb-2"
        >
          <div
            v-for="movie in visibleMovies"
            :key="movie.id"
            class="cursor-pointer group min-w-0 text-left"
            @click="goToMovie(movie)"
          >
            <div class="relative w-full aspect-[9/16] rounded-lg overflow-hidden shadow-md ring-1 ring-black/10 bg-black">

              <img
                :src="movie.poster_url"
                width="180"
                height="320"
                alt=""
                class="w-full h-full object-cover block group-hover:opacity-95 transition-opacity"
              />

              <AgeGroupBadge
                :age-group="movie.age_group"
                class="absolute left-2 top-2"
              />

              <div
                v-if="movie.rating != null && movie.rating !== ''"
                class="absolute bottom-0 left-0 right-0 bg-black text-white text-[11px] sm:text-xs flex items-center px-2 py-1.5"
              >
                <span class="flex items-center gap-0.5 min-w-0">
                  <span class="text-red-500 shrink-0" aria-hidden="true">★</span>
                  <span class="font-medium truncate">{{ movie.rating }}/10</span>
                </span>
              </div>
            </div>

            <p 
              :class="[
                'mt-2 text-sm font-bold leading-snug line-clamp-2',
                isDarkMode ? 'text-slate-100' : 'text-slate-800'
              ]"
            >
              {{ movie.title }}
            </p>
            <p 
              v-if="movie.release_date" 
              :class="isDarkMode ? 'text-slate-400' : 'text-slate-600'"
            >
              Ab {{ new Date(movie.release_date).toLocaleDateString('de-DE') }}
            </p>
            <p
              v-if="genreLabel(movie.genres)"
              :class="[
                'mt-0.5 text-xs line-clamp-2',
                isDarkMode ? 'text-slate-400' : 'text-slate-600'
              ]"
            >
              {{ genreLabel(movie.genres) }}
            </p>
          </div>
        </div>

        <p
          v-if="movies.length && !visibleMovies.length"
          class="mt-6 text-center text-sm"
          :class="isDarkMode ? 'text-slate-400' : 'text-slate-600'"
        >
          Keine Filme für „{{ route.query.q }}“ gefunden.
        </p>

        <div 
          :class="[
            'my-10 text-center border p-6 rounded-xl',
            isDarkMode 
              ? 'border-slate-700/80 bg-slate-900/40' 
              : 'border-slate-200 bg-slate-100/50'
          ]"
        >
          <p :class="isDarkMode ? 'text-slate-500' : 'text-slate-400'">Ad Space</p>
        </div>
      </div>

      <div class="w-full lg:w-64 shrink-0 space-y-6 hidden lg:block">

        <div 
          :class="[
            'border p-6 text-center rounded-xl',
            isDarkMode 
              ? 'border-slate-700/80 bg-slate-900/40' 
              : 'border-slate-200 bg-slate-100/50'
          ]"
        >
          <p :class="isDarkMode ? 'text-slate-500' : 'text-slate-400'">Ad Space</p>
        </div>

        <div 
          :class="[
            'border p-6 text-center rounded-xl',
            isDarkMode 
              ? 'border-slate-700/80 bg-slate-900/40' 
              : 'border-slate-200 bg-slate-100/50'
          ]"
        >
          <p :class="isDarkMode ? 'text-slate-500' : 'text-slate-400'">Ad Space</p>
        </div>
      </div>

    </div>

  </div>
</template>
