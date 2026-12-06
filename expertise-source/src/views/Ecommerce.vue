<template>
  <AdminLayout>
    <div class="grid grid-cols-12 gap-4 md:gap-6">

      <div class="col-span-12 text-sm text-gray-500 dark:text-gray-400">
        Welcome to your Campus Panel<span v-if="userName">,
          <span class="font-semibold text-indigo-600 dark:text-indigo-400">{{ userName }}</span>!
        </span><span v-else>.</span>
      </div>

      <!-- Requests card -->
      <div class="col-span-12 sm:col-span-6 xl:col-span-3">
        <div class="rounded-2xl border border-gray-200 bg-white p-6 dark:border-gray-800 dark:bg-white/[0.03]">
          <div class="flex h-14 w-14 items-center justify-center rounded-xl bg-gray-100 text-gray-800 dark:bg-gray-800 dark:text-white/90">
            <svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor"
                 stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z" />
            </svg>
          </div>
          <p class="mt-6 text-sm text-gray-500 dark:text-gray-400">Requests</p>
          <h4 class="mt-1 text-3xl font-bold text-gray-800 dark:text-white/90">{{ requestCount }}</h4>
          <p v-if="newCount > 0" class="mt-1 text-xs font-medium text-orange-600 dark:text-orange-400">
            {{ newCount }} new
          </p>
        </div>
      </div>

    </div>
  </AdminLayout>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import AdminLayout from '../components/layout/AdminLayout.vue'

const API_BASE = 'http://127.0.0.1:5000'
const CACHE_KEY = 'student_cache'

const readCachedName = () => {
  try {
    return JSON.parse(sessionStorage.getItem(CACHE_KEY))?.name || ''
  } catch {
    return ''
  }
}

const userName = ref(readCachedName()) // shows instantly on refresh
const requestCount = ref(0)
const newCount = ref(0)

const loadUser = async () => {
  try {
    const res = await fetch(`${API_BASE}/api/student/session`, {
      credentials: 'include',
    })
    const data = await res.json()
    if (data.success && data.logged_in) {
      userName.value = data.name || ''
    }
  } catch (error) {
    console.error('Failed to load student session:', error)
  }
}

const loadCounts = async () => {
  try {
    const res = await fetch(`${API_BASE}/api/expert/dashboard-counts`, {
      credentials: 'include',
    })
    const data = await res.json()
    if (data.success) {
      requestCount.value = data.requests
      newCount.value = data.new_requests
    }
  } catch (error) {
    console.error('Failed to load request count:', error)
  }
}

onMounted(() => {
  loadUser()
  loadCounts()

  history.pushState(null, null, location.href)

  window.addEventListener('popstate', () => {
    history.pushState(null, null, location.href)
  })
})
</script>