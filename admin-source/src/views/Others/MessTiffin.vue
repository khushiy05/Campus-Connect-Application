<template>
  <AdminLayout>
    <PageBreadcrumb :pageTitle="currentPageTitle" />

    <div class="mx-auto max-w-3xl py-6">
      <div class="rounded-xl border border-gray-200 bg-white p-6 dark:border-gray-800 dark:bg-white/[0.03]">
        <h3 class="mb-6 text-lg font-semibold text-gray-800 dark:text-white/90">
          Add Mess & Tiffin
        </h3>

        <div
          v-if="message"
          class="mb-5 rounded-lg px-4 py-3 text-sm"
          :class="isError
            ? 'bg-red-50 text-red-600 dark:bg-red-500/10 dark:text-red-400'
            : 'bg-green-50 text-green-600 dark:bg-green-500/10 dark:text-green-400'"
        >
          {{ message }}
        </div>

        <div class="grid grid-cols-1 gap-5 md:grid-cols-2">
          <div>
            <label :class="labelClass">Name *</label>
            <input v-model.trim="form.name" type="text" placeholder="Mess / owner name" :class="inputClass" />
          </div>

          <div>
            <label :class="labelClass">Mobile *</label>
            <input
              v-model="form.mobile"
              type="tel"
              maxlength="10"
              placeholder="10-digit mobile number"
              :class="inputClass"
              @input="form.mobile = form.mobile.replace(/\D/g, '')"
            />
          </div>

          <div>
            <label :class="labelClass">Email</label>
            <input v-model.trim="form.email" type="email" placeholder="name@example.com" :class="inputClass" />
          </div>

          <div>
            <label :class="labelClass">City *</label>
            <input v-model.trim="form.city" type="text" placeholder="e.g. Nagpur" :class="inputClass" />
          </div>

          <!-- Address (used to find the pin) -->
          <div class="md:col-span-2">
            <label :class="labelClass">
              Address
              <span class="text-xs font-normal text-gray-400">(used to find the map location)</span>
            </label>
            <textarea
              v-model.trim="form.address"
              rows="2"
              placeholder="Shop number, street, area"
              :class="[inputClass, 'h-auto py-3']"
            ></textarea>
          </div>

          <!-- Map location -->
          <div class="md:col-span-2">
            <label :class="labelClass">
              Map Location *
              <span class="text-xs font-normal text-gray-400">(auto-filled from address)</span>
            </label>
            <input
              v-model.trim="form.map_location"
              type="text"
              placeholder="latitude, longitude (or Google Maps link)"
              :class="inputClass"
            />
            <div class="mt-2 flex flex-wrap gap-2">
              <button
                type="button"
                :disabled="finding"
                class="rounded-lg bg-brand-500 px-3 py-2 text-sm font-medium text-white disabled:opacity-50"
                @click="findOnMap"
              >
                {{ finding ? "Searching..." : "Find address on map" }}
              </button>
              <button
                type="button"
                :disabled="locating"
                class="rounded-lg border border-gray-300 px-3 py-2 text-sm font-medium text-gray-700 hover:bg-gray-50 disabled:opacity-50 dark:border-gray-700 dark:text-white/90 dark:hover:bg-white/5"
                @click="useMyLocation"
              >
                {{ locating ? "Locating..." : "Use my location" }}
              </button>
            </div>
          </div>

          <!-- Map preview -->
          <div v-if="previewSrc" class="md:col-span-2">
            <p class="mb-2 text-sm font-medium text-gray-700 dark:text-gray-300">
              Map preview
              <span class="text-xs font-normal text-gray-400">
                (if the pin is wrong, change the address and click "Find address on map" again)
              </span>
            </p>
            <iframe
              :src="previewSrc"
              class="h-64 w-full rounded-xl border border-gray-200 dark:border-gray-800"
              loading="lazy"
              referrerpolicy="no-referrer-when-downgrade"
            ></iframe>
          </div>

          <div>
            <label :class="labelClass">Full Tiffin Amount (₹) *</label>
            <input v-model="form.full_tiffin" type="number" min="0" placeholder="e.g. 80" :class="inputClass" />
          </div>

          <div>
            <label :class="labelClass">Half Tiffin Amount (₹) *</label>
            <input v-model="form.half_tiffin" type="number" min="0" placeholder="e.g. 50" :class="inputClass" />
          </div>
        </div>

        <div class="mt-8 flex justify-end gap-3">
          <button
            type="button"
            class="rounded-lg border border-brand-500 px-5 py-2.5 text-sm font-medium text-brand-500 hover:bg-brand-50 dark:hover:bg-white/5"
            @click="toggleShow"
          >
            {{ showList ? "Hide" : "Show" }}
          </button>
          <button
            type="button"
            class="rounded-lg border border-gray-300 px-5 py-2.5 text-sm font-medium text-gray-700 hover:bg-gray-50 dark:border-gray-700 dark:text-gray-300 dark:hover:bg-white/5"
            @click="resetForm"
          >
            Reset
          </button>
          <button
            type="button"
            :disabled="saving"
            class="rounded-lg bg-brand-500 px-5 py-2.5 text-sm font-medium text-white hover:bg-brand-600 disabled:opacity-60"
            @click="submitForm"
          >
            {{ saving ? "Saving..." : "Submit" }}
          </button>
        </div>
      </div>

      <!-- Added mess list (opens with the Show button) -->
      <div
        v-if="showList"
        class="mt-6 rounded-xl border border-gray-200 bg-white dark:border-gray-800 dark:bg-white/[0.03]"
      >
        <div class="border-b border-gray-200 px-6 py-5 dark:border-gray-800">
          <h3 class="text-lg font-semibold text-gray-800 dark:text-white/90">
            Added Mess &amp; Tiffin ({{ messList.length }})
          </h3>
        </div>

        <div class="p-6">
          <p v-if="loadingList" class="text-sm text-gray-500">Loading...</p>
          <p v-else-if="listError" class="text-sm text-red-500">{{ listError }}</p>
          <p v-else-if="!messList.length" class="text-sm text-gray-500">No mess added yet.</p>

          <div v-else class="space-y-4">
            <div
              v-for="m in messList"
              :key="m.id"
              class="flex flex-col gap-3 rounded-xl border border-gray-200 p-4 dark:border-gray-800 sm:flex-row sm:items-center sm:justify-between"
            >
              <div class="text-sm text-gray-700 dark:text-white/90">
                <p class="text-base font-semibold">{{ m.name }}</p>
                <p class="mt-1 text-gray-500">{{ m.city }}</p>
                <p class="mt-1 text-gray-500">
                  📞 {{ m.mobile }}<span v-if="m.email"> · {{ m.email }}</span>
                </p>
                <p class="mt-1 text-gray-500">📍 {{ m.map_location }}</p>
                <p class="mt-1">Full Tiffin ₹{{ m.full_tiffin }} · Half Tiffin ₹{{ m.half_tiffin }}</p>
              </div>
              <button
                type="button"
                :disabled="deletingId === m.id"
                class="shrink-0 rounded-lg bg-red-500 px-4 py-2 text-sm font-semibold text-white hover:bg-red-600 disabled:opacity-50"
                @click="deleteMess(m)"
              >
                {{ deletingId === m.id ? "Deleting..." : "Delete" }}
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  </AdminLayout>
</template>

