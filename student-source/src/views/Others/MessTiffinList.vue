<template>
  <AdminLayout>
    <PageBreadcrumb :pageTitle="currentPageTitle" />

    <div class="mx-auto max-w-6xl py-6">
      <!-- Search + city filter + Near me -->
      <div class="mb-6 flex flex-col gap-3 md:flex-row">
        <input
          v-model="search"
          type="text"
          placeholder="Search by mess name..."
          class="h-11 w-full rounded-lg border border-gray-300 bg-transparent px-4 text-sm text-gray-800 placeholder:text-gray-400 focus:border-brand-300 focus:outline-none dark:border-gray-700 dark:bg-gray-900 dark:text-white/90"
        />
        <select
          v-model="selectedCity"
          class="h-11 rounded-lg border border-gray-300 bg-transparent px-4 text-sm text-gray-800 focus:border-brand-300 focus:outline-none dark:border-gray-700 dark:bg-gray-900 dark:text-white/90 md:w-56"
        >
          <option value="">All cities</option>
          <option v-for="c in cities" :key="c" :value="c">{{ c }}</option>
        </select>
        <button
          type="button"
          :disabled="locating"
          @click="findNearMe"
          class="h-11 shrink-0 rounded-lg bg-brand-500 px-5 text-sm font-semibold text-white hover:bg-brand-600 disabled:opacity-50"
        >
          {{ locating ? "Locating..." : userLoc ? "Refresh location" : "📍 Near me" }}
        </button>
      </div>

      <p v-if="geoError" class="mb-4 text-sm text-red-500">{{ geoError }}</p>

      <p v-if="loading" class="text-sm text-gray-500 dark:text-gray-400">Loading...</p>

      <p v-else-if="error" class="rounded-lg bg-red-50 px-4 py-3 text-sm text-red-600 dark:bg-red-500/10 dark:text-red-400">
        {{ error }}
      </p>

      <p v-else-if="filtered.length === 0" class="text-sm text-gray-500 dark:text-gray-400">
        No mess or tiffin service found.
      </p>

      <div v-else class="grid grid-cols-1 gap-5 md:grid-cols-2 lg:grid-cols-3">
        <div
          v-for="m in filtered"
          :key="m.id"
          class="rounded-xl border border-gray-200 bg-white p-5 dark:border-gray-800 dark:bg-white/[0.03]"
        >
          <h4 class="text-lg font-semibold text-gray-800 dark:text-white/90">{{ m.name }}</h4>
          <p class="mt-1 text-sm text-gray-500 dark:text-gray-400">{{ m.city }}</p>
          <p v-if="m.distance !== null" class="mt-1 text-sm font-semibold text-green-600">
            {{ m.distance < 1 ? Math.round(m.distance * 1000) + " m" : m.distance.toFixed(1) + " km" }} away
          </p>

          <div class="mt-4 grid grid-cols-2 gap-3">
            <div class="rounded-lg bg-gray-50 p-3 dark:bg-white/5">
              <p class="text-xs text-gray-500 dark:text-gray-400">Full tiffin</p>
              <p class="text-base font-semibold text-gray-800 dark:text-white/90">₹{{ m.full_tiffin }}</p>
            </div>
            <div class="rounded-lg bg-gray-50 p-3 dark:bg-white/5">
              <p class="text-xs text-gray-500 dark:text-gray-400">Half tiffin</p>
              <p class="text-base font-semibold text-gray-800 dark:text-white/90">₹{{ m.half_tiffin }}</p>
            </div>
          </div>

          <div class="mt-4 space-y-1 text-sm text-gray-600 dark:text-gray-400">
            <p>Mobile: {{ m.mobile }}</p>
            <p v-if="m.email">Email: {{ m.email }}</p>
          </div>

          <div class="mt-5 flex gap-3">
            <a
              :href="`tel:${m.mobile}`"
              class="flex-1 rounded-lg border border-gray-300 px-4 py-2 text-center text-sm font-medium text-gray-700 hover:bg-gray-50 dark:border-gray-700 dark:text-gray-300 dark:hover:bg-white/5"
            >
              Call
            </a>
            <a
              :href="mapUrl(m.map_location)"
              target="_blank"
              rel="noopener noreferrer"
              class="flex-1 rounded-lg bg-brand-500 px-4 py-2 text-center text-sm font-medium text-white hover:bg-brand-600"
            >
              View on map
            </a>
          </div>
        </div>
      </div>
    </div>
  </AdminLayout>
