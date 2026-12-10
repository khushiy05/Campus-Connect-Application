<template>
  <AdminLayout>
    <div class="mb-5 flex items-center justify-between gap-3">
      <h3 class="text-lg font-semibold text-gray-800 dark:text-white/90">UrbanWash</h3>
      <input
        v-model.trim="city"
        placeholder="Filter by city"
        class="rounded-lg border border-gray-300 bg-transparent px-3 py-2 text-sm text-gray-800 dark:border-gray-700 dark:text-white/90"
      />
    </div>

    <p v-if="loading" class="text-sm text-gray-500">Loading...</p>
    <p v-else-if="error" class="text-sm text-red-500">{{ error }}</p>
    <p v-else-if="!filtered.length" class="text-sm text-gray-500">No laundry shops available yet.</p>

    <div v-else class="grid gap-5 md:grid-cols-2 xl:grid-cols-3">
      <div
        v-for="s in filtered"
        :key="s.id"
        class="rounded-2xl border border-gray-200 bg-white p-5 dark:border-gray-800 dark:bg-white/[0.03]"
      >
        <h4 class="text-base font-semibold text-gray-800 dark:text-white/90">{{ s.name }}</h4>
        <p class="mt-1 text-sm text-gray-500">{{ s.address }}, {{ s.city }}</p>

        <div class="my-4 grid grid-cols-3 gap-2 text-center text-sm text-gray-700 dark:text-white/90">
          <div class="rounded-lg bg-gray-50 p-2 dark:bg-white/5">Dry Clean<br /><b>₹{{ s.dry_clean }}</b></div>
          <div class="rounded-lg bg-gray-50 p-2 dark:bg-white/5">Press<br /><b>₹{{ s.press }}</b></div>
          <div class="rounded-lg bg-gray-50 p-2 dark:bg-white/5">Wash<br /><b>₹{{ s.wash }}</b></div>
        </div>

        <div class="flex gap-2">
          <a
            :href="whatsappHref(s)"
            target="_blank"
            rel="noopener"
            class="rounded-lg bg-green-500 px-4 py-2 text-sm font-semibold text-white hover:bg-green-600"
          >WhatsApp</a>
          <a :href="`tel:${s.mobile}`" class="rounded-lg bg-brand-500 px-4 py-2 text-sm font-semibold text-white">Call</a>
          <a
            :href="mapHref(s.map_location)"
            target="_blank"
            rel="noopener"
            class="rounded-lg border border-gray-300 px-4 py-2 text-sm font-semibold text-gray-700 dark:border-gray-700 dark:text-white/90"
          >Map</a>
        </div>
      </div>
    </div>
  </AdminLayout>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import AdminLayout from '../../components/layout/AdminLayout.vue'

const API = 'http://127.0.0.1:5000/api/quickwash'
const shops = ref([])
const loading = ref(true)
const error = ref('')
const city = ref('')

const filtered = computed(() =>
  shops.value.filter((s) => s.city.toLowerCase().includes(city.value.toLowerCase()))
)

const mapHref = (loc) =>
  /^https?:\/\//i.test(loc)
    ? loc
    : `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(loc)}`

  const whatsappHref = (shop) => {
  let num = String(shop.mobile || '').replace(/\D/g, '')
  if (num.length === 10) num = '91' + num
  const msg = `Hi, I found ${shop.name} on CampusConnect and want to know more about your services.`
  return `https://wa.me/${num}?text=${encodeURIComponent(msg)}`
}

onMounted(async () => {
  try {
    const res = await fetch(API, { credentials: 'include' })
    const data = await res.json()
    if (!res.ok || !data.success) throw new Error(data.error || 'Could not load shops.')
    shops.value = data.data
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
})
</script>