<script setup>
import { ref, reactive, computed } from "vue";
import PageBreadcrumb from "@/components/common/PageBreadcrumb.vue";
import AdminLayout from "@/components/layout/AdminLayout.vue";

const API_BASE = import.meta.env.VITE_API_URL || "http://127.0.0.1:5000";

const currentPageTitle = ref("Mess & Tiffin Finder");

const labelClass = "mb-1.5 block text-sm font-medium text-gray-700 dark:text-gray-400";
const inputClass =
  "h-11 w-full rounded-lg border border-gray-300 bg-transparent px-4 text-sm text-gray-800 placeholder:text-gray-400 focus:border-brand-300 focus:outline-none focus:ring-3 focus:ring-brand-500/10 dark:border-gray-700 dark:bg-gray-900 dark:text-white/90";

const emptyForm = () => ({
  name: "",
  mobile: "",
  email: "",
  city: "",
  address: "",
  map_location: "",
  full_tiffin: "",
  half_tiffin: "",
});

const form = reactive(emptyForm());
const saving = ref(false);
const finding = ref(false);
const locating = ref(false);
const message = ref("");
const isError = ref(false);

// ---- Show / Delete added mess ----
const messList = ref([]);
const showList = ref(false);
const loadingList = ref(false);
const listError = ref("");
const deletingId = ref(null);

const loadMess = async () => {
  loadingList.value = true;
  listError.value = "";
  try {
    const res = await fetch(`${API_BASE}/api/mess`, { credentials: "include" });
    const data = await res.json();
    if (!res.ok || !data.success) throw new Error(data.error || "Could not load data.");
    messList.value = data.data;
  } catch (e) {
    listError.value = e.message || "Could not load data.";
  } finally {
    loadingList.value = false;
  }
};

const toggleShow = async () => {
  showList.value = !showList.value;
  if (showList.value) await loadMess();
};