</template>

<script setup>
import { ref, computed, onMounted } from "vue";
import PageBreadcrumb from "@/components/common/PageBreadcrumb.vue";
import AdminLayout from "@/components/layout/AdminLayout.vue";

const API_BASE = import.meta.env.VITE_API_URL || "http://127.0.0.1:5000";

const currentPageTitle = ref("Mess & Tiffin Finder");

const list = ref([]);
const loading = ref(true);
const error = ref("");
const search = ref("");
const selectedCity = ref("");

const userLoc = ref(null);
const locating = ref(false);
const geoError = ref("");

const mapUrl = (loc) =>
  /^https?:\/\//i.test(loc)
    ? loc
    : `https://www.google.com/maps?q=${encodeURIComponent(loc)}`;

// Extracts lat/lng from "21.14, 79.08" or a Google Maps link
const parseCoords = (loc = "") => {
  const patterns = [
    /^\s*(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)\s*$/,
    /@(-?\d+\.\d+),(-?\d+\.\d+)/,
    /!3d(-?\d+\.\d+)!4d(-?\d+\.\d+)/,
    /[?&](?:q|query|ll)=(-?\d+\.\d+),(-?\d+\.\d+)/,
  ];
  for (const p of patterns) {
    const m = String(loc).match(p);
    if (m) return { lat: parseFloat(m[1]), lng: parseFloat(m[2]) };
  }
  return null;
};

// Haversine distance in km
const distanceKm = (a, b) => {
  const rad = (d) => (d * Math.PI) / 180;
  const R = 6371;
  const dLat = rad(b.lat - a.lat);
  const dLng = rad(b.lng - a.lng);
  const h =
    Math.sin(dLat / 2) ** 2 +
    Math.cos(rad(a.lat)) * Math.cos(rad(b.lat)) * Math.sin(dLng / 2) ** 2;
  return 2 * R * Math.asin(Math.sqrt(h));
};

const findNearMe = () => {
  geoError.value = "";
  if (!navigator.geolocation) {
    geoError.value = "Location is not supported by this browser.";
    return;
  }
  locating.value = true;
  navigator.geolocation.getCurrentPosition(
    (pos) => {
      userLoc.value = { lat: pos.coords.latitude, lng: pos.coords.longitude };
      locating.value = false;
    },
    () => {
      geoError.value = "Could not get your location. Please allow location access.";
      locating.value = false;
    },
    { enableHighAccuracy: true, timeout: 10000 }
  );
};

const cities = computed(() =>
  [...new Set(list.value.map((m) => m.city).filter(Boolean))].sort()
);

const filtered = computed(() => {
  const result = list.value
    .filter((m) => {
      const matchName = m.name.toLowerCase().includes(search.value.trim().toLowerCase());
      const matchCity = !selectedCity.value || m.city === selectedCity.value;
      return matchName && matchCity;
    })
    .map((m) => {
      const c = parseCoords(m.map_location);
      const distance = c && userLoc.value ? distanceKm(userLoc.value, c) : null;
      return { ...m, distance };
    });

  if (!userLoc.value) return result;
  // nearest first; unknown distances go to the end
  return result.sort((a, b) => (a.distance ?? Infinity) - (b.distance ?? Infinity));
});

onMounted(async () => {
  try {
    const res = await fetch(`${API_BASE}/api/mess`, { credentials: "include" });
    const data = await res.json();
    if (data.success) {
      list.value = data.data;
    } else {
      error.value = data.error || "Could not load data.";
    }
  } catch (e) {
    error.value = "Server not reachable.";
  } finally {
    loading.value = false;
  }
});
</script>