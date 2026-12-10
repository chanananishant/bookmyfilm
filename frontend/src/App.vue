<script setup>
import { ref, provide, onMounted, watch } from 'vue'
import { useRoute } from 'vue-router'
import Navbar from './components/layout-component/navbar/Navbar.vue'
import FooterComponent from './components/layout-component/footer/footercomponent.vue'
import CitySelectionModal from './components/CitySelectionModal.vue'
import FooterComponent from './components/layout-component/footer/footercomponent.vue'

const isDarkMode = ref(false)
const content = ref(null)
const route = useRoute()

watch(() => route.path, () => {
  if (content.value) content.value.scrollTop = 0
})

function toggleTheme() {
  isDarkMode.value = !isDarkMode.value
  localStorage.setItem('theme', isDarkMode.value ? 'dark' : 'light')
}

onMounted(() => {
  const savedTheme = localStorage.getItem('theme')
  if (savedTheme === 'dark') {
    isDarkMode.value = true
  } else {
    // Default to light mode
    isDarkMode.value = false
  }
})

provide('theme', {
  isDarkMode,
  toggleTheme
})
</script>

<template>
  <div
    :class="[
      'h-dvh flex flex-col transition-colors duration-300',
      isDarkMode 
        ? 'text-slate-100 bg-linear-to-b from-[#060a12] via-[#0b1220] to-[#060a12]'
        : 'text-slate-800 bg-linear-to-b from-slate-100 via-white to-slate-100'
    ]"
  >
    <CitySelectionModal />
    <Navbar class="shrink-0" />
    <main ref="content" class="min-h-0 flex-1 overflow-y-auto pt-3 sm:pt-4">
      <router-view />
    </main>
    <FooterComponent />
  </div>
</template>