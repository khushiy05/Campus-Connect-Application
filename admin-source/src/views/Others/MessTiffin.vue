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
            <input v-model="form.name" type="text" placeholder="Mess / owner name" :class="inputClass" />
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
            <input v-model="form.email" type="email" placeholder="name@example.com" :class="inputClass" />
          </div>

          <div>
            <label :class="labelClass">City *</label>
            <input v-model="form.city" type="text" placeholder="e.g. Nagpur" :class="inputClass" />
          </div>

          <div class="md:col-span-2">
            <label :class="labelClass">Map Location *</label>
            <input
              v-model="form.map_location"
              type="text"
              placeholder="Paste Google Maps link"
              :class="inputClass"
            />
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
    </div>
  </AdminLayout>
</template>

<script setup>
import { ref, reactive } from "vue";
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
  map_location: "",
  full_tiffin: "",
  half_tiffin: "",
});

const form = reactive(emptyForm());
const saving = ref(false);
const message = ref("");
const isError = ref(false);

function resetForm() {
  Object.assign(form, emptyForm());
}

function showMessage(text, error = false) {
  message.value = text;
  isError.value = error;
  setTimeout(() => (message.value = ""), 4000);
}

async function submitForm() {
  if (!form.name.trim() || !form.city.trim() || !form.map_location.trim()) {
    return showMessage("Name, city and map location are required.", true);
  }
  if (!/^\d{10}$/.test(form.mobile)) {
    return showMessage("Enter a valid 10-digit mobile number.", true);
  }
  if (form.full_tiffin === "" || form.half_tiffin === "") {
    return showMessage("Enter both tiffin amounts.", true);
  }

  saving.value = true;
  try {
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
    const data = await res.json();
    if (data.success) {
      showMessage("Mess saved successfully.");
      resetForm();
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