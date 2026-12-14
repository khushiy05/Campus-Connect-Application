<template>
  <AdminLayout>
    <PageBreadcrumb :pageTitle="currentPageTitle" />

    <div class="mx-auto max-w-3xl py-6">
      <div class="rounded-xl border border-gray-200 bg-white p-6 dark:border-gray-800 dark:bg-white/[0.03]">
        <h3 class="mb-6 text-lg font-semibold text-gray-800 dark:text-white/90">
          {{ editingId ? "Edit Vehicle Rental" : "Add Vehicle Rental" }}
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
            <input v-model.trim="form.name" type="text" placeholder="Rental shop / owner name" :class="inputClass" />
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

          <div>
            <label :class="labelClass">Rate per hour (₹) *</label>
            <input v-model="form.rate_per_hour" type="number" min="0" placeholder="e.g. 50" :class="inputClass" />
          </div>

          <div class="md:col-span-2">
            <label :class="labelClass">Types of Vehicle *</label>
            <div class="flex flex-wrap gap-3">
              <label
                v-for="t in vehicleTypeOptions"
                :key="t"
                class="flex cursor-pointer items-center gap-2 rounded-lg border border-gray-300 px-4 py-2 text-sm text-gray-700 dark:border-gray-700 dark:text-white/90"
              >
                <input v-model="form.vehicle_types" type="checkbox" :value="t" />
                {{ t }}
              </label>
            </div>
          </div>

          <!-- Address (only used to find the pin, not saved) -->
          <div class="md:col-span-2">
            <label :class="labelClass">
              Address
              <span class="text-xs font-normal text-gray-400">(used to find the map location)</span>
            </label>
            <textarea
              v-model.trim="form.address"
              rows="2"
              placeholder="Building, street, area"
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
            {{ editingId ? "Cancel edit" : "Reset" }}
          </button>
          <button
            type="button"
            :disabled="saving"
            class="rounded-lg bg-brand-500 px-5 py-2.5 text-sm font-medium text-white hover:bg-brand-600 disabled:opacity-60"
            @click="submitForm"
          >
            {{ saving ? "Saving..." : editingId ? "Update" : "Submit" }}
          </button>
        </div>
      </div>

      <!-- Added vehicle rental list (opens with the Show button) -->
      <div
        v-if="showList"
        class="mt-6 rounded-xl border border-gray-200 bg-white dark:border-gray-800 dark:bg-white/[0.03]"
      >
        <div class="border-b border-gray-200 px-6 py-5 dark:border-gray-800">
          <h3 class="text-lg font-semibold text-gray-800 dark:text-white/90">
            Added Vehicle Rentals ({{ vehicleList.length }})
          </h3>
        </div>

        <div class="p-6">
          <p v-if="loadingList" class="text-sm text-gray-500">Loading...</p>
          <p v-else-if="listError" class="text-sm text-red-500">{{ listError }}</p>
          <p v-else-if="!vehicleList.length" class="text-sm text-gray-500">No vehicle rental added yet.</p>

          <div v-else class="space-y-4">
            <div
              v-for="l in vehicleList"
              :key="l.id"
              class="flex flex-col gap-3 rounded-xl border border-gray-200 p-4 dark:border-gray-800 sm:flex-row sm:items-center sm:justify-between"
            >
              <div class="text-sm text-gray-700 dark:text-white/90">
                <p class="text-base font-semibold">{{ l.name }}</p>
                <p class="mt-1 text-gray-500">{{ l.city }}</p>
                <p class="mt-1 text-gray-500">
                  📞 {{ l.mobile }}<span v-if="l.email"> · {{ l.email }}</span>
                </p>
                <p class="mt-1 text-gray-500">📍 {{ l.map_location }}</p>
                <p class="mt-1">🚲 {{ l.vehicle_types }} · ₹{{ l.rate_per_hour }}/hour</p>
              </div>
              <div class="flex shrink-0 gap-2">
                <button
                  type="button"
                  class="rounded-lg border border-gray-300 px-4 py-2 text-sm font-semibold text-gray-700 hover:bg-gray-50 dark:border-gray-700 dark:text-white/90 dark:hover:bg-white/5"
                  @click="startEdit(l)"
                >
                  Edit
                </button>
                <button
                  type="button"
                  :disabled="deletingId === l.id"
                  class="rounded-lg bg-red-500 px-4 py-2 text-sm font-semibold text-white hover:bg-red-600 disabled:opacity-50"
                  @click="deleteVehicle(l)"
                >
                  {{ deletingId === l.id ? "Deleting..." : "Delete" }}
                </button>
              </div>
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

