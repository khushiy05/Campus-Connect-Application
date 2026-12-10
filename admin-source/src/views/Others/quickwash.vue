<template>
  <AdminLayout>
    <PageBreadcrumb :pageTitle="currentPageTitle" />

    <div
      class="rounded-2xl border border-gray-200 bg-white dark:border-gray-800 dark:bg-white/[0.03]"
    >
      <div class="border-b border-gray-200 px-6 py-5 dark:border-gray-800">
        <h3 class="text-lg font-semibold text-gray-800 dark:text-white/90">Quick Wash Details</h3>
      </div>

      <form class="space-y-6 p-6" @submit.prevent="submitForm">
        <!-- Basic details -->
        <div class="grid grid-cols-1 gap-5 md:grid-cols-2">
          <div>
            <label :class="labelClass">ID</label>
            <input
              type="text"
              value="Auto-generated"
              disabled
              :class="[inputClass, 'cursor-not-allowed bg-gray-100 dark:bg-gray-800']"
            />
          </div>

          <div>
            <label :class="labelClass">Name <span class="text-red-500">*</span></label>
            <input v-model.trim="form.name" type="text" placeholder="Shop or owner name" :class="inputClass" />
            <p v-if="errors.name" :class="errorClass">{{ errors.name }}</p>
          </div>

          <div>
            <label :class="labelClass">Mobile <span class="text-red-500">*</span></label>
            <input
              v-model.trim="form.mobile"
              type="tel"
              inputmode="numeric"
              maxlength="10"
              placeholder="10-digit mobile number"
              :class="inputClass"
            />
            <p v-if="errors.mobile" :class="errorClass">{{ errors.mobile }}</p>
          </div>

          <div>
            <label :class="labelClass">
              Email <span class="text-xs font-normal text-gray-400">(optional)</span>
            </label>
            <input v-model.trim="form.email" type="email" placeholder="name@example.com" :class="inputClass" />
            <p v-if="errors.email" :class="errorClass">{{ errors.email }}</p>
          </div>

          <div>
            <label :class="labelClass">City <span class="text-red-500">*</span></label>
            <input v-model.trim="form.city" type="text" placeholder="e.g. Nagpur" :class="inputClass" />
            <p v-if="errors.city" :class="errorClass">{{ errors.city }}</p>
          </div>

          <div>
            <label :class="labelClass">
              Map Location
              <span class="text-xs font-normal text-gray-400">(auto-filled from address)</span>
            </label>
            <div class="flex gap-2">
              <input
                v-model.trim="form.mapLocation"
                type="text"
                placeholder="latitude, longitude (or Google Maps link)"
                :class="inputClass"
              />
            </div>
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
            <p v-if="errors.mapLocation" :class="errorClass">{{ errors.mapLocation }}</p>
          </div>
        </div>

        <div>
          <label :class="labelClass">Address <span class="text-red-500">*</span></label>
          <textarea
            v-model.trim="form.address"
            rows="3"
            placeholder="Shop number, street, area"
            :class="inputClass"
          ></textarea>
          <p v-if="errors.address" :class="errorClass">{{ errors.address }}</p>
        </div>

        <!-- Map preview -->
        <div v-if="previewSrc">
          <p class="mb-2 text-sm font-medium text-gray-700 dark:text-gray-300">
            Map preview
            <span class="text-xs font-normal text-gray-400">
              (pin galat ho to address thoda badal ke dobara "Find address on map" dabao)
            </span>
          </p>
          <iframe
            :src="previewSrc"
            class="h-64 w-full rounded-xl border border-gray-200 dark:border-gray-800"
            loading="lazy"
            referrerpolicy="no-referrer-when-downgrade"
          ></iframe>
        </div>

        <!-- Amount -->
        <div>
          <p class="mb-3 text-sm font-semibold text-gray-800 dark:text-white/90">Amount (₹)</p>
          <div class="grid grid-cols-1 gap-5 sm:grid-cols-3">
            <div>
              <label :class="labelClass">Dry Clean</label>
              <input v-model.number="form.dryClean" type="number" min="0" step="1" placeholder="0" :class="inputClass" />
              <p v-if="errors.dryClean" :class="errorClass">{{ errors.dryClean }}</p>
            </div>
            <div>
              <label :class="labelClass">Press</label>
              <input v-model.number="form.press" type="number" min="0" step="1" placeholder="0" :class="inputClass" />
              <p v-if="errors.press" :class="errorClass">{{ errors.press }}</p>
            </div>
            <div>
              <label :class="labelClass">Wash</label>
              <input v-model.number="form.wash" type="number" min="0" step="1" placeholder="0" :class="inputClass" />
              <p v-if="errors.wash" :class="errorClass">{{ errors.wash }}</p>
            </div>
          </div>
        </div>

        <!-- Status + actions -->
        <p
          v-if="message"
          class="rounded-lg px-4 py-2.5 text-sm"
          :class="
            messageType === 'success'
              ? 'bg-green-50 text-green-700 dark:bg-green-500/10 dark:text-green-400'
              : 'bg-red-50 text-red-700 dark:bg-red-500/10 dark:text-red-400'
          "
        >
          {{ message }}
        </p>

        <div class="flex justify-end gap-3">
          <button
            type="button"
            class="rounded-lg border border-brand-500 px-5 py-2.5 text-sm font-semibold text-brand-500 hover:bg-brand-50 dark:hover:bg-white/5"
            @click="toggleShow"
          >
            {{ showList ? "Hide" : "Show" }}
          </button>
          <button
            type="button"
            class="rounded-lg border border-gray-300 px-5 py-2.5 text-sm font-semibold text-gray-700 hover:bg-gray-50 dark:border-gray-700 dark:text-white/90 dark:hover:bg-white/5"
            @click="resetForm"
          >
            Reset
          </button>
          <button
            type="submit"
            :disabled="saving"
            class="bg-brand-500 hover:bg-brand-600 rounded-lg px-6 py-2.5 text-sm font-semibold text-white transition disabled:cursor-not-allowed disabled:opacity-50"
          >
            {{ saving ? "Saving..." : "Save" }}
          </button>
        </div>
      </form>
    </div>

    <!-- Added shops (opens with the Show button) -->
    <div
      v-if="showList"
      class="mt-6 rounded-2xl border border-gray-200 bg-white dark:border-gray-800 dark:bg-white/[0.03]"
    >
      <div class="border-b border-gray-200 px-6 py-5 dark:border-gray-800">
        <h3 class="text-lg font-semibold text-gray-800 dark:text-white/90">
          Added Laundry Shops ({{ shops.length }})
        </h3>
      </div>

      <div class="p-6">
        <p v-if="loadingList" class="text-sm text-gray-500">Loading...</p>
        <p v-else-if="listError" class="text-sm text-red-500">{{ listError }}</p>
        <p v-else-if="!shops.length" class="text-sm text-gray-500">No shops added yet.</p>

        <div v-else class="space-y-4">
          <div
            v-for="s in shops"
            :key="s.id"
            class="flex flex-col gap-3 rounded-xl border border-gray-200 p-4 dark:border-gray-800 sm:flex-row sm:items-center sm:justify-between"
          >
            <div class="text-sm text-gray-700 dark:text-white/90">
              <p class="text-base font-semibold">{{ s.name }}</p>
              <p class="mt-1 text-gray-500">{{ s.address }}, {{ s.city }}</p>
              <p class="mt-1 text-gray-500">📞 {{ s.mobile }}<span v-if="s.email"> · {{ s.email }}</span></p>
              <p class="mt-1 text-gray-500">📍 {{ s.map_location }}</p>
              <p class="mt-1">
                Dry Clean ₹{{ s.dry_clean }} · Press ₹{{ s.press }} · Wash ₹{{ s.wash }}
              </p>
            </div>
            <button
              type="button"
              :disabled="deletingId === s.id"
              class="shrink-0 rounded-lg bg-red-500 px-4 py-2 text-sm font-semibold text-white hover:bg-red-600 disabled:opacity-50"
              @click="deleteShop(s)"
            >
              {{ deletingId === s.id ? "Deleting..." : "Delete" }}
            </button>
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