const deleteMess = async (m) => {
  if (!window.confirm(`Delete "${m.name}"? This cannot be undone.`)) return;
  deletingId.value = m.id;
  try {
    const res = await fetch(`${API_BASE}/api/mess/${m.id}`, {
      method: "DELETE",
      credentials: "include",
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok || data.success === false) throw new Error(data.error || "Could not delete.");
    messList.value = messList.value.filter((x) => x.id !== m.id);
  } catch (e) {
    listError.value = e.message || "Could not delete.";
  } finally {
    deletingId.value = null;
  }
};

function resetForm() {
  Object.assign(form, emptyForm());
}

function showMessage(text, error = false) {
  message.value = text;
  isError.value = error;
  setTimeout(() => (message.value = ""), 4000);
}

// ---- Address -> latitude, longitude (OpenStreetMap Nominatim, free, no API key) ----
const geocodeOnce = async (query) => {
  const url =
    "https://nominatim.openstreetmap.org/search?format=json&limit=1&countrycodes=in&q=" +
    encodeURIComponent(query);
  const res = await fetch(url, { headers: { Accept: "application/json" } });
  if (!res.ok) throw new Error("Map search failed.");
  const results = await res.json();
  if (!results.length) return null;
  return `${parseFloat(results[0].lat).toFixed(6)}, ${parseFloat(results[0].lon).toFixed(6)}`;
};

// Tries the full address first, then drops the first part (shop number etc.) step by step.
const geocodeAddress = async () => {
  const parts = form.address.split(",").map((p) => p.trim()).filter(Boolean);
  for (let i = 0; i < parts.length; i++) {
    const query = [...parts.slice(i), form.city].join(", ");
    const found = await geocodeOnce(query);
    if (found) return found;
  }
  return null;
};

const findOnMap = async () => {
  if (!form.address || !form.city) {
    return showMessage("Enter the address and city first.", true);
  }
  finding.value = true;
  try {
    const coords = await geocodeAddress();
    if (!coords) {
      return showMessage(
        "Address not found on the map. Add an area or landmark, or use 'Use my location'.",
        true
      );
    }
    form.map_location = coords;
  } catch (e) {
    showMessage(e.message || "Could not search the map.", true);
  } finally {
    finding.value = false;
  }
};

const useMyLocation = () => {
  if (!navigator.geolocation) {
    return showMessage("Location is not supported by this browser.", true);
  }
  locating.value = true;
  navigator.geolocation.getCurrentPosition(
    (pos) => {
      form.map_location = `${pos.coords.latitude.toFixed(6)}, ${pos.coords.longitude.toFixed(6)}`;
      locating.value = false;
    },
    () => {
      showMessage("Could not get your location. Use 'Find address on map' instead.", true);
      locating.value = false;
    }
  );
};

// Live preview of the pin (works when the field holds "lat, lng")
const previewSrc = computed(() => {
  const m = form.map_location.match(/^\s*(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)\s*$/);
  if (!m) return "";
  return `https://maps.google.com/maps?q=${m[1]},${m[2]}&z=16&output=embed`;
});

async function submitForm() {
  if (!form.name || !form.city) {
    return showMessage("Name and city are required.", true);
  }
  if (!/^\d{10}$/.test(form.mobile)) {
    return showMessage("Enter a valid 10-digit mobile number.", true);
  }
  if (form.email && !/^\S+@\S+\.\S+$/.test(form.email)) {
    return showMessage("Enter a valid email address.", true);
  }
  if (form.full_tiffin === "" || form.half_tiffin === "") {
    return showMessage("Enter both tiffin amounts.", true);
  }

  saving.value = true;
  try {
    // No map location picked yet: get it from the address automatically.
    if (!form.map_location) {
      if (!form.address) {
        return showMessage("Enter the address or choose a map location.", true);
      }
      const coords = await geocodeAddress();
      if (!coords) {
        return showMessage(
          "Could not find this address on the map. Edit the address or use 'Use my location'.",
          true
        );
      }
      form.map_location = coords;
    }

    const res = await fetch(`${API_BASE}/api/mess`, {
      method: "POST",
      credentials: "include",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        name: form.name,
        mobile: form.mobile,
        email: form.email,
        city: form.city,
        map_location: form.map_location,
        amount: {
          full_tiffin: form.full_tiffin,
          half_tiffin: form.half_tiffin,
        },
      }),
    });
    const data = await res.json().catch(() => ({}));
    if (data.success) {
      showMessage("Mess saved successfully.");
      resetForm();
      if (showList.value) await loadMess();
    } else {
      showMessage(data.error || "Could not save.", true);
    }
  } catch (e) {
    showMessage("Server not reachable.", true);
  } finally {
    saving.value = false;
  }
}
</script>