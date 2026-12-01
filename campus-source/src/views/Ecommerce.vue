<template>
  <AdminLayout>
    <div class="grid grid-cols-12 gap-4 md:gap-6">

      <div class="col-span-12 text-sm text-gray-500 dark:text-gray-400">
        Welcome to your Campus Panel,
        <span class="font-semibold text-indigo-600 dark:text-indigo-400">{{ userName }}</span>!
      </div>

      <div class="col-span-12">
        <div class="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3 md:gap-6">

          <!-- NEWS AND EVENT BOX -->
          <div
            class="rounded-2xl border border-gray-200 bg-white p-5 dark:border-gray-800 dark:bg-white/[0.03] md:p-6"
          >
            <div
              class="flex items-center justify-center w-12 h-12 bg-gray-100 rounded-xl dark:bg-gray-800"
            >
              <svg
                class="fill-gray-800 dark:fill-white/90"
                width="24"
                height="24"
                viewBox="0 0 24 24"
                fill="none"
                xmlns="http://www.w3.org/2000/svg"
              >
                <path
                  fill-rule="evenodd"
                  clip-rule="evenodd"
                  d="M5 3.75C5 3.33579 5.33579 3 5.75 3H14.25C14.4489 3 14.6397 3.07902 14.7803 3.21967L18.7803 7.21967C18.921 7.36032 19 7.55109 19 7.75V20.25C19 20.6642 18.6642 21 18.25 21H5.75C5.33579 21 5 20.6642 5 20.25V3.75ZM6.5 4.5V19.5H17.5V8.5H14.25C13.8358 8.5 13.5 8.16421 13.5 7.75V4.5H6.5ZM15 5.56066V7H16.4393L15 5.56066ZM8 12C8 11.5858 8.33579 11.25 8.75 11.25H15.25C15.6642 11.25 16 11.5858 16 12C16 12.4142 15.6642 12.75 15.25 12.75H8.75C8.33579 12.75 8 12.4142 8 12ZM8.75 14.75C8.33579 14.75 8 15.0858 8 15.5C8 15.9142 8.33579 16.25 8.75 16.25H15.25C15.6642 16.25 16 15.9142 16 15.5C16 15.0858 15.6642 14.75 15.25 14.75H8.75Z"
                  fill=""
                />
              </svg>
            </div>

            <div class="mt-5">
              <span class="text-sm text-gray-500 dark:text-gray-400">News and Event</span>
              <h4 class="mt-2 font-bold text-gray-800 text-title-sm dark:text-white/90">
                {{ newsCount }}
              </h4>
            </div>
          </div>

          <!-- ROJGARSETU BOX -->
          <div
            class="rounded-2xl border border-gray-200 bg-white p-5 dark:border-gray-800 dark:bg-white/[0.03] md:p-6"
          >
            <div
              class="flex items-center justify-center w-12 h-12 bg-gray-100 rounded-xl dark:bg-gray-800"
            >
              <svg
                class="text-gray-800 dark:text-white/90"
                width="24"
                height="24"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="1.5"
                stroke-linecap="round"
                stroke-linejoin="round"
                xmlns="http://www.w3.org/2000/svg"
              >
                <path d="M4 7H20C20.5523 7 21 7.44772 21 8V19C21 19.5523 20.5523 20 20 20H4C3.44772 20 3 19.5523 3 19V8C3 7.44772 3.44772 7 4 7Z" />
                <path d="M9 7V5C9 4.44772 9.44772 4 10 4H14C14.5523 4 15 4.44772 15 5V7" />
                <path d="M3 13H21" />
              </svg>
            </div>

            <div class="mt-5">
              <span class="text-sm text-gray-500 dark:text-gray-400">RojgarSetu</span>
              <h4 class="mt-2 font-bold text-gray-800 text-title-sm dark:text-white/90">
                {{ rojgarCount }}
              </h4>
            </div>
          </div>

          <!-- REVIEW BOX -->
          <div
            class="rounded-2xl border border-gray-200 bg-white p-5 dark:border-gray-800 dark:bg-white/[0.03] md:p-6"
          >
            <div
              class="flex items-center justify-center w-12 h-12 bg-gray-100 rounded-xl dark:bg-gray-800"
            >
              <svg
                class="text-gray-800 dark:text-white/90"
                width="24"
                height="24"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="1.5"
                stroke-linecap="round"
                stroke-linejoin="round"
                xmlns="http://www.w3.org/2000/svg"
              >
                <path d="M12 3L14.7 8.5L20.7 9.4L16.3 13.6L17.3 19.6L12 16.8L6.7 19.6L7.7 13.6L3.3 9.4L9.3 8.5L12 3Z" />
              </svg>
            </div>

            <div class="mt-5">
              <span class="text-sm text-gray-500 dark:text-gray-400">Review</span>
              <h4 class="mt-2 font-bold text-gray-800 text-title-sm dark:text-white/90">
                {{ reviewCount }}
              </h4>
            </div>
          </div>

        </div>
      </div>

    </div>
  </AdminLayout>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import AdminLayout from '../components/layout/AdminLayout.vue'

const API_BASE = 'http://127.0.0.1:5000'

const userName = ref('Campus')
const newsCount = ref(0)
const rojgarCount = ref(0)
const reviewCount = ref(0)

const loadDashboard = async () => {
  try {
    const [profileRes, countsRes] = await Promise.all([
      fetch(`${API_BASE}/api/campus/profile`, { credentials: 'include' }),
      fetch(`${API_BASE}/api/campus/dashboard-counts`, { credentials: 'include' }),
    ])
    const profile = await profileRes.json()
    const data = await countsRes.json()

    if (profile.success) userName.value = profile.data.college_name
    if (data.success) {
      newsCount.value = data.news
      rojgarCount.value = data.rojgarsetu
      reviewCount.value = data.review
    }
  } catch (error) {
    console.error('Failed to load campus dashboard:', error)
  }
}

onMounted(() => {
  loadDashboard()

  history.pushState(null, null, location.href)

  window.addEventListener('popstate', () => {
    history.pushState(null, null, location.href)
  })
})
</script>