const currentPageTitle = ref("Quick Wash");

// Change this to match your Flask route.
const API = "http://127.0.0.1:5000/api/quickwash";

const labelClass = "mb-1.5 block text-sm font-medium text-gray-700 dark:text-gray-300";
const inputClass =
  "w-full rounded-lg border border-gray-300 bg-transparent px-4 py-2.5 text-sm text-gray-800 outline-none placeholder:text-gray-400 focus:border-brand-500 dark:border-gray-700 dark:text-white/90";
const errorClass = "mt-1 text-xs text-red-500";

const emptyForm = () => ({
  name: "",
  mobile: "",
  email: "",
  city: "",
  mapLocation: "",
  address: "",
  dryClean: null,
  press: null,
  wash: null,
});

const form = reactive(emptyForm());
const errors = reactive({});
const saving = ref(false);
const locating = ref(false);
const finding = ref(false);
const message = ref("");
const messageType = ref("success");

// ---- Show / Delete added shops ----
const shops = ref([]);
const showList = ref(false);
const loadingList = ref(false);
const listError = ref("");
const deletingId = ref(null);

const loadShops = async () => {
  loadingList.value = true;
  listError.value = "";
  try {
    const res = await fetch(API, { credentials: "include" });
    const data = await res.json();
    if (!res.ok || !data.success) throw new Error(data.error || "Could not load shops.");
    shops.value = data.data;
  } catch (e) {
    listError.value = e.message || "Could not load shops.";
  } finally {
    loadingList.value = false;
  }
};