const currentPageTitle = ref("Vehicle Rental");

const vehicleTypeOptions = ["Cycle", "Scooter", "Bike", "Car"];

const labelClass = "mb-1.5 block text-sm font-medium text-gray-700 dark:text-gray-400";
const inputClass =
  "h-11 w-full rounded-lg border border-gray-300 bg-transparent px-4 text-sm text-gray-800 placeholder:text-gray-400 focus:border-brand-300 focus:outline-none focus:ring-3 focus:ring-brand-500/10 dark:border-gray-700 dark:bg-gray-900 dark:text-white/90";

const emptyForm = () => ({
  name: "",
  mobile: "",
  email: "",
  city: "",
  rate_per_hour: "",
  vehicle_types: [],
  address: "", // only used to find the map location, not saved
  map_location: "",
});

const form = reactive(emptyForm());
const editingId = ref(null);
const saving = ref(false);
const finding = ref(false);
const locating = ref(false);
const message = ref("");
const isError = ref(false);

// ---- Show / Edit / Delete added libraries ----
const vehicleList = ref([]);
const showList = ref(false);
const loadingList = ref(false);
const listError = ref("");
const deletingId = ref(null);

const loadVehicles = async () => {
  loadingList.value = true;
  listError.value = "";
  try {
    const res = await fetch(`${API_BASE}/api/vehicle`, { credentials: "include" });
    const data = await res.json();
    if (!res.ok || !data.success) throw new Error(data.error || "Could not load data.");
    vehicleList.value = data.data;
  } catch (e) {
    listError.value = e.message || "Could not load data.";
  } finally {
    loadingList.value = false;
  }
};

const toggleShow = async () => {
  showList.value = !showList.value;
  if (showList.value) await loadVehicles();
};

const startEdit = (l) => {
  editingId.value = l.id;
  Object.assign(form, {
    name: l.name,
    mobile: l.mobile,
    email: l.email || "",
    city: l.city,
    rate_per_hour: l.rate_per_hour,
    vehicle_types: (l.vehicle_types || "").split(",").map((t) => t.trim()).filter(Boolean),
    address: "",
    map_location: l.map_location,
  });
  window.scrollTo({ top: 0, behavior: "smooth" });
};

const deleteVehicle = async (l) => {
  if (!window.confirm(`Delete "${l.name}"? This cannot be undone.`)) return;
  deletingId.value = l.id;
  try {
    const res = await fetch(`${API_BASE}/api/vehicle/${l.id}`, {
      method: "DELETE",
      credentials: "include",
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok || data.success === false) throw new Error(data.error || "Could not delete.");
    vehicleList.value = vehicleList.value.filter((x) => x.id !== l.id);
    if (editingId.value === l.id) resetForm();
  } catch (e) {
    listError.value = e.message || "Could not delete.";
  } finally {
    deletingId.value = null;
  }
};

function resetForm() {
  Object.assign(form, emptyForm());
  editingId.value = null;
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

// Tries the full address first, then drops the first part (building number etc.) step by step.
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
  if (!form.vehicle_types.length) {
    return showMessage("Choose at least one vehicle type.", true);
  }
  if (form.rate_per_hour === "" || Number(form.rate_per_hour) < 0) {
    return showMessage("Enter a valid rate per hour.", true);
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

    const wasEditing = !!editingId.value;
    const res = await fetch(
      wasEditing ? `${API_BASE}/api/vehicle/${editingId.value}` : `${API_BASE}/api/vehicle`,
      {
        method: wasEditing ? "PUT" : "POST",
        credentials: "include",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          name: form.name,
          email: form.email,
          mobile: form.mobile,
          city: form.city,
          vehicle_types: form.vehicle_types.join(", "),
          rate_per_hour: Number(form.rate_per_hour),
          map_location: form.map_location,
        }),
      }
    );
    const data = await res.json().catch(() => ({}));
    if (data.success) {
      showMessage(wasEditing ? "Vehicle rental updated successfully." : "Vehicle rental saved successfully.");
      resetForm();
      if (showList.value) await loadVehicles();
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