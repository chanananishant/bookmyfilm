<script setup>
import { ref, computed, watch, inject } from 'vue'
import { useRoute } from 'vue-router'
import api from '../api'
import AgeGroupBadge from '../components/AgeGroupBadge.vue'
import { setPageMeta, shorten } from '../seo'
import { track } from '../analytics'

const route = useRoute()
const movie = ref(null)
const theme = inject('theme')
const isDarkMode = computed(() => theme?.isDarkMode?.value ?? false)
/** null shows all returned dates */
const selectedDate = ref(null)

function localDateISO(d) {
  const y = d.getFullYear()
  const m = String(d.getMonth() + 1).padStart(2, '0')
  const day = String(d.getDate()).padStart(2, '0')
  return `${y}-${m}-${day}`
}

const dateChips = computed(() => {
  if (!movie.value?.showtimes_by_date) return []
  const today = new Date()
  const tomorrow = new Date(today)
  tomorrow.setDate(tomorrow.getDate() + 1)
  const todayIso = localDateISO(today)
  const tomorrowIso = localDateISO(tomorrow)

  return movie.value.showtimes_by_date.map(({ date }) => {
    const showDate = new Date(`${date}T12:00:00`)
    let label = showDate.toLocaleDateString('de-DE', {
      weekday: 'short',
      day: 'numeric',
      month: 'short',
    })

    if (date === todayIso) label = 'Heute'
    else if (date === tomorrowIso) label = 'Morgen'

    return { iso: date, label }
  })
})

async function loadMovie() {
  selectedDate.value = null
  const params = {}
  params.city = 'München'
  const res = await api.get(`/movies/${route.params.title}`, { params })
  movie.value = res.data
  updateMeta(res.data)
}

function updateMeta(m) {
  const start = m.release_date
    ? `Ab ${new Date(`${m.release_date}T12:00:00`).toLocaleDateString('de-DE')} im Kino. `
    : ''
  const genres = m.genres ? `${m.genres}. ` : ''
  const description = m.synopsis
    ? shorten(`${m.title}: Spielzeiten in München. ${m.synopsis}`)
    : shorten(`${m.title}: alle Spielzeiten und Kinos in München. ${start}${genres}`)

  setPageMeta({
    title: `${m.title} – Spielzeiten in München | bookmyfilm`,
    description,
    path: `/movie/${encodeURIComponent(m.slug || route.params.title)}`,
    image: m.poster_url || undefined,
  })
}

watch(
  () => [route.params.title, route.query.city],
  () => {
    loadMovie()
  },
  { immediate: true }
)

const filteredByDate = computed(() => {
  if (!movie.value?.showtimes_by_date) return []
  const rows = movie.value.showtimes_by_date
  if (!selectedDate.value) return rows
  return rows.filter((r) => r.date === selectedDate.value)
})

function trackShowtimeClick(show, theater, date) {
  const base = {
    movie_title: movie.value?.title,
    theater_name: theater,
    show_date: date,
    show_time: show.start_time,
  }
  track('click_showtime', { ...base, screen: show.screen, language: show.language })
  track('click_booking', { ...base, booking_url: show.booking_url })
}

function headingForDate(dateStr) {
  const c = dateChips.value.find((x) => x.iso === dateStr)
  if (c) return c.label
  const d = new Date(`${dateStr}T12:00:00`)
  return d.toLocaleDateString('de-DE', {
    weekday: 'short',
    day: 'numeric',
    month: 'short',
  })
}
</script>

