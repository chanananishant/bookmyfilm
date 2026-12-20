<script setup>
import { ref, watch, computed, inject } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import api from '../api'
import AgeGroupBadge from '../components/AgeGroupBadge.vue'
import AdBanner from '../components/AdBanner.vue'
import { track } from '../analytics'

const movies = ref([])
const route = useRoute()
const router = useRouter()

const theme = inject('theme')
const isDarkMode = computed(() => theme?.isDarkMode?.value ?? false)
const rolloutCity = 'München'

const searchQuery = computed(() => normalizeSearch(route.query.q))

async function loadMovies() {
  const res = await api.get('/movies', { params: { city: rolloutCity, upcoming: 1 } })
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
  track('select_movie', { movie_id: movie.id, movie_title: movie.title })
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

const adIntervals = [
  { interval: 4, visibilityClass: 'sm:hidden' },
  { interval: 6, visibilityClass: 'hidden sm:grid md:hidden' },
  { interval: 8, visibilityClass: 'hidden md:grid xl:hidden' },
  { interval: 10, visibilityClass: 'hidden xl:grid' },
]

const gridItems = computed(() => {
  const items = []

  visibleMovies.value.forEach((movie, index) => {
    items.push({ type: 'movie', key: `movie-${movie.id}`, movie })

    const movieCount = index + 1
    if (movieCount === visibleMovies.value.length) return

    adIntervals.forEach(({ interval, visibilityClass }) => {
      if (movieCount % interval === 0) {
        items.push({
          type: 'ad',
          key: `in-feed-${interval}-${movieCount}`,
          placement: `in-feed-${interval}`,
          visibilityClass,
        })
      }
    })
  })

  return items
})

</script>

<template>
  <div
    class="mx-auto grid w-full max-w-[1600px] grid-cols-1 items-start gap-6 px-2 py-6 sm:px-4 xl:grid-cols-[160px_minmax(0,1fr)_160px]"
  >
    <div class="hidden xl:block">
      <AdBanner placement="desktop-left-rail" orientation="vertical" />
    </div>

    <main class="mx-auto w-full max-w-6xl min-w-0">
      <div class="mb-6">
        <h1
          :class="[
            'text-2xl! sm:text-3xl! font-bold tracking-tight leading-tight!',
            isDarkMode ? 'text-slate-100' : 'text-[#1E1A16]'
          ]"
        >
          Alle Kinos auf einen Blick
        </h1>
        <p
          :class="[
            'mt-1 text-sm sm:text-base',
            isDarkMode ? 'text-slate-400' : 'text-[#5A6275]'
          ]"
        >
          Aktuelle Filme und Spielzeiten in
          <span
            :class="[
              'font-semibold',
              isDarkMode ? 'text-[#FFC24D]' : 'text-[#D08400]'
            ]"
          >{{ rolloutCity }}</span>
        </p>
      </div>

      <AdBanner
        class="mb-6 xl:hidden"
        placement="mobile-top"
      />

      <div
        class="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 xl:grid-cols-5 gap-x-4 gap-y-6 w-full min-w-0 pb-2"
      >
        <template v-for="item in gridItems" :key="item.key">
          <AdBanner
            v-if="item.type === 'ad'"
            :placement="item.placement"
            :class="item.visibilityClass"
          />

          <div
            v-else
            class="cursor-pointer group min-w-0 text-left"
            @click="goToMovie(item.movie)"
          >
            <div class="relative w-full aspect-[9/16] rounded-lg overflow-hidden shadow-md ring-1 ring-black/10 bg-black">
              <img
                :src="item.movie.poster_url"
                width="180"
                height="320"
                alt=""
                class="w-full h-full object-cover block group-hover:opacity-95 transition-opacity"
              />

              <AgeGroupBadge
                :age-group="item.movie.age_group"
                class="absolute left-2 top-2"
              />

              <div
                v-if="item.movie.rating != null && item.movie.rating !== ''"
                class="absolute bottom-0 left-0 right-0 bg-black text-white text-[11px] sm:text-xs flex items-center px-2 py-1.5"
              >
                <span class="flex items-center gap-0.5 min-w-0">
                  <span class="text-red-500 shrink-0" aria-hidden="true">★</span>
                  <span class="font-medium truncate">{{ item.movie.rating }}/10</span>
                </span>
              </div>
            </div>

            <p
              :class="[
                'mt-2 text-sm font-bold leading-snug line-clamp-2',
                isDarkMode ? 'text-slate-100' : 'text-slate-800'
              ]"
            >
              {{ item.movie.title }}
            </p>
            <p
              v-if="item.movie.release_date"
              :class="isDarkMode ? 'text-slate-400' : 'text-slate-600'"
            >
              Ab {{ new Date(item.movie.release_date).toLocaleDateString('de-DE') }}
            </p>
            <p
              v-if="genreLabel(item.movie.genres)"
              :class="[
                'mt-0.5 text-xs line-clamp-2',
                isDarkMode ? 'text-slate-400' : 'text-slate-600'
              ]"
            >
              {{ genreLabel(item.movie.genres) }}
            </p>
          </div>
        </template>
      </div>

      <p
        v-if="movies.length && !visibleMovies.length"
        class="mt-6 text-center text-sm"
        :class="isDarkMode ? 'text-slate-400' : 'text-slate-600'"
      >
        Keine Filme für „{{ route.query.q }}“ gefunden.
      </p>
    </main>

    <div class="hidden xl:block">
      <AdBanner placement="desktop-right-rail" orientation="vertical" />
    </div>
  </div>
</template>
