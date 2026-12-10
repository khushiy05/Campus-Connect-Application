<template>
  <AdminLayout>
    <div class="mb-5 flex items-center justify-between gap-3">
      <h3 class="text-lg font-semibold text-gray-800 dark:text-white/90">UrbanWash</h3>
      <button
        type="button"
        :disabled="locating"
        @click="findNearMe"
        class="rounded-lg bg-brand-500 px-4 py-2 text-sm font-semibold text-white disabled:opacity-50"
      >
        {{ locating ? 'Locating...' : userLoc ? 'Refresh location' : '📍 Near me' }}
      </button>
    </div>
    <p v-if="geoError" class="mb-3 text-sm text-red-500">{{ geoError }}</p>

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
        <p class="mt-1 text-sm text-gray-500">📞 {{ s.mobile }}</p>
        <p v-if="s.distance !== null" class="mt-1 text-sm font-semibold text-green-600">
          {{ s.distance < 1 ? Math.round(s.distance * 1000) + ' m' : s.distance.toFixed(1) + ' km' }} away
        </p>

        <div class="my-4 grid grid-cols-3 gap-2 text-center text-sm text-gray-700 dark:text-white/90">
          <div class="rounded-lg bg-gray-50 p-2 dark:bg-white/5">Dry Clean<br /><b>₹{{ s.dry_clean }}</b></div>
          <div class="rounded-lg bg-gray-50 p-2 dark:bg-white/5">Press<br /><b>₹{{ s.press }}</b></div>
          <div class="rounded-lg bg-gray-50 p-2 dark:bg-white/5">Wash<br /><b>₹{{ s.wash }}</b></div>
        </div>

        <div class="flex flex-wrap gap-2">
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
          <a
            :href="directionsHref(s)"
            target="_blank"
            rel="noopener"
            class="rounded-lg border border-gray-300 px-4 py-2 text-sm font-semibold text-gray-700 dark:border-gray-700 dark:text-white/90"
          >Directions</a>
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

const userLoc = ref(null)
const locating = ref(false)
const geoError = ref('')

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

// "21.14, 79.08" ya Google Maps link se lat/lng nikalta hai
const parseCoords = (loc = '') => {
  const patterns = [
    /^\s*(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)\s*$/,
    /@(-?\d+\.\d+),(-?\d+\.\d+)/,
    /!3d(-?\d+\.\d+)!4d(-?\d+\.\d+)/,
    /[?&](?:q|query|ll)=(-?\d+\.\d+),(-?\d+\.\d+)/,
  ]
  for (const p of patterns) {
    const m = String(loc).match(p)
    if (m) return { lat: parseFloat(m[1]), lng: parseFloat(m[2]) }
  }
  return null
}

// Haversine formula: do points ke beech km mein distance
const distanceKm = (a, b) => {
  const rad = (d) => (d * Math.PI) / 180
  const R = 6371
  const dLat = rad(b.lat - a.lat)
  const dLng = rad(b.lng - a.lng)
  const h =
    Math.sin(dLat / 2) ** 2 +
    Math.cos(rad(a.lat)) * Math.cos(rad(b.lat)) * Math.sin(dLng / 2) ** 2
  return 2 * R * Math.asin(Math.sqrt(h))
}

const findNearMe = () => {
  geoError.value = ''
  if (!navigator.geolocation) {
    geoError.value = 'Location is not supported by this browser.'
    return
  }
  locating.value = true
  navigator.geolocation.getCurrentPosition(
    (pos) => {
      userLoc.value = { lat: pos.coords.latitude, lng: pos.coords.longitude }
      locating.value = false
    },
    () => {
      geoError.value = 'Could not get your location. Please allow location access.'
      locating.value = false
    },
    { enableHighAccuracy: true, timeout: 10000 }
  )
}

const directionsHref = (shop) => {
  const dest = parseCoords(shop.map_location)
  const destination = dest ? `${dest.lat},${dest.lng}` : `${shop.address}, ${shop.city}`
  const origin = userLoc.value ? `&origin=${userLoc.value.lat},${userLoc.value.lng}` : ''
  return `https://www.google.com/maps/dir/?api=1${origin}&destination=${encodeURIComponent(destination)}`
}

const filtered = computed(() => {
  const list = shops.value.map((s) => {
    const c = parseCoords(s.map_location)
    const distance = c && userLoc.value ? distanceKm(userLoc.value, c) : null
    return { ...s, distance }
  })
  if (!userLoc.value) return list
  // nearest pehle, jinka distance pata nahi wo end mein
  return list.sort((a, b) => (a.distance ?? Infinity) - (b.distance ?? Infinity))
})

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