<template>
  <div v-if="movie" class="p-6 max-w-6xl mx-auto">

    <div class="flex gap-6 mb-8">
      <img
        :src="movie.poster_url"
        width="120"
        height="100"
        class="w-[120px] h-[100px] object-cover rounded-lg shadow-lg ring-1 shrink-0"
        :class="isDarkMode ? 'shadow-black/40 ring-slate-700' : 'shadow-black/15 ring-slate-200'"
      />

      <div class="min-w-0">
        <h1
          class="text-2xl! sm:text-3xl! font-bold break-words"
          :class="isDarkMode ? 'text-slate-50' : 'text-slate-900'"
        >
          {{ movie.title }}
        </h1>
        <p
          v-if="movie.release_date"
          class="text-sm mb-2"
          :class="isDarkMode ? 'text-blue-400' : 'text-blue-700'"
        >
          Ab {{ new Date(movie.release_date).toLocaleDateString('de-DE') }}
        </p>
        <div class="mt-2 flex flex-wrap items-center gap-2">
          <p
            class="mt-2"
            :class="isDarkMode ? 'text-slate-400' : 'text-slate-600'"
          >
            {{ movie.duration }} • {{ movie.genres }}
          </p>
          <AgeGroupBadge :age-group="movie.age_group" />
        </div>

        <a
          v-if="movie.trailer_url"
          :href="movie.trailer_url"
          target="_blank"
          class="mt-3 inline-block"
          :class="isDarkMode ? 'text-amber-400 hover:text-amber-300' : 'text-amber-700 hover:text-amber-800'"
        >
          ▶ Trailer
        </a>
      </div>
    </div>

    <h2
      class="text-lg font-semibold mb-2"
      :class="isDarkMode ? 'text-slate-100' : 'text-slate-900'"
    >
      Vorstellungen
    </h2>

    <div class="flex flex-wrap gap-2 mb-6">
      <button
        type="button"
        class="rounded-full border px-3 py-1.5 text-sm font-medium transition"
        :class="
          selectedDate === null
            ? isDarkMode
              ? 'border-blue-500 bg-blue-500 text-white shadow-sm'
              : 'border-blue-600 bg-blue-600 text-white shadow-sm'
            : isDarkMode
              ? 'border-slate-500 bg-slate-700/60 text-slate-200 hover:bg-slate-700 hover:border-slate-400'
              : 'border-slate-300 bg-white text-slate-700 hover:bg-slate-100 hover:border-slate-400'
        "
        @click="selectedDate = null"
      >
        Alle Tage
      </button>
      <button
        v-for="chip in dateChips"
        :key="chip.iso"
        type="button"
        class="rounded-full border px-3 py-1.5 text-sm font-medium transition"
        :class="
          selectedDate === chip.iso
            ? isDarkMode
              ? 'border-blue-500 bg-blue-500 text-white shadow-sm'
              : 'border-blue-600 bg-blue-600 text-white shadow-sm'
            : isDarkMode
              ? 'border-slate-500 bg-slate-700/60 text-slate-200 hover:bg-slate-700 hover:border-slate-400'
              : 'border-slate-300 bg-white text-slate-700 hover:bg-slate-100 hover:border-slate-400'
        "
        @click="selectedDate = chip.iso"
      >
        {{ chip.label }}
      </button>
    </div>

    <div
      v-if="!filteredByDate.length"
      class="py-6"
      :class="isDarkMode ? 'text-slate-500' : 'text-slate-600'"
    >
      Keine Vorstellungen für diese Auswahl.
    </div>

    <div v-for="day in filteredByDate" :key="day.date" class="mb-10">
      <h3
        class="text-xl font-semibold mb-4"
        :class="isDarkMode ? 'text-slate-50' : 'text-slate-900'"
      >
        {{ headingForDate(day.date) }}
        <span class="text-slate-500 text-sm font-normal ml-2">
          {{ day.date }}
        </span>
      </h3>

      <details
        v-for="(shows, theater) in day.theaters"
        :key="theater"
        class="group mb-4 rounded-xl border"
        :class="isDarkMode ? 'border-slate-700 bg-slate-900/70' : 'border-slate-200 bg-slate-50'"
      >
        <summary
          class="flex cursor-pointer list-none items-center justify-between gap-3 rounded-xl p-4 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-500 [&::-webkit-details-marker]:hidden"
          :class="isDarkMode ? 'text-amber-300' : 'text-amber-800'"
          @click="track('select_theater', { movie_title: movie.title, theater_name: theater })"
        >
          <span class="border-l-4 border-current pl-3 text-base font-bold">{{ theater }}</span>
          <svg
            class="h-5 w-5 shrink-0 transition-transform group-open:rotate-180"
            viewBox="0 0 20 20"
            fill="none"
            stroke="currentColor"
            stroke-width="2"
            aria-hidden="true"
          >
            <path d="m5 7.5 5 5 5-5" />
          </svg>
        </summary>

        <div class="flex flex-wrap gap-3 px-4 pb-4">
          <a
            v-for="show in shows"
            :key="show.start_time + show.screen + show.booking_url"
            :href="show.booking_url"
            target="_blank"
            class="border px-3 py-2 rounded-lg transition"
            @click="trackShowtimeClick(show, theater, day.date)"
            :class="isDarkMode
              ? 'border-slate-600 bg-slate-800/50 hover:border-amber-500/40 hover:bg-slate-800'
              : 'border-slate-200 bg-white shadow-sm hover:border-amber-400 hover:bg-amber-50/50 hover:shadow-md'"
          >
            <div
              class="font-medium"
              :class="isDarkMode ? 'text-slate-100' : 'text-slate-900'"
            >
              {{ show.start_time }}
            </div>
            <div
              class="text-sm"
              :class="isDarkMode ? 'text-slate-400' : 'text-slate-600'"
            >
              {{ show.screen }}<span v-if="show.price > 0"> •  ab {{ show.price }}€</span>
            </div>
            <div
              class="text-xs"
              :class="isDarkMode ? 'text-slate-500' : 'text-slate-600'"
            >
              {{ show.language }}
            </div>
            <div
              class="text-xs"
              :class="isDarkMode ? 'text-slate-500' : 'text-slate-600'"
            >
              {{ show.formats.join(', ') }}
            </div>
          </a>
        </div>
      </details>
    </div>
  </div>
</template>