const toggleShow = async () => {
  showList.value = !showList.value;
  if (showList.value) await loadShops();
};

const deleteShop = async (shop) => {
  if (!window.confirm(`Delete "${shop.name}"? This cannot be undone.`)) return;
  deletingId.value = shop.id;
  try {
    const res = await fetch(`${API}/${shop.id}`, { method: "DELETE", credentials: "include" });
    const data = await res.json().catch(() => ({}));
    if (!res.ok || data.success === false) throw new Error(data.error || "Could not delete.");
    shops.value = shops.value.filter((s) => s.id !== shop.id);
  } catch (e) {
    listError.value = e.message || "Could not delete.";
  } finally {
    deletingId.value = null;
  }
};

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
  message.value = "";
  if (!form.address || !form.city) {
    errors.mapLocation = "Enter the address and city first.";
    return;
  }
  delete errors.mapLocation;
  finding.value = true;
  try {
    const coords = await geocodeAddress();
    if (!coords) {
      message.value = "Address not found on the map. Try adding area or landmark, or use 'Use my location'.";
      messageType.value = "error";
      return;
    }
    form.mapLocation = coords;
  } catch (e) {
    message.value = e.message || "Could not search the map.";
    messageType.value = "error";
  } finally {
    finding.value = false;
  }
};

// Live preview of the pin (works when the field holds "lat, lng")
const previewSrc = computed(() => {
  const m = form.mapLocation.match(/^\s*(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)\s*$/);
  if (!m) return "";
  return `https://maps.google.com/maps?q=${m[1]},${m[2]}&z=16&output=embed`;
});

const validate = () => {
  Object.keys(errors).forEach((k) => delete errors[k]);

  if (!form.name) errors.name = "Name is required.";
  if (!/^\d{10}$/.test(form.mobile)) errors.mobile = "Enter a valid 10-digit mobile number.";
  if (form.email && !/^\S+@\S+\.\S+$/.test(form.email)) errors.email = "Enter a valid email address.";
  if (!form.city) errors.city = "City is required.";
  if (!form.address) errors.address = "Address is required.";

  for (const key of ["dryClean", "press", "wash"]) {
    const v = form[key];
    if (v === null || v === "" || Number.isNaN(Number(v)) || Number(v) < 0) {
      errors[key] = "Enter an amount (0 or more).";
    }
  }

  return Object.keys(errors).length === 0;
};

const useMyLocation = () => {
  if (!navigator.geolocation) {
    message.value = "Location is not supported by this browser.";
    messageType.value = "error";
    return;
  }
  locating.value = true;
  navigator.geolocation.getCurrentPosition(
    (pos) => {
      form.mapLocation = `${pos.coords.latitude.toFixed(6)}, ${pos.coords.longitude.toFixed(6)}`;
      locating.value = false;
    },
    () => {
      message.value = "Could not get your location. Use 'Find address on map' instead.";
      messageType.value = "error";
      locating.value = false;
    }
  );
};

const resetForm = () => {
  Object.assign(form, emptyForm());
  Object.keys(errors).forEach((k) => delete errors[k]);
  message.value = "";
};

const submitForm = async () => {
  message.value = "";
  if (!validate()) return;

  saving.value = true;
  try {
    // If the admin didn't pick a map location, get it from the address automatically.
    if (!form.mapLocation) {
      const coords = await geocodeAddress();
      if (!coords) {
        errors.mapLocation = "Could not find this address on the map. Edit the address or use 'Use my location'.";
        return;
      }
      form.mapLocation = coords;
    }

    const res = await fetch(API, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      credentials: "include",
      body: JSON.stringify({
        name: form.name,
        mobile: form.mobile,
        email: form.email || null,
        city: form.city,
        map_location: form.mapLocation,
        address: form.address,
        amount: {
          dry_clean: Number(form.dryClean),
          press: Number(form.press),
          wash: Number(form.wash),
        },
      }),
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok || data.success === false) {
      throw new Error(data.message || "Could not save. Please try again.");
    }
    message.value = "Quick Wash details saved.";
    messageType.value = "success";
    Object.assign(form, emptyForm());
    if (showList.value) await loadShops();
  } catch (err) {
    message.value = err.message || "Could not save. Please try again.";
    messageType.value = "error";
  } finally {
    saving.value = false;
  }
};
</script>