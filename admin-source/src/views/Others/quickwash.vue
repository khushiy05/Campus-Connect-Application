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
            <label :class="labelClass">Map Location <span class="text-red-500">*</span></label>
            <div class="flex gap-2">
              <input
                v-model.trim="form.mapLocation"
                type="text"
                placeholder="Google Maps link or latitude, longitude"
                :class="inputClass"
              />
              <button
                type="button"
                :disabled="locating"
                class="shrink-0 rounded-lg border border-gray-300 px-3 text-sm font-medium text-gray-700 hover:bg-gray-50 disabled:opacity-50 dark:border-gray-700 dark:text-white/90 dark:hover:bg-white/5"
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
  </AdminLayout>
</template>

<script setup>
import { ref, reactive } from "vue";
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
const message = ref("");
const messageType = ref("success");

const validate = () => {
  Object.keys(errors).forEach((k) => delete errors[k]);

  if (!form.name) errors.name = "Name is required.";
  if (!/^\d{10}$/.test(form.mobile)) errors.mobile = "Enter a valid 10-digit mobile number.";
  if (form.email && !/^\S+@\S+\.\S+$/.test(form.email)) errors.email = "Enter a valid email address.";
  if (!form.city) errors.city = "City is required.";
  if (!form.mapLocation) errors.mapLocation = "Map location is required.";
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
      message.value = "Could not get your location. Paste a Google Maps link instead.";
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
  } catch (err) {
    message.value = err.message || "Could not save. Please try again.";
    messageType.value = "error";
  } finally {
    saving.value = false;
  }
};
</script>